# Script guide: every script, its step, its time and its date

Last update: 29 December 2026. This file covers all 36 scripts in `scripts/` and the Kaggle notebook.
For folders and result files see `FILES.md`. For the reasons behind each choice see the last section.

**How to read the time column**
- **Logged**: taken from the energy files, the run log or the saved time of the result files of the real run.
- **Timed**: the script was run again on 29 December 2026 on the same laptop, in a separate copy, only to see how long it
  takes. Other programs were open, so these times are approximate. They are not results of the paper.
- **Not recorded**: nobody saved the time, so none is given.

**Dates** are the days the script was really run, in Bangladesh time. "Written" is used when the run date was not saved.
The script number is not always the step number, because some steps were added later.

## Steps 1 to 5: search and quality

| Script | Step | What it does | Time to finish | Date |
|---|---|---|---|---|
| `00_check_model.py` | 1 | Checks that the mDPR model exists online | 1 s (timed) | 21 Dec (written) |
| `01_bm25.py` | 1 | Runs BM25 on the 411 queries and saves the ranking | 37 s (timed); the search alone 17.7 s (logged) | 21 Dec |
| `02_check_encoder.py` | 2 | Tests four ways of making vectors on a small sample | Not recorded; the script says "a few minutes" | 21 Dec |
| `03_encode_kaggle.py` | 3 | Turns passages into vectors, as a script. The real run used the notebook below | See the notebook | 21 Dec (written) |
| `notebooks/step3_kaggle_encode.ipynb` | 3 | Turns all 297,265 passages into vectors on a Kaggle GPU | 13.6 min (logged) | 22 Dec |
| `step3_local.sh` | 3 | Unzips the Kaggle vectors and starts the next script | Not recorded | 22 Dec |
| `04_build_faiss.py` | 3 | Builds the vector index | Not recorded for the full script; building alone 3.3 s (logged in Step 8) | 22 Dec |
| `05_mdpr_search.py` | 4 | Searches the vector index with the 411 queries | 27 s (timed); encoding and search alone 10.8 s (logged) | 22 Dec |
| `06_hybrid_rrf.py` | 5 | Joins the BM25 and mDPR lists with RRF, k = 60 | 2 s (timed) | 22 Dec |
| `evaluate.sh` | 4, 5 | Prints nDCG@10, Recall@100 and MRR@10 of one ranking | 13 s for one ranking (timed) | 22 and 29 Dec |

## Steps 6 and 7: energy of the queries

| Script | Step | What it does | Time to finish | Date |
|---|---|---|---|---|
| `perf_tools.py` | 6 to 8, 12 | Helper. Switches the energy counter on and off. Not started alone | - | Used on 29 Dec |
| `07_perf_check.sh` | 6 | Checks that the laptop can count energy | Not recorded | 29 Dec, 01:05 |
| `07_measure.py` | 6, 7, 12 | One energy run of one method: load, warm up, cool down, read idle power, measure | 2.4 to 3.3 min per run (logged) | 29 Dec |
| `07_pilot.sh` | 6 | Pilot: one run of each method on training queries | 8 min (logged) | 29 Dec, 01:07 to 01:14 |
| `07_run_all.py` | 7 | First full experiment: 40 runs in random order. **Replaced**, because the threads were not equal | 1 h 58 min (logged) | 29 Dec, 01:39 to 03:36 |
| `14_run.sh` | 7, 12, 13 | **Start this one for the final energy runs.** Checks charger, Wi-Fi and power mode, then starts the next script | Same as the next script | 29 Dec |
| `14_run_all.py` | 7, 12, 13 | Final experiment: 4 timing runs, a fairness test, then 40 energy runs with 6 threads for every method | Energy runs 1 h 54 min (logged); the timing runs come before them and need more than 11 min | 29 Dec, energy runs 18:21 to 20:15 |

## Step 8: energy of building the indexes

