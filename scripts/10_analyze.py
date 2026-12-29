"""Step 9: statistics, trade-off and graph for BM25, mDPR and hybrid (Blocks 6 and 7 of the proposal).

Reads   results/run_*.txt (quality per query, trec_eval), results/perf/equal_threads_runs.csv,
        results/build_energy.csv
Writes  results/per_query.csv   nDCG@10, Recall@100, MRR@10 of every query and method
        results/summary.csv     one row per method and measure: n, median, mean, SD, 95% CI
        results/tests.csv       pairwise tests with Holm correction
        results/tradeoff.csv    incremental cost (Eq. 3) and dominated methods
        results/figures/quality_energy.png and .pdf

Rules
  * Energy and latency: 10 runs per method, two-sided Mann-Whitney test.
  * Quality: 411 paired queries, two-sided Wilcoxon signed-rank test (ties between methods are dropped).
  * Holm correction over the 3 method pairs, separately for each measure. 95% CI = t interval of the mean
    (cut at 1.0 for the quality scores).
  * Dominated (proposal): uses more energy without a better mean quality.
  * The router runs are not used (see docs/REVIEW.md, Step 7).

Usage:  python scripts/10_analyze.py
"""
import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ap = argparse.ArgumentParser()
ap.add_argument("--runs", default="results/perf/equal_threads_runs.csv"); ap.add_argument("--tag", default="equal_threads")
a = ap.parse_args(); RUNS, TAG = a.runs, a.tag
METHODS, NAMES = ["bm25", "mdpr", "hybrid"], {"bm25": "BM25", "mdpr": "mDPR", "hybrid": "Hybrid"}
PAIRS = [("bm25", "mdpr"), ("bm25", "hybrid"), ("mdpr", "hybrid")]
QUALITY = ["ndcg_at_10", "recall_at_100", "mrr_at_10"]


def trec(job):
    m, flags = job
    out = subprocess.run([sys.executable, "-m", "pyserini.eval.trec_eval", "-c", "-q", *flags,
                          "miracl-v1.0-bn-dev", f"results/run_{m}.txt"], capture_output=True, text=True, check=True).stdout
    name = {"ndcg_cut_10": "ndcg_at_10", "recall_100": "recall_at_100", "recip_rank": "mrr_at_10"}
    rows = [line.split() for line in out.splitlines()]
    return [(m, name[p[0]], p[1], float(p[2])) for p in rows if len(p) == 3 and p[0] in name and p[1] != "all"]


# ---------- data ----------
jobs = [(m, f) for m in METHODS for f in (["-m", "ndcg_cut.10", "-m", "recall.100"], ["-M", "10", "-m", "recip_rank"])]
with ThreadPoolExecutor(3) as ex:
    q = pd.DataFrame([r for part in ex.map(trec, jobs) for r in part], columns=["method", "measure", "qid", "value"])
pq = q.pivot(index="qid", columns=["measure", "method"], values="value")
assert pq.shape == (411, 9) and not pq.isna().any().any(), pq.shape
flat = pq.copy(); flat.columns = [f"{a}_{b}" for a, b in flat.columns]
flat.sort_index(axis=1).to_csv("results/per_query.csv")

runs = pd.read_csv(RUNS)
runs = runs[(runs.tag == TAG) & runs.method.isin(METHODS) & (runs.idle_power_w <= 2.0)]
assert (runs.groupby("method").size() == 10).all() and (runs.split == "dev").all()
data = {(x, m): pq[x][m].values for x in QUALITY for m in METHODS}
for col, x in (("net_j_per_query", "energy_j_per_query"), ("latency_ms", "latency_ms")):
    data.update({(x, m): runs[runs.method == m][col].values for m in METHODS})


# ---------- summary ----------
def ci(v):
    return stats.t.interval(0.95, len(v) - 1, loc=np.mean(v), scale=stats.sem(v))


rows = []
for x in QUALITY + ["energy_j_per_query", "latency_ms"]:
    for m in METHODS:
        v = data[x, m]; lo, hi = ci(v)
        hi = min(hi, 1.0) if x in QUALITY else hi       # a score cannot be above 1
        rows.append(dict(measure=x, method=NAMES[m], n=len(v), unit="queries" if x in QUALITY else "runs", median=np.median(v),
                         mean=v.mean(), sd=v.std(ddof=1), ci95_low=lo, ci95_high=hi))
summary = pd.DataFrame(rows).round(4)
summary.to_csv("results/summary.csv", index=False)

