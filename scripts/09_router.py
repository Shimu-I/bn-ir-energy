"""Step 11 (F6): a query router. A small ML model looks at the query and picks
BM25, mDPR or hybrid for it.  Quality part only: the router's energy is measured later (Step 7).

Rules, written BEFORE looking at any result:
  * Data: the 411 dev queries, 5-fold cross-validation (seed 42). Tuning happens inside the
    training folds only (3-fold grid search). Every query is routed by a model that never saw it.
  * Features: only what is known before searching (query text, plus word rarity from the BM25 index
    when it can be read). No judgments, no search results.
  * Label: the method with the best nDCG@10 for that query; on a tie, the cheaper method
    (order by pilot energy: bm25 < mdpr < hybrid).
  * Models: logistic regression, random forest, gradient boosting (scikit-learn).
  * The model chosen for Step 7 = the one with the highest cross-validated mean nDCG@10;
    if the difference is below 0.001, the one with the lower energy proxy.
  * Compared with: always BM25, always mDPR, always hybrid, random choice, perfect choice (upper limit).

Needs results/run_bm25.txt, run_mdpr.txt, run_hybrid.txt (made in Steps 1, 4, 5).
Usage:  python scripts/09_router.py
        python scripts/09_router.py --synthetic      # fake data, only to test the code
"""
import argparse, re, subprocess, sys, warnings
import numpy as np, pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, KFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")
ap = argparse.ArgumentParser()
ap.add_argument("--synthetic", action="store_true")
ap.add_argument("--out-prefix", default="results/router")
a = ap.parse_args()

METHODS = ["bm25", "mdpr", "hybrid"]                  # cheapest first (pilot: 0.30, 2.05, 2.28 J per query)
PILOT_J = {"bm25": 0.299, "mdpr": 2.049, "hybrid": 2.281}   # from results/perf/runs.csv, used only as a proxy
SEED = 42


def per_query(run, metric):
    """Per-query scores from trec_eval -q (same -c flag as scripts/evaluate.sh)."""
    flag = ["-m", "ndcg_cut.10"] if metric == "ndcg_cut_10" else ["-m", "recall.100"]
    out = subprocess.run([sys.executable, "-m", "pyserini.eval.trec_eval", "-c", "-q", *flag,
                          "miracl-v1.0-bn-dev", run], capture_output=True, text=True, check=True).stdout
    res = {}
    for line in out.splitlines():
        p = line.split()
        if len(p) == 3 and p[0] == metric and p[1] != "all":
            res[p[1]] = float(p[2])
    return res


def text_features(q):
    words = q.split()
    return [len(q), len(words), np.mean([len(w) for w in words]) if words else 0,
            sum(c.isdigit() for c in q), sum(("a" <= c.lower() <= "z") for c in q),
            sum(not c.isalnum() and not c.isspace() for c in q),
            sum("\u0980" <= c <= "\u09ff" for c in q)]          # Bengali letters


def index_features(queries):
    """Word rarity (document frequency) from the BM25 index. Optional: skipped if it cannot be read."""
    try:
        from pyserini.index.lucene import LuceneIndexReader
        from pyserini.analysis import Analyzer, get_lucene_analyzer
        reader = LuceneIndexReader.from_prebuilt_index("miracl-v1.0-bn")
        an = Analyzer(get_lucene_analyzer(language="bn"))
        N = reader.stats()["documents"]
        rows = []
        for q in queries:
            idf = []
            for t in an.analyze(q):
                df = reader.get_term_counts(t, analyzer=None)[0]
                idf.append(np.log((N + 1) / (df + 1)))
            rows.append([np.mean(idf), np.max(idf), np.min(idf)] if idf else [0, 0, 0])
        return np.array(rows), ["idf_mean", "idf_max", "idf_min"]
    except Exception as e:
        print(f"WARNING: index features not used ({type(e).__name__}: {e})")
        return None, []


if a.synthetic:
    rng = np.random.default_rng(0)
    qids = [str(i) for i in range(411)]
    queries = ["ক" * int(rng.integers(3, 30)) + (" 12" if rng.random() < .3 else "") for _ in qids]
    ndcg = pd.DataFrame({m: rng.random(411) * (0.6 + 0.2 * i) for i, m in enumerate(METHODS)}, index=qids)
    rec = pd.DataFrame({m: rng.random(411) for m in METHODS}, index=qids)
