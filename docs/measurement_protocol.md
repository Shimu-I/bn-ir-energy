# Measurement protocol (Steps 6 and 7)

Follows the submitted proposal: energy is read with Linux `perf`, not CodeCarbon. No GPU energy is measured.

```mermaid
flowchart TD
  A[Load model and index - not measured] --> B[Warm-up: 1 pass over the queries - not measured]
  B --> C[Cool-down 60 s]
  C --> D[Idle window 30 s - perf counts]
  D --> E[Measured window: whole passes of 411 queries until at least 30 s - perf counts]
  E --> F[One row in results/perf/runs.csv + raw perf file]
```

## How perf is switched on and off
`perf stat -D -1 -a -x , -e power/energy-pkg/,power_core/energy-core/ --control fifo:CTL,ACK -- bash -c 'read _ < END'`
starts with counting **off**. `scripts/perf_tools.py` writes `enable` / `disable` into CTL around the window and waits for `ack`.
At the end it writes one line into END, the dummy workload stops and perf prints the totals. No signals, so `sudo perf` works.
Tested here with the software event `task-clock` (only the enabled part was counted). **Not yet tested with real energy counters** - that is what `07_perf_check.sh` is for.

## Numbers we record per run
- `pkg_j`, `core_j`: Joules in the window (package is the main number; cores are never added to package).
- `idle_power_w` = idle package Joules / idle seconds (measured just before, in the same run).
- `net_pkg_j` = pkg_j - idle_power_w x window seconds.
- `net_j_per_query` = net_pkg_j / queries done; `latency_ms` = window seconds / queries done (queries are processed one at a time).

## Rules
- Pilot uses training queries (proposal: training queries are only for script and timing tests). Final runs use the 411 dev queries (`--split dev`).
- Window is at least 30 s; windows are made of whole passes, so the query count is exact.
- Laptop on mains power, same power mode, no other heavy program, screen on. Run `sudo -v` first when using `sudo perf`.
- Final runs (Step 7): 3 methods x 10 repetitions, random order, 60 s cool-down, every run kept.
- BM25 uses the ready-made Pyserini index here, so index **build** energy is measured separately in Step 8.

## Conditions of the final runs (29 December 2026)
- Browser and VS Code closed; sleep blocked with `systemd-inhibit`; laptop charging.
- **Wi-Fi must be on**, although the proposal says network off: Pyserini downloads its index list when it is imported and the run fails without it. This happens during loading, outside the measured windows. `HF_HUB_OFFLINE=1` was set. See `REVIEW.md`, Step 7.
- Keep Wi-Fi on for all later runs too, so the conditions stay the same.

## Known limits
- Idle power can drift between runs; that is why idle is measured in every run.
- RAPL measures the CPU package, not the whole laptop (screen, SSD, fans are outside it).
