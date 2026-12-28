"""Step 8: build-stage summary. Reads results/perf/build_runs.csv, writes results/build_energy.csv.

The encoding row is an ESTIMATE: mean net energy per passage in the local samples x 297,265 passages.
Kaggle energy is never used.
"""
import argparse, os
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--runs", default="results/perf/build_runs.csv")
ap.add_argument("--out", default="results/build_energy.csv")
a = ap.parse_args()
N = 297265
r = pd.read_csv(a.runs)
r = r[r.tag == "build"]
rows = []
for stage, label, how in [
        ("bm25", "BM25 index build", "measured"),
        ("encode", "mDPR passage encoding", "estimated from local samples"),
        ("faiss", "FAISS index build", "measured")]:
    g = r[r.stage == stage]
    if g.empty:
        raise SystemExit(f"no runs for {stage}")
    scale = N / g.units_per_build                       # 1 for the whole-corpus stages
    j, s = g.net_j_per_build * scale, g.seconds_per_build * scale
    rows.append(dict(stage=label, how=how, repetitions=len(g), net_kj_mean=j.mean() / 1000, net_kj_sd=j.std() / 1000,
                     seconds_mean=s.mean(), size_mb="" if stage == "encode" else round(g.bytes_written.iloc[-1] / 1e6, 1)))
t = pd.DataFrame(rows).astype(object)
e, s, m = t.net_kj_mean, t.seconds_mean, t.size_mb
ids = os.path.getsize("indexes/mdpr_docids.txt") / 1e6  # the FAISS index needs this id list
t.loc[2, "size_mb"] = round(m[2] + ids, 1)
for name, ix in (("TOTAL BM25", [0]), ("TOTAL mDPR", [1, 2]), ("TOTAL hybrid", [0, 1, 2])):
    t.loc[len(t)] = [name, "measured" if ix == [0] else "partly estimated", "", e[ix].sum(), "", s[ix].sum(),
                     round(sum(t.size_mb[i] for i in ix if t.size_mb[i] != ""), 1)]
for c in ("net_kj_mean", "net_kj_sd", "seconds_mean"):
    t[c] = [round(float(v), 4) if v != "" else "" for v in t[c]]
t.to_csv(a.out, index=False)
print(t.to_string(index=False)); print("wrote", a.out)
