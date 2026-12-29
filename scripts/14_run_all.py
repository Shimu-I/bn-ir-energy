"""Repeat of the query energy runs (Steps 7 and 12) with the same thread count for every method.

Why: in the first runs FAISS used 12 threads for mDPR but 6 for the hybrid and the router (docs/REVIEW.md).
1. Timing run of every method (no perf). Then a fairness test: the same queries must take the same time in the mDPR
   program and in the router program (at most 5% apart). If not, it stops here, before the long part.
2. 10 runs each of BM25, mDPR, hybrid and router on the 411 dev queries, random order with a fixed seed.
Rule fixed before the runs: a run with idle power above 2.0 W is kept in the file but not used, and is repeated.
Rows go to results/perf/equal_threads_runs.csv. If it stops, start it again: finished runs are skipped.
Start it with scripts/14_run.sh.
"""
import argparse, csv, os, random, subprocess, sys, threading, time

ap = argparse.ArgumentParser(); ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--check-only", action="store_true")
ap.add_argument("--timing", default="results/perf/timing_equal_threads"); a = ap.parse_args()
OUT, TAG, MAX_IDLE, MAX_GAP = "results/perf/equal_threads_runs.csv", "equal_threads", 2.0, 0.05
METHODS = ["bm25", "mdpr", "hybrid", "router_nb"]


def valid():
    if not os.path.exists(OUT):
        return set()
    with open(OUT) as f:
        return {(r["method"], int(r["rep"])) for r in csv.DictReader(f) if r["tag"] == TAG and float(r["idle_power_w"]) <= MAX_IDLE}


def fair():
    """Queries that the router sends to mDPR: time in the router program against time in the mDPR program."""
    import joblib, pandas as pd
    from pyserini.search import get_topics
    choice = joblib.load("results/ml/router_nb_models.joblib")["repeats"][0]["choice"]      # timing runs use repeat 1
    keep = [i for i, q in enumerate(get_topics("miracl-v1.0-bn-dev")) if choice[str(q)] == "mdpr"]
    t = {m: pd.read_csv(f"{a.timing}/{m}.csv").groupby("query_no").ms.median()[keep].mean() for m in ("mdpr", "router_nb")}
    gap = t["router_nb"] / t["mdpr"] - 1
    print(f"fairness test on {len(keep)} queries: mDPR program {t['mdpr']:.1f} ms, router program {t['router_nb']:.1f} ms, gap {100 * gap:+.1f}%")
    return abs(gap) <= MAX_GAP


if a.check_only:
    sys.exit(0 if fair() else 1)
plan = [(m, r) for r in range(1, 11) for m in METHODS]
random.Random(43).shuffle(plan)
timing = [m for m in METHODS if not os.path.exists(f"{a.timing}/{m}.csv")]
print(f"{len(timing)} timing runs to do, then {len(plan)} energy runs, {len(valid())} already done")
if a.dry_run:
    print("order:", ", ".join(f"{m} {r}" for m, r in plan)); sys.exit(0)
if subprocess.call(["sudo", "-v"]) != 0:
    sys.exit("sudo is needed")


def keep_sudo():
    while True:
        time.sleep(60); subprocess.call(["sudo", "-n", "-v"])


threading.Thread(target=keep_sudo, daemon=True).start()
t0, base = time.time(), [sys.executable, "scripts/07_measure.py", "--split", "dev", "--cooldown", "60"]
for m in timing:
    print(f"\n=== timing {m}  ({(time.time() - t0) / 60:.0f} min so far)", flush=True)
    if subprocess.call(base + ["--method", m, "--timing-dir", a.timing]) != 0:
        sys.exit(f"timing {m} failed. Start again to retry it.")
if not fair():
    sys.exit("STOP: the programs are still not equal, so the long part was not started. Tell this to the person checking the results.")
for attempt in range(1, 4):                       # rounds 2 and 3 only repeat failed runs and runs with a high idle reading
    todo = [p for p in plan if p not in valid()]
    if not todo:
        break
    for n, (m, r) in enumerate(todo, 1):
        print(f"\n=== round {attempt}, run {n}/{len(todo)}: {m} rep {r}  ({(time.time() - t0) / 60:.0f} min so far)", flush=True)
        subprocess.call(base + ["--method", m, "--rep", str(r), "--tag", TAG, "--out", OUT])
        if (m, r) not in valid():
            print(f"!! {m} rep {r} is not usable (failed or idle power above {MAX_IDLE} W); it will be repeated.")
left = [p for p in plan if p not in valid()]
print(f"\nfinished in {(time.time() - t0) / 60:.0f} min, {len(plan) - len(left)} of {len(plan)} runs usable")
sys.exit(1 if left else 0)
