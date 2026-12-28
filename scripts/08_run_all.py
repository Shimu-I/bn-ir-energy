"""Step 8: all build-stage energy runs (BM25 index, mDPR encoding sample, FAISS index) x 5 repetitions.

Random order with a fixed seed, every run kept. If it stops, start it again: finished runs are skipped.
At the end it writes results/build_energy.csv (scripts/08_build_summary.py).

Usage:  HF_HUB_OFFLINE=1 PERF_CMD="sudo perf" systemd-inhibit --what=sleep:idle python scripts/08_run_all.py
        python scripts/08_run_all.py --dry-run
"""
import argparse, csv, os, random, subprocess, sys, threading, time

ap = argparse.ArgumentParser()
ap.add_argument("--reps", type=int, default=5)
ap.add_argument("--seed", type=int, default=42)
ap.add_argument("--dry-run", action="store_true")
a = ap.parse_args()

plan = [(s, r) for r in range(1, a.reps + 1) for s in ("bm25", "encode", "faiss")]
random.Random(a.seed).shuffle(plan)
RUNS, done = "results/perf/build_runs.csv", set()
if os.path.exists(RUNS):
    with open(RUNS) as f:
        done = {(r["stage"], int(r["rep"])) for r in csv.DictReader(f) if r["tag"] == "build"}
todo = [p for p in plan if p not in done]
print(f"{len(plan)} runs planned, {len(plan) - len(todo)} done, {len(todo)} to do")
for i, (s, r) in enumerate(plan, 1):
    print(f"  {i:2d}. {s:6s} rep {r}{'  (done)' if (s, r) in done else ''}")
if a.dry_run:
    sys.exit(0)

if todo and not os.path.exists("data/corpus_bn/docs.jsonl"):
    if subprocess.call([sys.executable, "scripts/08_prepare_corpus.py"]) != 0:
        sys.exit("could not prepare the passages")
if todo and os.environ.get("PERF_CMD", "").startswith("sudo"):
    if subprocess.call(["sudo", "-v"]) != 0:
        sys.exit("sudo is needed")

    def keep():                                   # keep the sudo password alive
        while True:
            time.sleep(60); subprocess.call(["sudo", "-n", "-v"])
    threading.Thread(target=keep, daemon=True).start()

t0, failed = time.time(), 0
for n, (s, r) in enumerate(todo, 1):
    print(f"\n=== run {n}/{len(todo)}: {s} rep {r}  ({(time.time() - t0) / 60:.0f} min so far)", flush=True)
    if subprocess.call([sys.executable, "scripts/08_build_measure.py", "--stage", s, "--rep", str(r)]) != 0:
        failed += 1
        print(f"!! {s} rep {r} failed and is not saved. Start again to retry it.")
print(f"\nfinished in {(time.time() - t0) / 60:.0f} min, {failed} failed")
if not failed:
    sys.exit(subprocess.call([sys.executable, "scripts/08_build_summary.py"]))
