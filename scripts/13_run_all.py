"""Step 12: energy of the naive Bayes router, next to mDPR in the same session, then latency per query and peak memory.

10 router runs + 10 mDPR runs on the 411 dev queries, random order with a fixed seed, every run kept in
results/perf/router_runs.csv. Then one timing run per method (no perf) in results/perf/timing/.
If it stops, start it again: finished runs are skipped. Start it with scripts/13_run.sh.
"""
import argparse, csv, os, random, subprocess, sys, threading, time

ap = argparse.ArgumentParser(); ap.add_argument("--dry-run", action="store_true"); a = ap.parse_args()
OUT, TIMING = "results/perf/router_runs.csv", "results/perf/timing"
plan = [(m, r) for r in range(1, 11) for m in ("router_nb", "mdpr")]
random.Random(42).shuffle(plan)
done = set()
if os.path.exists(OUT):
    with open(OUT) as f:
        done = {(r["method"], int(r["rep"])) for r in csv.DictReader(f) if r["tag"] == "step12"}
todo = [p for p in plan if p not in done]
timing = [m for m in ("bm25", "mdpr", "hybrid", "router_nb") if not os.path.exists(f"{TIMING}/{m}.csv")]
print(f"{len(plan)} energy runs planned, {len(todo)} to do; {len(timing)} timing runs to do")
for i, (m, r) in enumerate(plan, 1):
    print(f"  {i:2d}. {m:9s} rep {r}{'  (done)' if (m, r) in done else ''}")
if a.dry_run:
    sys.exit(0)
if not os.path.exists("results/ml/router_nb_models.joblib"):
    sys.exit("run scripts/13_router_models.py first")
if todo:
    if subprocess.call(["sudo", "-v"]) != 0:
        sys.exit("sudo is needed")

    def keep():                                   # keep the sudo password alive
        while True:
            time.sleep(60); subprocess.call(["sudo", "-n", "-v"])
    threading.Thread(target=keep, daemon=True).start()

t0, failed = time.time(), 0
base = [sys.executable, "scripts/07_measure.py", "--split", "dev"]
jobs = [(f"{m} rep {r}", ["--method", m, "--rep", str(r), "--tag", "step12", "--cooldown", "60", "--out", OUT]) for m, r in todo]
jobs += [(f"timing {m}", ["--method", m, "--cooldown", "60", "--timing-dir", TIMING]) for m in timing]
for n, (name, args) in enumerate(jobs, 1):
    print(f"\n=== run {n}/{len(jobs)}: {name}  ({(time.time() - t0) / 60:.0f} min so far)", flush=True)
    if subprocess.call(base + args) != 0:
        failed += 1; print(f"!! {name} failed and is not saved. Start again to retry it.")
print(f"\nfinished in {(time.time() - t0) / 60:.0f} min, {failed} failed")
sys.exit(1 if failed else 0)
