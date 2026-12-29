# File guide: what each step does and where its files are

This guide is updated every time a step or a file changes. Last update: 29 December 2026.
The reasons and "done when" rules are in `PLAN.md`; the results in plain words are in `results.md`.

**The script number is not always the step number**, because some steps were added later. Use this table to find the right file.

## 1. All steps at a glance

| Step | What it does | Program | Main output | Status |
|---|---|---|---|---|
| 1 | Setup and BM25 baseline | `scripts/00_check_model.py`, `scripts/01_bm25.py` | `results/run_bm25.txt` * | Done |
| 2 | Finds how mDPR should make vectors | `scripts/02_check_encoder.py` | Choice noted in `docs/PROGRESS.md` | Done |
| 3 | Turns 297,265 passages into vectors, builds the vector index | `notebooks/step3_kaggle_encode.ipynb`, `scripts/04_build_faiss.py` | `data/vectors/` *, `indexes/` * | Done |
| 4 | mDPR search and scores | `scripts/05_mdpr_search.py`, `scripts/evaluate.sh` | `results/run_mdpr.txt` *, `results/scores.csv` | Done |
| 5 | Hybrid search (RRF) and scores | `scripts/06_hybrid_rrf.py`, `scripts/evaluate.sh` | `results/run_hybrid.txt` *, `results/scores.csv` | Done |
| 6 | Energy check and pilot | `scripts/07_perf_check.sh`, `scripts/07_pilot.sh` | `results/perf/runs.csv` (tag `pilot`) | Done |
| 7 | Energy of BM25, mDPR and hybrid, 10 runs each | `scripts/07_run_all.py`; repeat: `scripts/14_run.sh` | `results/perf/equal_threads_runs.csv`; first runs, replaced: `results/perf/runs.csv` (tag `final`) | Done, repeated with equal threads |
| 8 | Energy of building the indexes | `scripts/08_run.sh` | `results/build_energy.csv` | Done |
| 9 | Statistics, tables and graph | `scripts/10_analyze.py` | `results/summary.csv`, `results/tests.csv`, `results/figures/` | Done, with the equal-thread runs |
| 10 | Paper draft and review | Written in an online document | `paper/related_work_table.tex` | In progress |
| 11 | Compares seven ML models as query routers | `scripts/11_ml_models.py` | `results/ml_equal_threads/`; before the energy correction: `results/ml/` | Done |
| 12 | Energy of the chosen router (naive Bayes) | `scripts/14_run.sh` (first try: `scripts/13_run.sh`) | `results/router_energy.csv` | Done: the router saves no energy |
| 13 | Extra evaluation measures | `scripts/12_extra_evaluation.py`; the timing part of `scripts/14_run.sh` | `results/extra/`; `results/latency_memory.csv` | Done |
| 14 | Adds the results of Steps 11 to 13 to the paper | Written in an online document | The faculty copy of the paper | Done, waiting for the author's check |
| 15 | Final wording of the paper | - | The paper | To do |
| 16 | Springer LaTeX version and final check | Written from the same text as `research_paper_v3.docx` | `latex-zip/research_paper_latex_v3.zip` | LaTeX done (16 pages), final check after Step 15 |

\* Big or easily remade files. They are only on the laptop, not on GitHub.

## 2. Folders

