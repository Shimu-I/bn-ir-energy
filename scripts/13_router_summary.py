"""Step 12: results of the router. Reads results/perf/equal_threads_runs.csv and results/perf/timing_equal_threads/*.csv. Writes results/router_energy.csv and results/latency_memory.csv.

Rule, fixed before the runs: the router saves energy only if its mean net energy per query is below that of mDPR in the
same session and the two-sided Mann-Whitney test gives p < 0.05. Usage:  python scripts/13_router_summary.py
"""
import argparse, os
import numpy as np, pandas as pd
from scipy import stats

ap = argparse.ArgumentParser()
ap.add_argument("--runs", default="results/perf/equal_threads_runs.csv"); ap.add_argument("--timing", default="results/perf/timing_equal_threads")
ap.add_argument("--tag", default="equal_threads")
ap.add_argument("--out", default="results"); ap.add_argument("--reps", type=int, default=10)
a = ap.parse_args()
R = pd.read_csv(a.runs)
R = R[(R.tag == a.tag) & R.method.isin(["router_nb", "mdpr"]) & (R.idle_power_w <= 2.0)]     # rule fixed before the runs
assert (R.groupby("method").size() == a.reps).all() and set(R.method) == {"router_nb", "mdpr"}, R.groupby("method").size()
rows = []
for m in ("mdpr", "router_nb"):
    for x in ("net_j_per_query", "latency_ms", "avg_power_w", "idle_power_w"):
        v = R[R.method == m][x]; h = stats.t.ppf(.975, len(v) - 1) * stats.sem(v)
        rows.append(dict(method=m, measure=x, runs=len(v), mean=v.mean(), sd=v.std(), ci95_low=v.mean() - h, ci95_high=v.mean() + h))
E = pd.DataFrame(rows)
for x in ("net_j_per_query", "latency_ms"):
    v, w = (R[R.method == m][x] for m in ("router_nb", "mdpr"))
    p = stats.mannwhitneyu(v, w).pvalue
    print(f"{x}: router {v.mean():.4f}, mDPR {w.mean():.4f}, change {100 * (v.mean() / w.mean() - 1):+.1f}%, p = {p:.3g}")
    E.loc[(E.method == "router_nb") & (E.measure == x), "p_vs_mdpr"] = p
s = pd.read_csv("results/summary.csv"); old = s[(s.measure == "energy_j_per_query") & (s.method == "mDPR")]["mean"].iloc[0]
new = R[R.method == "mdpr"].net_j_per_query.mean()
print(f"session check: mDPR {new:.4f} J now, {old:.4f} J in Step 7 ({100 * (new / old - 1):+.1f}%)")
E.round(5).to_csv(f"{a.out}/router_energy.csv", index=False)
rows = []
for m in ("bm25", "mdpr", "hybrid", "router_nb"):
    f = f"{a.timing}/{m}.csv"
    if not os.path.exists(f):
        print("no timing file for", m); continue
    t = pd.read_csv(f); q = t.groupby("query_no").ms.median()        # median of 3 readings of each query
    rows.append(dict(method=m, queries=len(q), median_ms=q.median(), p95_ms=np.percentile(q, 95), max_ms=q.max(), peak_memory_mib=t.peak_memory_mib.iloc[0]))
L = pd.DataFrame(rows).round(2); L.to_csv(f"{a.out}/latency_memory.csv", index=False)
print(E.round(4).to_string(index=False)); print(L.to_string(index=False))
