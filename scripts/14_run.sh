#!/usr/bin/env bash
# Repeat of the query energy runs with equal threads (a bit over 2 hours, asks for your sudo password once).
# Before: charger in, Wi-Fi on, browser and VS Code closed.
# Usage:  bash scripts/14_run.sh            bash scripts/14_run.sh --dry-run   (only shows the order)
cd "$(dirname "$0")/.." || exit 1
source .venv/bin/activate || exit 1
if [ "$1" != "--dry-run" ]; then
  if ! grep -qx 1 /sys/class/power_supply/A*/online; then echo "STOP: plug in the charger, then run this again."; exit 1; fi
  if ! getent hosts github.com >/dev/null; then echo "STOP: turn Wi-Fi on (Pyserini needs it to start), then run this again."; exit 1; fi
  if command -v powerprofilesctl >/dev/null && [ "$(powerprofilesctl get)" != balanced ]; then echo "STOP: set the power mode to Balanced, then run this again."; exit 1; fi
fi
HF_HUB_OFFLINE=1 PERF_CMD="sudo perf" systemd-inhibit --what=sleep:idle python scripts/14_run_all.py "$@"
