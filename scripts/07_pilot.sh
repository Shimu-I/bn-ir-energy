#!/usr/bin/env bash
# Step 6 pilot: one run of each method (idle, bm25, mdpr, hybrid) on 411 training queries.
# Usage: PERF_CMD="sudo perf" bash scripts/07_pilot.sh      (about 10 minutes)
set -e
cd "$(dirname "$0")/.."
for m in idle bm25 mdpr hybrid; do
  echo "=== $m"; python scripts/07_measure.py --method $m --split train --cooldown 20 --tag pilot
done
echo; column -s, -t < results/perf/runs.csv | cut -c1-200