| Folder | What is inside | On GitHub? |
|---|---|---|
| `scripts/` | All the code | Yes |
| `notebooks/` | The Kaggle notebook of Step 3, clean and with its output | Yes |
| `docs/` | Plans, protocols, notes and results in words | Yes, except private notes |
| `results/` | Score, energy and test files | Yes, except the `run_*.txt` files |
| `results/perf/` | Energy readings; `raw/` holds the untouched `perf` files. Never delete them | Yes |
| `results/ml_equal_threads/` | Results of the seven ML models with the corrected energy. Use these | Yes |
| `results/ml/` | The same with the first energy runs, and the saved router models | Yes |
| `results/extra/` | Results of the extra evaluation. Also `ten_samples.json`: the 10-sample example (not a result), made by `scripts/19_ten_samples.py` | Yes |
| `results/figures/` | The quality and energy graph (PNG and PDF) | Yes |
| `paper/` | The submitted proposal (public copy without contact details; the original is on the laptop), the LaTeX table, and the full paper. Newest: `research_paper_v3.docx` (edit this one) and `research_paper_v3.pdf`, told as a story in simple words, with the same results as v2. Older versions, kept: `research_paper_v2`, `research_paper.docx` and `.pdf` | Proposal, table and diagrams: yes. The full paper: only on the laptop for now |
| `latex-zip/` | The Springer LaTeX files. Newest: `research_paper_latex_v3.zip`, the full paper with the story text, ready for Overleaf; `research_paper_latex_v3/`, the same files unpacked; `research_paper_latex_v3.pdf`, the finished 16 pages. The same names without `_v3` are the older text. The long-named zip is the old proposal, kept unchanged | No, only on the laptop |
| `paper/figures/` | Three methodology diagrams as PDF, PNG and SVG. `methodology_pipeline`: all steps with icons, Fig. 1 of the paper, made by `scripts/17_method_diagram_pipeline.py`. `methodology_simple`: visual, little text, made by `scripts/16_method_diagram_simple.py`. `methodology_architecture`: detailed, one A4 page, made by `scripts/15_method_diagram.py` | Yes |
| `videos/` | Four narrated videos with subtitles (`.srt`). `research_presentation.mp4`: the whole research, from the problem to future work. `methodology_ten_samples.mp4`: the whole method with 10 questions. `methodology_architecture.mp4`: the first, detailed diagram. `methodology_pipeline.mp4`: the last diagram, Fig. 1 of the paper. Made by `scripts/18_method_videos.py` | No |
| `data/` | Passage vectors from Kaggle and the passage text | No, too big |
| `indexes/` | The mDPR vector index and its passage ids | No, too big |
| `.venv/` | Installed Python packages | No |

## 3. Each step in detail

### Step 1: setup and BM25
- `scripts/00_check_model.py`: checks that the mDPR model exists on Hugging Face.
- `scripts/01_bm25.py`: runs BM25 on the 411 development queries. Makes `results/run_bm25.txt`.
- `requirements.txt`: the Python packages to install.

### Step 2: encoder check
- `scripts/02_check_encoder.py`: tests four ways of making vectors on a small sample.

### Step 3: vectors and vector index
- `notebooks/step3_kaggle_encode.ipynb`: the notebook to run on Kaggle. `step3_kaggle_encode_run1.ipynb` is the finished run.
- `scripts/03_encode_kaggle.py`: the encoding code as a script.
- `scripts/step3_local.sh`: unzips the Kaggle vectors on the laptop and calls the next script.
- `scripts/04_build_faiss.py`: builds `indexes/mdpr_flat.faiss` and `indexes/mdpr_docids.txt`.
- `results/step3_encode_log.json`: time and counts of the Kaggle run.

### Steps 4 and 5: mDPR and hybrid
- `scripts/05_mdpr_search.py`: searches the vector index. Makes `results/run_mdpr.txt`.
- `scripts/06_hybrid_rrf.py`: merges the BM25 and mDPR lists with RRF (k = 60). Makes `results/run_hybrid.txt`.
- `scripts/evaluate.sh`: prints nDCG@10, Recall@100 and MRR@10 of a run file.
- `results/scores.csv`: the scores of the three methods.

### Steps 6 and 7: energy of the queries
- `scripts/perf_tools.py`: switches the `perf` energy counter on and off.
- `scripts/07_measure.py`: one energy run of one method. Every query energy number comes from this script.
- `scripts/07_perf_check.sh`: checks that the laptop can count energy.
- `scripts/07_pilot.sh`: the pilot, one run per method on training queries.
- `scripts/07_run_all.py`: the full experiment in random order.
- `results/perf/runs.csv`: one line per run. Its 10 `router` runs are **not valid** and not used (reason in `docs/REVIEW.md`).
- `docs/measurement_protocol.md`: the exact measuring steps and laptop settings.

### Step 8: energy of building the indexes
- `scripts/08_run.sh`: start this one. It checks the charger and Wi-Fi, then calls `scripts/08_run_all.py`.
- `scripts/08_prepare_corpus.py`: writes the passages to `data/corpus_bn/`.
- `scripts/08_build_measure.py`: one energy run of one build stage. Fills `results/perf/build_runs.csv`.
- `scripts/08_build_summary.py`: makes `results/build_energy.csv`. The encoding energy in it is an estimate.

### Step 9: analysis
- `scripts/10_analyze.py`: all statistics of the proposal. It makes:
  - `results/per_query.csv`: scores of every query.
  - `results/summary.csv`: means, spread and confidence intervals.
  - `results/tests.csv`: Wilcoxon and Mann-Whitney tests.
  - `results/tradeoff.csv`: extra energy per quality gain.
  - `results/figures/quality_energy.png` and `.pdf`: the graph.
- `docs/results.md`: the results in plain words.

