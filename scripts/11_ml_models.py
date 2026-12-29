"""Query router with seven ML models. The plan and the decision rule are in docs/ml_protocol.md.

Reads   results/per_query.csv, results/summary.csv (quality and measured energy of the three methods)
Writes  results/ml/features.csv   query features (made once, then reused)
        results/ml/choices.csv    the choice of every model for every query and repeat
        results/ml/summary.csv    one line per option
        results/ml/checks.csv     text features only, and shuffled labels
Nothing outside results/ml/ is changed.

Usage:  python scripts/11_ml_models.py --repeats 1      # quick test, writes nothing except features.csv
        python scripts/11_ml_models.py                  # full run
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")                     # joblib runs the models side by side
import argparse, time, warnings
import numpy as np, pandas as pd
from joblib import Parallel, delayed
from scipy import stats
from sklearn.base import clone
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score
from sklearn.model_selection import ParameterGrid, StratifiedKFold
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

METHODS = ["bm25", "mdpr", "hybrid"]                  # cheapest first, so ties go to the cheaper one
DEFAULT = 1                                           # mDPR
SEED, PRICE, MARGIN = 42, 0.01, 0.02                  # see docs/ml_protocol.md
THRESHOLDS = [0.0, 0.1, 0.2, 0.3]
OUT = "results/ml"


def scaled(m):
    return make_pipeline(StandardScaler(), m)


MODELS = {
    "Logistic regression": (scaled(LogisticRegression(max_iter=5000)), {"logisticregression__C": [0.01, 0.1, 1, 10]}),
    "Naive Bayes": (scaled(GaussianNB()), {"gaussiannb__var_smoothing": [1e-9, 1e-2, 1e-1, 1]}),
    "k-nearest neighbours": (scaled(KNeighborsClassifier()), {"kneighborsclassifier__n_neighbors": [5, 15, 31, 61]}),
    "SVM (RBF)": (scaled(CalibratedClassifierCV(SVC(random_state=SEED), cv=3, ensemble=False)),
                  {"calibratedclassifiercv__estimator__C": [0.1, 1, 10]}),
    "Random forest": (RandomForestClassifier(n_estimators=200, random_state=SEED),
                      {"max_depth": [3, 6], "min_samples_leaf": [1, 10]}),
    "Gradient boosting": (GradientBoostingClassifier(random_state=SEED, learning_rate=0.05),
                          {"n_estimators": [30, 100], "max_depth": [1, 2]}),
    "Neural network (MLP)": (scaled(MLPClassifier(max_iter=1000, random_state=SEED)),
                             {"mlpclassifier__hidden_layer_sizes": [(8,), (32,)], "mlpclassifier__alpha": [0.1, 10]}),
}


def make_features(qids):
    path = f"{OUT}/features.csv"
    if os.path.exists(path):
        f = pd.read_csv(path, dtype={"qid": str}).set_index("qid")
        if list(f.index) == list(qids):
            return f
    from pyserini.search import get_topics
    from router_features import TEXT_NAMES, IdfFeatures, text_features
    topics = {str(k): v["title"] for k, v in get_topics("miracl-v1.0-bn-dev").items()}
    ix, rows = IdfFeatures(), []
    for q in qids:
        idf = [np.log((ix.N + 1) / (ix.reader.get_term_counts(t, analyzer=None)[0] + 1)) for t in ix.an.analyze(topics[q])]
        idf = idf or [0.0]
        rows.append(text_features(topics[q]) + [np.mean(idf), np.max(idf), np.min(idf), np.std(idf), np.sum(idf)])
    f = pd.DataFrame(rows, columns=TEXT_NAMES + ["idf_mean", "idf_max", "idf_min", "idf_std", "idf_sum"],
                     index=pd.Index(qids, name="qid"))
    f.to_csv(path)
    return f


def probs(model, X):
    p = np.zeros((len(X), 3)); p[:, model.classes_] = model.predict_proba(X)
    return p


def decide(p, t):
    """mDPR unless another method is preferred by more than t."""
    best = p.argmax(1)
    return np.where(p[np.arange(len(p)), best] - p[:, DEFAULT] > t, best, DEFAULT)


def one_fold(name, X, y, N, J, tr, te, seed):
    """Tune inside the training part, fit, choose for the held-out queries."""
    assert not set(tr) & set(te)
    est, grid = MODELS[name]
    inner = list(StratifiedKFold(3, shuffle=True, random_state=seed).split(X[tr], y[tr]))
    best = (-np.inf, None, None)
    for g in ParameterGrid(grid):
        p = np.zeros((len(tr), 3))
        for a, b in inner:
            p[b] = probs(clone(est).set_params(**g).fit(X[tr][a], y[tr][a]), X[tr][b])
        for t in THRESHOLDS:
            c = decide(p, t)
            u = (N[tr][np.arange(len(tr)), c] - PRICE * J[c]).mean()
            if u > best[0] + 1e-12:
                best = (u, g, t)
    m = clone(est).set_params(**best[1]).fit(X[tr], y[tr])
    t0 = time.perf_counter()
    for x in X[te][:20]:
        m.predict_proba(x[None])
    ms = (time.perf_counter() - t0) / min(20, len(te)) * 1000
    return decide(probs(m, X[te]), best[2]), ms


def run(X, y_train, N, J, repeats, names):
    """choices[model] = repeats x queries. Folds are the same for every model."""
    warnings.filterwarnings("ignore")
    jobs = []
    for r in range(repeats):
        for f, (tr, te) in enumerate(StratifiedKFold(5, shuffle=True, random_state=SEED + r).split(X, y_train)):
            jobs += [(n, r, tr, te, SEED + 100 * r + f) for n in names]
    res = Parallel(n_jobs=8)(delayed(one_fold)(n, X, y_train, N, J, tr, te, s) for n, r, tr, te, s in jobs)
    ch = {n: np.full((repeats, len(X)), -1) for n in names}; ms = {n: [] for n in names}
    for (n, r, tr, te, s), (c, t) in zip(jobs, res):
        ch[n][r, te] = c; ms[n].append(t)
    assert all((c >= 0).all() for c in ch.values())   # every query was routed exactly once per repeat
    return ch, {n: np.median(v) for n, v in ms.items()}


def boot_ci(d):
    rng = np.random.default_rng(SEED)
    b = np.concatenate([d[rng.integers(0, len(d), (1000, len(d)))].mean(1) for _ in range(10)])
    return np.percentile(b, [2.5, 97.5])


def picked(M, c):
    """Per-query value of the chosen method, averaged over repeats."""
    return M[np.arange(M.shape[0])[None, :], c].mean(0)


def describe(c, Q, J):
    share = np.bincount(c.ravel(), minlength=3) / c.size
    q = picked(Q["ndcg"], c)
    d, m = q - Q["ndcg"][:, DEFAULT], q - Q["ndcg"] @ share
    lo, hi = boot_ci(d); mlo, mhi = boot_ci(m)
    return dict(ndcg_at_10=q.mean(), recall_at_100=picked(Q["recall"], c).mean(), mrr_at_10=picked(Q["mrr"], c).mean(),
                est_j_per_query=J @ share, est_saving_vs_mdpr_pct=100 * (1 - J @ share / J[DEFAULT]),
                share_bm25=share[0], share_mdpr=share[1], share_hybrid=share[2],
                diff_vs_mdpr=d.mean(), diff_lo=lo, diff_hi=hi, diff_vs_same_mix=m.mean(), mix_lo=mlo, mix_hi=mhi,
                p=stats.wilcoxon(d).pvalue if np.any(np.abs(d) > 1e-12) else 1.0)


def holm(p):
    p = np.asarray(p); o = p.argsort(); out = np.empty(len(p)); w = 0.0
    for k, i in enumerate(o):
        w = max(w, min(1, (len(p) - k) * p[i])); out[i] = w
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--repeats", type=int, default=5)
    ap.add_argument("--out", default=OUT)      # results/ml = estimate with the first energy runs; results/ml_equal_threads = corrected energy
    a = ap.parse_args(); globals()["OUT"] = a.out; os.makedirs(OUT, exist_ok=True); t0 = time.time()
    pq = pd.read_csv("results/per_query.csv", dtype={"qid": str})
    col = {"ndcg": "ndcg_at_10", "recall": "recall_at_100", "mrr": "mrr_at_10"}
    Q = {k: pq[[f"{v}_{m}" for m in METHODS]].to_numpy() for k, v in col.items()}
    s = pd.read_csv("results/summary.csv"); s = s[s.measure == "energy_j_per_query"].set_index("method")["mean"]
    J = np.array([s["BM25"], s["mDPR"], s["Hybrid"]])
    F = make_features(list(pq.qid)); X = F.to_numpy(float); y = Q["ndcg"].argmax(1)
    print(f"{len(X)} queries, {X.shape[1]} features, labels", dict(zip(METHODS, np.bincount(y).tolist())))

    ch, ms = run(X, y, Q["ndcg"], J, a.repeats, list(MODELS))
    rows = [dict(option=f"Always {n}", **describe(np.full((1, len(X)), i), Q, J)) for i, n in enumerate(["BM25", "mDPR", "hybrid"])]
    rows.append(dict(option="Perfect choice (upper limit)", **describe(y[None], Q, J)))
    major = np.bincount(y).argmax()
    print(f"most common label: accuracy {np.mean(y == major):.3f}, balanced accuracy 0.333, "
          f"macro F1 {f1_score(y, np.full(len(y), major), average='macro'):.3f}")
    for n, c in ch.items():
        rep = [Q["ndcg"][np.arange(len(X)), k].mean() for k in c]
        rows.append(dict(option=n, **describe(c, Q, J),
                         accuracy=np.mean([accuracy_score(y, k) for k in c]),
                         balanced_accuracy=np.mean([balanced_accuracy_score(y, k) for k in c]),
                         macro_f1=np.mean([f1_score(y, k, average="macro") for k in c]),
                         ndcg_sd_over_repeats=np.std(rep, ddof=1) if len(rep) > 1 else np.nan, predict_ms=ms[n]))
    T = pd.DataFrame(rows); is_m = T.option.isin(MODELS)
    T.loc[is_m, "p_holm"] = holm(T.loc[is_m, "p"])
    for mg in (0.01, 0.02, 0.03):
        T.loc[is_m, f"acceptable_{mg}"] = T.loc[is_m, "diff_lo"] > -mg
    pd.set_option("display.width", 250, "display.max_columns", 40)
    print(T[["option", "ndcg_at_10", "recall_at_100", "est_j_per_query", "est_saving_vs_mdpr_pct", "diff_vs_mdpr", "diff_lo",
             "diff_hi", "diff_vs_same_mix", "mix_lo", "mix_hi"]].round(4).to_string(index=False))
    print(T[is_m][["option", "accuracy", "balanced_accuracy", "macro_f1", "share_bm25", "share_mdpr", "share_hybrid", "p_holm",
                   "ndcg_sd_over_repeats", "predict_ms", "acceptable_0.02"]].round(4).to_string(index=False))
    ok = T[is_m & (T.diff_lo > -MARGIN) & (T.mix_lo > 0)]
    print("\nDecision:", "no router passes the rule" if ok.empty else ok.sort_values("est_j_per_query").iloc[0].option)

    # checks: text features only, and shuffled labels (must not beat the random mix)
    n_text = 7; chk = []
    shuffled = np.random.default_rng(SEED).permutation(len(y))
    for what, XX, yy, NN in (("text features only", X[:, :n_text], y, Q["ndcg"]), ("shuffled labels", X, y[shuffled], Q["ndcg"][shuffled])):
        cc, _ = run(XX, yy, NN, J, a.repeats, list(MODELS))
        for n, c in cc.items():
            chk.append(dict(check=what, option=n, **describe(c, Q, J)))
    C = pd.DataFrame(chk)
    print(C[["check", "option", "ndcg_at_10", "est_j_per_query", "diff_vs_mdpr", "diff_vs_same_mix", "mix_lo", "mix_hi"]].round(4).to_string(index=False))
    if a.repeats >= 5:
        T.to_csv(f"{OUT}/summary.csv", index=False); C.to_csv(f"{OUT}/checks.csv", index=False)
        pd.DataFrame([dict(repeat=r + 1, qid=q, best=METHODS[y[i]], **{n: METHODS[c[r, i]] for n, c in ch.items()})
                      for r in range(a.repeats) for i, q in enumerate(pq.qid)]).to_csv(f"{OUT}/choices.csv", index=False)
        print(f"wrote {OUT}/summary.csv, checks.csv, choices.csv")
    print(f"{time.time() - t0:.0f} s")