| Script | Step | What it does | Time to finish | Date |
|---|---|---|---|---|
| `08_prepare_corpus.py` | 8 | Writes the passages to one file. Not measured | 30 s (timed) | 29 Dec, 03:46 |
| `08_run.sh` | 8 | **Start this one.** Checks charger and Wi-Fi, then starts the next script | Same as the next script | 29 Dec |
| `08_run_all.py` | 8 | 15 runs: BM25 index, passage encoding and vector index, 5 times each | 38 min (logged) | 29 Dec, 03:58 to 04:36 |
| `08_build_measure.py` | 8 | One energy run of one build stage | 2.0 to 3.2 min per run (logged) | 29 Dec |
| `08_build_summary.py` | 8 | Makes the table of build energy | 1 s (timed) | 29 Dec, 04:36 |

## Step 9: analysis

| Script | Step | What it does | Time to finish | Date |
|---|---|---|---|---|
| `10_analyze.py` | 9 | All statistics, the trade-off table and the quality-energy graph (Fig. 2) | 13 s (timed) | 29 Dec, final 20:37 |

## Steps 11 to 13: query router and extra measures

| Script | Step | What it does | Time to finish | Date |
|---|---|---|---|---|
| `router_features.py` | 11, 12 | Helper. Turns a query into numbers, such as length and word rarity. Not started alone | - | Used on 29 Dec |
| `09_router.py` | 11 | First small router test with three models. Kept as history | 65 s (timed) | 29 Dec, 01:28 |
| `11_ml_models.py` | 11 | Trains and compares the seven models | At least 2 to 3 min (logged from its files) | 29 Dec, 05:11; final 20:35 |
| `13_router_models.py` | 12 | Saves the naive Bayes models, so each query is routed by a model that never saw it | 3 s (timed) | 29 Dec, last run 20:37 |
| `13_run.sh` | 12 | First try of the router energy. **Replaced** by `14_run.sh`. Do not run it again | Same as the next script | 29 Dec |
| `13_run_all.py` | 12, 13 | 20 energy runs and 4 timing runs of the first try. **Replaced** | 1 h 14 min (logged) | 29 Dec, 05:24 to 06:38 |
| `13_router_summary.py` | 12, 13 | Makes the router energy table and the latency and memory table | 1 s (timed) | 29 Dec, final 20:33 |
| `12_extra_evaluation.py` | 13 | More measures: MAP, Precision@10, other RRF settings, energy-delay product | 14 s (timed) | 29 Dec, final 20:34 |

## Paper figures and a helper

| Script | Step | What it does | Time to finish | Date |
|---|---|---|---|---|
| `15_method_diagram.py` | Paper | Draws the detailed method diagram | 2 s (timed) | 29 Dec, 21:18 |
| `16_method_diagram_simple.py` | Paper | Draws the simple method diagram | 1 s (timed) | 29 Dec, 21:23 |
| `17_method_diagram_pipeline.py` | Paper | Draws the pipeline diagram, **Fig. 1 of the paper** | 2 s (timed) | 29 Dec, 21:29 |
| `18_method_videos.py` | Extra | Makes four narrated videos with subtitles: diagram 15 and diagram 17 step by step, the 10-sample example, and the whole research as a presentation. Output: `videos/` (not in Git) | Joining pictures and sound: about 2.5 min for each diagram video (timed). Voices and pictures come before that | 29 Dec |
| `19_ten_samples.py` | Extra | Calculates the whole method with 10 real questions, for `docs/TEN_SAMPLES.md` | Under 1 min | 29 Dec |
| `progress.sh` | - | Shows how many commits are on GitHub | Not recorded | 22 Dec (written) |

Steps 10, 14, 15 and 16 are writing steps, so they have no script of their own.

## Check of the timed runs
The files made again in the copy were compared with the saved ones. The rankings, scores, statistics and tables were exactly the
same. The three diagrams show the same picture. `13_router_models.py` stops if a choice differs from the saved ones, and it finished.

## Where the reasons are

| Question | File |
|---|---|
| **All decisions** in one place: what, why, how and where | `DECISIONS.md` |
| **What** is done in each step, and when is it finished? | `PLAN.md` |
| **Why** was something changed, and which problems were found? | `REVIEW.md` |
| **How** is energy measured, and under which conditions? | `measurement_protocol.md` |
| **Why** these seven models, and **how** is one chosen? | `ml_protocol.md` |
| **Where** do the data, tools and ideas come from? | `SOURCES.md` |
| **What** came out? | `results.md` |
