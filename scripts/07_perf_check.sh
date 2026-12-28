#!/usr/bin/env bash
# Step 6: can this laptop count energy with perf?  Usage: PERF_CMD="sudo perf" bash scripts/07_perf_check.sh
PERF=${PERF_CMD:-perf}
echo "== perf version";       $PERF --version
echo "== perf_event_paranoid (2 = users cannot count system-wide; use sudo)"; cat /proc/sys/kernel/perf_event_paranoid
echo "== energy events listed"; $PERF list 2>/dev/null | grep -i energy
echo "== 2 s energy count"
$PERF stat -a -e power/energy-pkg/,power_core/energy-core/ -- sleep 2 2>&1 | tail -12
echo "== on/off control test (counts only 1 s out of 3 s)"
cd "$(dirname "$0")/.." && python scripts/07_measure.py --method idle --idle-seconds 1 --cooldown 0 --tag check --out results/perf/check.csv 2>&1 | tail -3
