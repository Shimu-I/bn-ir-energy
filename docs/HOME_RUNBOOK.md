# Run when you are home (in this order)

1. Commit and push patch 16 (Step 5 scores).
2. Apply patch 17, then run the perf check: `PERF_CMD="sudo perf" bash scripts/07_perf_check.sh`
3. Send the full output back. Only after the check works, run the pilot: `PERF_CMD="sudo perf" bash scripts/07_pilot.sh`
4. Commit the pilot results (message written after you see the numbers).

If `perf` works without sudo (paranoid value 0 or 1, or `perf --version` plus the 2 s count works), leave out `PERF_CMD`.
If the energy event name is different, `perf list | grep -i energy` shows it; use `--events NAME_PKG,NAME_CORE`.
