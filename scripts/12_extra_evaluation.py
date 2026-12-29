"""Step 13 of the research plan (faculty suggestion F5): extra evaluation that needs no new runs.

These measures are supplementary. The main measures stay nDCG@10 and Recall@100, and RRF stays at k = 60.
The list of measures and of k values was fixed before the results were seen.

Reads   results/run_*.txt, results/perf/equal_threads_runs.csv
Writes  results/extra/quality.csv     MAP, Precision@10, Recall@10, Recall@1000, nDCG@100: mean and 95% CI
        results/extra/tests.csv       wins, ties, losses and Wilcoxon per method pair (Holm over 3 pairs per measure)
        results/extra/rrf_k.csv       hybrid quality for other RRF k values, compared with mDPR and with k = 60
        results/extra/energy_delay.csv  energy-delay product per query (J x s), 10 runs per method

Usage:  python scripts/12_extra_evaluation.py
"""
import importlib.util
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
from scipy import stats

METHODS, NAMES = ["bm25", "mdpr", "hybrid"], {"bm25": "BM25", "mdpr": "mDPR", "hybrid": "Hybrid"}
PAIRS = [("bm25", "mdpr"), ("bm25", "hybrid"), ("mdpr", "hybrid")]
EXTRA = {"map": "MAP", "P_10": "Precision@10", "recall_10": "Recall@10", "recall_1000": "Recall@1000", "ndcg_cut_100": "nDCG@100"}
MAIN = {"ndcg_cut_10": "nDCG@10", "recall_100": "Recall@100"}
FLAGS = ["-m", "map", "-m", "P.10", "-m", "recall.10,100,1000", "-m", "ndcg_cut.10,100"]
KS = [10, 30, 60, 100, 200]
OUT = "results/extra"

spec = importlib.util.spec_from_file_location("rrf06", "scripts/06_hybrid_rrf.py")
rrf06 = importlib.util.module_from_spec(spec); spec.loader.exec_module(rrf06)


def trec(path):
    """Table: one row per query, one column per measure."""
    out = subprocess.run([sys.executable, "-m", "pyserini.eval.trec_eval", "-c", "-q", *FLAGS, "miracl-v1.0-bn-dev", path],
                         capture_output=True, text=True, check=True).stdout
    names = {**EXTRA, **MAIN}
    rows = [p for p in (x.split() for x in out.splitlines()) if len(p) == 3 and p[0] in names and p[1] != "all"]
    t = pd.DataFrame(rows, columns=["m", "qid", "v"]).astype({"v": float}).pivot(index="qid", columns="m", values="v").rename(columns=names)
    assert t.shape == (411, 7) and not t.isna().any().any(), (path, t.shape)
    return t.sort_index()


def ci(v):
    return stats.t.interval(0.95, len(v) - 1, loc=np.mean(v), scale=stats.sem(v))


def holm(p):
    p = np.asarray(p); o = p.argsort(); out = np.empty(len(p)); w = 0.0
    for k, i in enumerate(o):
        w = max(w, min(1, (len(p) - k) * p[i])); out[i] = w
    return out


def compare(a, b):
    d = (b - a).values; lo, hi = ci(d)
    return dict(mean_diff_b_minus_a=d.mean(), diff_ci95_low=lo, diff_ci95_high=hi, b_better=int((d > 0).sum()),
                equal=int((d == 0).sum()), a_better=int((d < 0).sum()), p=stats.wilcoxon(b, a).pvalue if d.any() else 1.0)


os.makedirs(OUT, exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    b, m = rrf06.read_run("results/run_bm25.txt"), rrf06.read_run("results/run_mdpr.txt")
    paths = {x: f"results/run_{x}.txt" for x in METHODS}
    for k in KS:
        paths[k] = f"{tmp}/k{k}.txt"
        with open(paths[k], "w") as f:
            for q in b:
                f.writelines(f"{q} Q0 {d} {r} {s:.8f} k{k}\n" for r, (d, s) in enumerate(rrf06.rrf([b[q], m[q]], k, 1000), 1))
    with ThreadPoolExecutor(4) as ex:
        T = dict(zip(paths, ex.map(trec, paths.values())))
assert np.allclose(T[60], T["hybrid"]), "k = 60 must give the hybrid run again"
old = pd.read_csv("results/per_query.csv", dtype={"qid": str}).set_index("qid").sort_index()
for x in METHODS:
    assert np.allclose(T[x]["nDCG@10"], old[f"ndcg_at_10_{x}"]) and np.allclose(T[x]["Recall@100"], old[f"recall_at_100_{x}"])

rows = []
for e in EXTRA.values():
    for x in METHODS:
        v = T[x][e]; lo, hi = ci(v); rows.append(dict(measure=e, method=NAMES[x], mean=v.mean(), sd=v.std(), ci95_low=lo, ci95_high=min(hi, 1)))
Q = pd.DataFrame(rows).round(4); Q.to_csv(f"{OUT}/quality.csv", index=False)

rows = []
for e in EXTRA.values():
    part = [dict(measure=e, a=NAMES[x], b=NAMES[y], **compare(T[x][e], T[y][e])) for x, y in PAIRS]
    for r, h in zip(part, holm([r["p"] for r in part])):
        rows.append({**r, "p_holm": h, "significant_5pct": h < 0.05})
W = pd.DataFrame(rows); W.to_csv(f"{OUT}/tests.csv", index=False, float_format="%.6g")

rows = []
for e in MAIN.values():
    part = [dict(measure=e, k=k, hybrid_mean=T[k][e].mean(), diff_vs_k60=T[k][e].mean() - T[60][e].mean(),
                 **{n.replace("b_better", "hybrid_better").replace("a_better", "mdpr_better").replace("b_minus_a", "hybrid_minus_mdpr"): v
                    for n, v in compare(T["mdpr"][e], T[k][e]).items()}) for k in KS]
    for r, h in zip(part, holm([r["p"] for r in part])):
        rows.append({**r, "p_holm": h, "significant_5pct": h < 0.05})
K = pd.DataFrame(rows); K.to_csv(f"{OUT}/rrf_k.csv", index=False, float_format="%.6g")

RUNS, TAG = os.environ.get("RUNS", "results/perf/equal_threads_runs.csv"), os.environ.get("TAG", "equal_threads")
R = pd.read_csv(RUNS); R = R[(R.tag == TAG) & R.method.isin(METHODS) & (R.idle_power_w <= 2.0)]
assert (R.groupby("method").size() == 10).all()
R = R.assign(edp=R.net_j_per_query * R.latency_ms / 1000); rows = []
for x in METHODS:
    v = R[R.method == x].edp; lo, hi = ci(v); rows.append(dict(method=NAMES[x], runs=len(v), edp_js_mean=v.mean(), sd=v.std(), ci95_low=lo, ci95_high=hi))
D = pd.DataFrame(rows); D["times_bm25"] = D.edp_js_mean / D.edp_js_mean[0]; D.to_csv(f"{OUT}/energy_delay.csv", index=False, float_format="%.6g")

pd.set_option("display.width", 250, "display.max_columns", 40)
for t in (Q, W, K, D):
    print(t.round(4).to_string(index=False), "\n")