### Step 11: seven ML models
- `docs/ml_protocol.md`: why these models, how they are tested and the rule for choosing one.
- `scripts/router_features.py`: turns a query into numbers, such as its length and word rarity.
- `scripts/11_ml_models.py`: trains and compares the seven models. It makes:
  - `results/ml/features.csv`: the 12 features of every query.
  - `results/ml/summary.csv`: the main result, one line per model.
  - `results/ml/choices.csv`: the choice of every model for every query.
  - `results/ml/checks.csv`: the tests with text features only and with shuffled labels.
- `results/ml_equal_threads/`: the same files, made with `--out results/ml_equal_threads` after the energy was corrected.
- `scripts/09_router.py`: the first, smaller test with three models. Kept as history, with `results/router_summary.csv`, `results/router_cv.csv` and `results/router_model.joblib`.

### Step 12: energy of the router
- `scripts/13_router_models.py`: saves the naive Bayes models as `results/ml/router_nb_models.joblib`, so that each query is routed by a model that never saw it. Already run.
- `scripts/13_run.sh`: the first try, kept as history. Do not run it again. It checks the charger and Wi-Fi, then calls `scripts/13_run_all.py`: 10 router runs and 10 mDPR runs in random order, then the timing runs of Step 13.
- `scripts/13_router_summary.py`: run it after the repeat (below). Makes `results/router_energy.csv` and `results/latency_memory.csv`.
- Readings of the first try: `results/perf/router_runs.csv` and `results/perf/timing/`. They are kept but **not used**.
- Run on 29 Dec 2026: all 24 runs finished. The saving of about 18% is **not valid**: the vector search used 12 threads in the mDPR runs but 6 in the router runs. Router rep 1 also had a too high idle power (6.67 W, against about 1.7 W in the others). Details in `docs/REVIEW.md`.

### Repeat of the energy runs with equal threads (Steps 7 and 12)
- `scripts/07_measure.py` now sets 6 threads for every method.
- `scripts/14_run.sh`: start this one. It checks the charger, Wi-Fi and power mode, then calls `scripts/14_run_all.py`: 4 timing runs, a fairness test, then 40 energy runs (BM25, mDPR, hybrid and router, 10 each) in random order. A run with idle power above 2.0 W is repeated.
- New readings go to `results/perf/equal_threads_runs.csv` and `results/perf/timing_equal_threads/`. The old files do not change.
- Run on 29 Dec 2026, 18:21 to 20:15: 40 of 40 runs usable. `10_analyze.py`, `12_extra_evaluation.py` and `13_router_summary.py` now read these runs.

### Step 13: extra evaluation
- `scripts/12_extra_evaluation.py`: needs no new runs. It makes:
  - `results/extra/quality.csv` and `results/extra/tests.csv`: MAP, Precision@10, Recall@10, Recall@1000 and nDCG@100.
  - `results/extra/rrf_k.csv`: the hybrid with other RRF settings.
  - `results/extra/energy_delay.csv`: energy multiplied by time.
- `results/latency_memory.csv`: slow-query latency and peak memory, from the timing runs in `results/perf/timing_equal_threads/`.

## 4. Who can run what

| Kind of program | Close other apps? | Password? |
|---|---|---|
| Scores, statistics and ML models (`01`, `05`, `06`, `09` to `12`, `13_router_models.py`, `13_router_summary.py`) | No | No |
| Energy runs (`14_run.sh`; before it `07_run_all.py`, `08_run.sh`, `13_run.sh`) | Yes: only the Ubuntu terminal open, charger in, Wi-Fi on, Balanced power mode | Yes |

## 5. Other documents in `docs/`

| File | What it is for |
|---|---|
| `README.md` | **Start here**: what each document is for |
| `DECISIONS.md` | Every engineering decision: what, why, how and where |
| `TERMS.md` | The hard words of the paper in simple English |
| `TEN_SAMPLES.md` | The whole method calculated with 10 real questions, for understanding only |
| `SCRIPTS.md` | Every script: its step, what it does, how long it takes and its date |
| `PLAN.md` | The steps and when each is done |
| `PROGRESS.md` | Progress and push log |
| `REVIEW.md` | Checks and problems found in each step |
| `SOURCES.md` | Where each data set, tool and idea comes from |
| `tools.md` | Installed tools and versions |
| `NOTEBOOKS.md` | Log of the Kaggle notebooks |
| `LITERATURE.md`, `LITERATURE_GAPS.md`, `LITERATURE_FLOWS.md`, `references.bib` | The 12 papers: notes, gaps, flowcharts and references |
| `PATCHES.md`, `HOME_RUNBOOK.md` | Old notes from when code arrived as patch files. Not needed now |

`scripts/progress.sh` shows how many commits are on GitHub.
