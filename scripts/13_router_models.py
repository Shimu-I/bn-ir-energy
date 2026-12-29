"""Step 12, preparation: save the naive Bayes fold models, so every query can be routed live by a model that never saw it.

Same folds, tuning and features as 11_ml_models.py (5 repeats x 5 folds). Stops if any choice differs from results/ml/choices.csv.
Writes results/ml/router_nb_models.joblib.   Usage:  python scripts/13_router_models.py
"""
import importlib.util
import joblib, numpy as np, pandas as pd
from sklearn.base import clone
from sklearn.model_selection import ParameterGrid, StratifiedKFold

spec = importlib.util.spec_from_file_location("ml11", "scripts/11_ml_models.py")
ml = importlib.util.module_from_spec(spec); spec.loader.exec_module(ml)
NAME = "Naive Bayes"
est, grid = ml.MODELS[NAME]

pq = pd.read_csv("results/per_query.csv", dtype={"qid": str})
N = pq[[f"ndcg_at_10_{m}" for m in ml.METHODS]].to_numpy(); y = N.argmax(1)
# The measured router was tuned with the first energy runs (tag "final"), so they are used here and not the corrected ones.
s = pd.read_csv("results/perf/runs.csv"); s = s[s.tag == "final"].groupby("method").net_j_per_query.mean()
J = np.array([s[m] for m in ml.METHODS])
X = ml.make_features(list(pq.qid)).to_numpy(float)
saved = pd.read_csv("results/ml/choices.csv", dtype={"qid": str})


def tune(tr, seed):
    best = (-np.inf, None, None)
    inner = list(StratifiedKFold(3, shuffle=True, random_state=seed).split(X[tr], y[tr]))
    for g in ParameterGrid(grid):
        p = np.zeros((len(tr), 3))
        for a, b in inner:
            p[b] = ml.probs(clone(est).set_params(**g).fit(X[tr][a], y[tr][a]), X[tr][b])
        for t in ml.THRESHOLDS:
            c = ml.decide(p, t); u = (N[tr][np.arange(len(tr)), c] - ml.PRICE * J[c]).mean()
            if u > best[0] + 1e-12:
                best = (u, g, t)
    return clone(est).set_params(**best[1]).fit(X[tr], y[tr]), best[2]


repeats = []
for r in range(5):
    models, fold_of, choice = [], {}, {}
    for f, (tr, te) in enumerate(StratifiedKFold(5, shuffle=True, random_state=ml.SEED + r).split(X, y)):
        m, t = tune(tr, ml.SEED + 100 * r + f); models.append((m, t))
        assert list(m.classes_) == [0, 1, 2]
        for i, c in zip(te, ml.decide(ml.probs(m, X[te]), t)):
            fold_of[pq.qid[i]] = f; choice[pq.qid[i]] = ml.METHODS[c]
    want = saved[saved["repeat"] == r + 1].set_index("qid")[NAME].to_dict()
    assert choice == want, f"repeat {r + 1}: choices differ from results/ml/choices.csv"
    repeats.append(dict(models=models, fold_of=fold_of, choice=choice))
joblib.dump(dict(methods=ml.METHODS, repeats=repeats), "results/ml/router_nb_models.joblib")
print("25 models saved; all 2,055 choices equal results/ml/choices.csv")
