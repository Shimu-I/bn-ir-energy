#!/usr/bin/env bash
# Step 12: router energy, latency per query and peak memory (roughly 75 minutes, asks for your sudo password once).
# Before: charger in, Wi-Fi on, browser and VS Code closed.
# Usage:  bash scripts/13_run.sh            bash scripts/13_run.sh --dry-run   (only shows the order)
cd "$(dirname "$0")/.." || exit 1
source .venv/bin/activate || exit 1
if [ "$1" != "--dry-run" ]; then
  if ! grep -qx 1 /sys/class/power_supply/A*/online; then echo "STOP: plug in the charger, then run this again."; exit 1; fi
  if ! getent hosts github.com >/dev/null; then echo "STOP: turn Wi-Fi on (Pyserini needs it to start), then run this again."; exit 1; fi
fi
HF_HUB_OFFLINE=1 PERF_CMD="sudo perf" systemd-inhibit --what=sleep:idle python scripts/13_run_all.py "$@"