# ---------- tests ----------
rows = []
for x in QUALITY + ["energy_j_per_query", "latency_ms"]:
    part = []
    for a, b in PAIRS:
        va, vb = data[x, a], data[x, b]
        r = dict(measure=x, a=NAMES[a], b=NAMES[b], mean_diff_b_minus_a=vb.mean() - va.mean())
        if x in QUALITY:
            d = vb - va
            r.update(test="Wilcoxon signed-rank", b_better=int((d > 0).sum()), equal=int((d == 0).sum()),
                     a_better=int((d < 0).sum()), p=stats.wilcoxon(vb, va).pvalue)
            r["diff_ci95_low"], r["diff_ci95_high"] = ci(d)
        else:
            r.update(test="Mann-Whitney", p=stats.mannwhitneyu(va, vb, alternative="two-sided", method="exact").pvalue)
        part.append(r)
    ps = np.array([r["p"] for r in part]); order = ps.argsort(); worst = 0.0     # Holm
    for k, i in enumerate(order):
        worst = max(worst, min(1.0, (len(ps) - k) * ps[i])); part[i]["p_holm"] = worst
    rows += part
tests = pd.DataFrame(rows)
tests["significant_5pct"] = tests.p_holm < 0.05
cols = ["measure", "a", "b", "mean_diff_b_minus_a", "diff_ci95_low", "diff_ci95_high", "b_better", "equal", "a_better",
        "test", "p", "p_holm", "significant_5pct"]
tests = tests[cols]
for c in ("b_better", "equal", "a_better"):
    tests[c] = tests[c].astype("Int64")
for c in ("mean_diff_b_minus_a", "diff_ci95_low", "diff_ci95_high"):
    tests[c] = tests[c].round(4)
for c in ("p", "p_holm"):
    tests[c] = tests[c].map(lambda v: f"{v:.3g}")
tests.to_csv("results/tests.csv", index=False)

# ---------- trade-off ----------
rows = []
for a, b in PAIRS:                                      # b always uses more energy than a
    de = data["energy_j_per_query", b].mean() - data["energy_j_per_query", a].mean()
    dq = {x: data[x, b].mean() - data[x, a].mean() for x in QUALITY}
    assert de > 0
    t = tests[(tests.measure == "ndcg_at_10") & (tests.a == NAMES[a]) & (tests.b == NAMES[b])].iloc[0]
    rows.append(dict(a=NAMES[a], b=NAMES[b], extra_j_per_query=round(de, 4), ndcg_gain=round(dq["ndcg_at_10"], 4),
                     incremental_cost_j_per_ndcg=round(de / dq["ndcg_at_10"], 2) if dq["ndcg_at_10"] > 0 else "",
                     ndcg_gain_significant=bool(t.significant_5pct),
                     b_dominated_on=", ".join(x for x in QUALITY if dq[x] <= 0) or "none"))
trade = pd.DataFrame(rows); trade.to_csv("results/tradeoff.csv", index=False)

# ---------- graph: quality against energy, one panel per main quality measure ----------
INK, SOFT = "#191919", "#666666"
STYLE = {"bm25": ("#257de0", "o"), "mdpr": ("#f47230", "s"), "hybrid": ("#00b894", "D")}   # shape too, for print
plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans", "pdf.fonttype": 42})
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.3), layout="constrained")
for ax, x, title in zip(axes, QUALITY[:2], ["nDCG@10 (top of the ranking)", "Recall@100 (relevant passages found)"]):
    for m in METHODS:
        color, shape = STYLE[m]
        e, v = data["energy_j_per_query", m].mean(), data[x, m]
        lo, hi = ci(v); hi = min(hi, 1.0)
        ax.plot([e, e], [lo, hi], color=color, lw=2, solid_capstyle="round", zorder=2)
        ax.plot(e, v.mean(), shape, color=color, ms=9, mec="white", mew=1.5, zorder=3)
        left = m == "mdpr"
        ax.annotate(f"{NAMES[m]}\n{v.mean():.3f}", (e, v.mean()), xytext=(-10 if left else 10, 0), textcoords="offset points",
                    ha="right" if left else "left", va="center", color=INK, fontsize=9,
                    bbox=dict(facecolor="white", edgecolor="none", pad=1))
    ax.set_title(title, loc="left", color=INK, fontsize=10)
    ax.set_xlabel("Net energy per query (J)", color=SOFT)
    ax.set_xlim(0, 3)
    ax.grid(axis="y", color="#e6e6e6", lw=0.8); ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False); ax.spines["bottom"].set_color("#bbbbbb")
    ax.tick_params(colors=SOFT, length=0)
axes[0].set_ylim(0.4, 0.8); axes[1].set_ylim(0.86, 1.012); axes[1].set_yticks(np.arange(0.86, 1.001, 0.02))
fig.supxlabel("Mean of 411 queries; lines are 95% confidence intervals. The y axes do not start at 0. "
              "Indexing energy is not included.", fontsize=7.5, color=SOFT)
os.makedirs("results/figures", exist_ok=True)
fig.savefig("results/figures/quality_energy.png", dpi=200); fig.savefig("results/figures/quality_energy.pdf")

pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30)
for name, t in (("SUMMARY", summary), ("TESTS", tests), ("TRADE-OFF", trade)):
    print(f"\n{name}\n{t.to_string(index=False)}")
