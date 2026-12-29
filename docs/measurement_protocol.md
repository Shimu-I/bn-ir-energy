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
- Power mode: Balanced during all runs, confirmed by the author from the Ubuntu power settings; the run files do not record it. "Automatic Power Saver" was on, but it only acts when the battery is low, and the battery was at 67% or more during the runs.
- Charger: the battery history shows no discharging during Step 7 (01:39 to 03:36) or Step 8 (03:58 to 04:36). The charger was out only between and after them (about 03:39 to 03:53, and from 04:44).

## Equal threads (from the evening of 29 December 2026)
- Every method uses 6 threads for the encoder and for FAISS (one per real core), and loads the libraries in the same order. The script stops if this is not true.
- In the first runs FAISS used 12 threads for mDPR but 6 for the hybrid and the router. All query energy runs are therefore repeated with `scripts/14_run.sh`: 4 methods x 10 repetitions, random order (seed 43), 60 s cool-down.
- A run with idle power above 2.0 W is kept but not used, and is repeated.

## Step 8: build-stage energy
Same idea as the query runs: load, 60 s cool-down, 30 s idle, then a measured window of at least 30 s. 5 repetitions per stage, random order (seed 42), all runs kept in `results/perf/build_runs.csv`. Same conditions, Wi-Fi on.

| Stage | What is inside the window | Not measured |
|---|---|---|
| BM25 index | Two whole builds of the 297,265 passages (Bengali analyzer, one thread, same options as the ready-made index) | Java start, writing the passage file |
| mDPR encoding | 1,000 random passages per repetition (5,000 in total, never the same one twice), same settings as Step 3 (cls, title + text, 256 tokens), batch 32 | Model loading, first warm-up batch |
| FAISS index | Whole builds: add 297,265 vectors and save the file | Loading the vectors |

- The encoding energy is scaled to 297,265 passages and always labelled **estimated**. Kaggle energy is never used.
- Builds are written to the Linux disk (`~/.cache/bn-ir-energy-build`, emptied after each run), because the project is on an NTFS disk whose driver uses extra processor time.
- BM25 always does two builds, because one takes about 30 s and the number of builds must not differ between runs.
- Check on 29 December: our own BM25 index gives exactly the same top 1,000 as the ready-made one for all 411 dev queries (nDCG@10 0.5079).

## Known limits
- Idle power can drift between runs; that is why idle is measured in every run.
- RAPL measures the CPU package, not the whole laptop (screen, SSD, fans are outside it).
