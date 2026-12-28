"""Step 7: the full energy experiment.

4 methods (BM25, mDPR, hybrid, router) x N repetitions (default 10) on the 411 DEV queries, in a random order
(fixed seed, so the order is saved and repeatable). Each run is one call of
scripts/07_measure.py (load, warm-up, 60 s cool-down, 30 s idle, >= 30 s measured).
Every run is kept. If it stops, start it again: finished runs are skipped.

Usage:  PERF_CMD="sudo perf" python scripts/07_run_all.py
        python scripts/07_run_all.py --dry-run          # only print the order
"""
import argparse, csv, os, random, subprocess, sys, threading, time

ap = argparse.ArgumentParser()
ap.add_argument("--reps", type=int, default=10)
ap.add_argument("--seed", type=int, default=42)
ap.add_argument("--cooldown", type=int, default=60)
ap.add_argument("--tag", default="final")
ap.add_argument("--dry-run", action="store_true")
a = ap.parse_args()

plan = [(m, r) for r in range(1, a.reps + 1) for m in ("bm25", "mdpr", "hybrid", "router")]
random.Random(a.seed).shuffle(plan)

runs = "results/perf/runs.csv"
done = set()
if os.path.exists(runs):
    with open(runs) as f:
        for row in csv.DictReader(f):
            if row["tag"] == a.tag:
                done.add((row["method"], int(row["rep"])))
todo = [p for p in plan if p not in done]
print(f"{len(plan)} runs planned, {len(done)} already done, {len(todo)} to do")
for i, (m, r) in enumerate(plan, 1):
    print(f"  {i:2d}. {m:6s} rep {r}{'  (done)' if (m, r) in done else ''}")
if a.dry_run or not todo:
    sys.exit(0)

# keep the sudo password alive for the whole experiment
if os.environ.get("PERF_CMD", "").startswith("sudo"):
    if subprocess.call(["sudo", "-v"]) != 0:
        sys.exit("sudo is needed")
    def keep():
        while True:
            time.sleep(60); subprocess.call(["sudo", "-n", "-v"])
    threading.Thread(target=keep, daemon=True).start()

t0 = time.time()
for n, (m, r) in enumerate(todo, 1):
    print(f"\n=== run {n}/{len(todo)}: {m} rep {r}  ({(time.time() - t0) / 60:.0f} min so far)", flush=True)
    rc = subprocess.call([sys.executable, "scripts/07_measure.py", "--method", m, "--rep", str(r),
                          "--split", "dev", "--cooldown", str(a.cooldown), "--tag", a.tag])
    if rc != 0:
        print(f"!! run {m} rep {r} failed (exit {rc}); it is not in runs.csv. Start again to retry it.")
print(f"\nfinished in {(time.time() - t0) / 60:.0f} min")
