"""Step 5: hybrid run = BM25 + mDPR merged with Reciprocal Rank Fusion (RRF).

RRF score of a passage d = sum over the two runs of 1 / (k + rank of d in that run), k = 60.
A passage missing from a run adds nothing for that run. Ranks start at 1.
Keeps the top 1,000 passages per query. Ties are broken by passage id, so the result
is always the same.

This script makes the run file for the quality scores only. The energy-measured hybrid
(Step 7) runs both searches live and merges them in the same way.

Usage:  python scripts/06_hybrid_rrf.py
"""
import argparse
from collections import defaultdict

ap = argparse.ArgumentParser()
ap.add_argument("--bm25", default="results/run_bm25.txt")
ap.add_argument("--mdpr", default="results/run_mdpr.txt")
ap.add_argument("--out", default="results/run_hybrid.txt")
ap.add_argument("--k", type=int, default=60)
ap.add_argument("--depth", type=int, default=1000)
a = ap.parse_args()


def read_run(path):
    """qid -> list of docids in rank order."""
    run = defaultdict(list)
    with open(path, encoding="utf-8") as f:
        for line in f:
            qid, _, docid, rank, _, _ = line.split()
            run[qid].append((int(rank), docid))
    return {q: [d for _, d in sorted(v)] for q, v in run.items()}


def rrf(runs, k, depth):
    """runs: list of ranked docid lists for ONE query -> fused list of (docid, score)."""
    score = defaultdict(float)
    for ranked in runs:
        for rank, d in enumerate(ranked, start=1):
            score[d] += 1.0 / (k + rank)
    fused = sorted(score.items(), key=lambda x: (-x[1], x[0]))
    return fused[:depth]


if __name__ == "__main__":
    bm25, mdpr = read_run(a.bm25), read_run(a.mdpr)
    assert set(bm25) == set(mdpr), "the two runs do not have the same queries"
    with open(a.out, "w", encoding="utf-8") as out:
        for qid in bm25:
            for rank, (d, s) in enumerate(rrf([bm25[qid], mdpr[qid]], a.k, a.depth), start=1):
                out.write(f"{qid} Q0 {d} {rank} {s:.8f} hybrid\n")
    print(f"{len(bm25)} queries, wrote {a.out}")