else:
    from pyserini.search import get_topics
    topics = get_topics("miracl-v1.0-bn-dev")
    qids = [str(q) for q in topics]
    queries = [topics[q]["title"] for q in topics]
    ndcg = pd.DataFrame({m: pd.Series(per_query(f"results/run_{m}.txt", "ndcg_cut_10")) for m in METHODS}).reindex(qids).fillna(0)
    rec = pd.DataFrame({m: pd.Series(per_query(f"results/run_{m}.txt", "recall_100")) for m in METHODS}).reindex(qids).fillna(0)

X = np.array([text_features(q) for q in queries], dtype=float)
names = ["n_chars", "n_words", "avg_word_len", "n_digits", "n_latin", "n_punct", "n_bengali"]
if not a.synthetic:
    Xi, ni = index_features(queries)
    if Xi is not None:
        X, names = np.hstack([X, Xi]), names + ni
print(f"{len(qids)} queries, features: {names}")

# label: best nDCG@10, ties go to the cheaper method (METHODS is ordered cheapest first)
y = ndcg[METHODS].values.argmax(axis=1)            # argmax returns the first best = cheapest on ties
print("label counts:", {m: int((y == i).sum()) for i, m in enumerate(METHODS)})

models = {
    "logreg": (make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)), {"logisticregression__C": [0.1, 1, 10]}),
    "random_forest": (RandomForestClassifier(random_state=SEED), {"n_estimators": [100, 300], "max_depth": [3, 6, None]}),
    "grad_boost": (GradientBoostingClassifier(random_state=SEED), {"n_estimators": [50, 150], "max_depth": [2, 3]}),
}
folds = KFold(5, shuffle=True, random_state=SEED)
choice = {m: np.zeros(len(qids), dtype=int) for m in models}
fold_of = np.zeros(len(qids), dtype=int)
for f, (tr, te) in enumerate(folds.split(X)):
    fold_of[te] = f
    for m, (est, grid) in models.items():
        if len(set(y[tr])) < 2:                       # only one class in training: nothing to learn
            choice[m][te] = y[tr][0]; continue
        gs = GridSearchCV(est, grid, cv=3, scoring="accuracy").fit(X[tr], y[tr])
        choice[m][te] = gs.predict(X[te])


def score(idx):
    n = ndcg[METHODS].values[np.arange(len(qids)), idx].mean()
    r = rec[METHODS].values[np.arange(len(qids)), idx].mean()
    j = np.mean([PILOT_J[METHODS[i]] for i in idx])
    return n, r, j, np.bincount(idx, minlength=3)


rows = []
for m in METHODS:
    rows.append((f"always_{m}", *score(np.full(len(qids), METHODS.index(m)))))
rng = np.random.default_rng(SEED)
rs = [score(rng.integers(0, 3, len(qids)))[:3] for _ in range(200)]
rows.append(("random_choice", *np.mean(rs, axis=0), np.array([np.nan] * 3)))
rows.append(("perfect_choice (upper limit)", *score(ndcg[METHODS].values.argmax(axis=1))))
for m in models:
    rows.append((f"router_{m}", *score(choice[m])))

summ = pd.DataFrame([{"option": r[0], "ndcg_at_10": round(r[1], 4), "recall_at_100": round(r[2], 4),
                      "energy_proxy_j_per_query": round(r[3], 3),
                      "share_bm25_mdpr_hybrid": "/".join("" if np.isnan(v) else f"{v / len(qids):.2f}" for v in r[4])}
                     for r in rows])
print(summ.to_string(index=False))

# the rule for the model used in Step 7
rt = summ[summ.option.str.startswith("router_")].copy()
best = rt.ndcg_at_10.max()
cand = rt[rt.ndcg_at_10 >= best - 0.001].sort_values("energy_proxy_j_per_query")
chosen = cand.iloc[0].option
print(f"\nChosen by the rule: {chosen}")

summ.to_csv(f"{a.out_prefix}_summary.csv", index=False)
pd.DataFrame({"qid": qids, "fold": fold_of, **{f"{m}_choice": [METHODS[i] for i in choice[m]] for m in models}}) \
    .to_csv(f"{a.out_prefix}_cv.csv", index=False)
print(f"wrote {a.out_prefix}_summary.csv and {a.out_prefix}_cv.csv")
