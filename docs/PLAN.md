# Plan: step by step

**Source of truth:** the submitted proposal, saved as `paper/proposal_submitted.pdf` (8 pages).
We do what it says. If practice forces a change, we write the change in `docs/REVIEW.md` first
and say so in the final paper. The checklist at the end of this file maps every promise in the
proposal to a step.

**Faculty changes (29 December 2026):** the suggestions that change the study or the
structure of the paper (F3 to F6) are mapped to steps at the end of this file. The main change is a
new Step 11, a query router. The reasons and risks are in `docs/REVIEW.md`.

Project: Energy-effectiveness trade-offs in Bengali retrieval (BM25, mDPR, Hybrid-RRF on
Bengali MIRACL, energy with `perf`). This plan follows the 7 blocks of the proposal's
methodology diagram. We do **one step at a time**. A step is finished only when its
**deliverable** exists and its **done when** line is true. Each finished step is one push.

Deadline: the first one, Monday 28 December 2026, has passed. **New deadline: to confirm with the
faculty.** The target days of the open steps are set after that.

**Work order:** first the original plan from the proposal (Steps 8, 9, 10 are left), then the faculty
suggestions, including Step 11. Parts marked F3 to F6 inside Steps 7, 9 and 10 belong to the
faculty phase and do not hold up the original plan. Steps keep their old numbers.

| Step | What | Proposal block | Target day | Push |
|---|---|---|---|---|
| 1 | Setup and BM25 baseline | 1, 2 | Mon 21 Dec | done |
| 2 | Check how to turn mDPR output into vectors | 2 | Mon 21 Dec | done |
| 3 | Encode passages on Kaggle, build FAISS index | 2 | Tue 22 Dec | done |
| 4 | mDPR search and quality score | 2, 5 | Wed 23 Dec | done |
| 5 | Hybrid (RRF) search and quality score | 2, 5 | Tue 29 Dec | done |
| 6 | Energy pilot with `perf` | 3, 4 | Tue 29 Dec | done |
| 7 | Full energy runs | 3, 4 | Tue 29 Dec | done for BM25, mDPR, hybrid; results to push |
| 8 | Build-stage energy (index, encoding sample, FAISS) | 3, 4 | To set | 1 or more |
| 9 | Analysis, tables, graphs | 6, 7 | To set | 1 or more |
| 10 | Update the paper and finish the repo | all | To set | 1 or more |
| 11 | Query router (ML models), faculty phase | new, F6 | After Step 10 | quality part done; energy runs to repeat |

Updates pushed are counted as commits on GitHub (see `PROGRESS.md`). Each of Steps 3 to 11 adds at least one push when it is finished. Extra pushes for docs and scripts are fine.

If time runs short, cut in this order: (1) repetitions from 10 to 5 (the proposal says at least five), (2) Step 8 encoding
sample from 5,000 to 2,000 passages. Every metric and test named in the proposal stays. Never cut the raw `perf` files.

---

## Step 1: Setup and BM25 baseline (done)
- **Deliverable:** repo with README, scripts `00` and `01`, `docs/tools.md`; BM25 run file (local only).
- **Done when:** BM25 gives nDCG@10 about 0.508 and Recall@100 about 0.909 on the 411 dev queries.
- **Result:** nDCG@10 0.5079, Recall@100 0.9088.

## Step 2: Encoder check (done)
- **Deliverable:** `scripts/02_check_encoder.py` and the score table.
- **Done when:** we know the pooling and the passage format to use for all vectors.
- **Result:** `cls` pooling, `pair` format (title and text together). MRR@10 0.975 on a 20-query sample.

## Step 3: Encode on Kaggle and build the FAISS index
- **Deliverable:** `notebooks/step3_kaggle_encode.ipynb` (the full Kaggle notebook) and, after the run, the executed copy `notebooks/step3_kaggle_encode_run1.ipynb`; `results/step3_encode_log.json`; a row in `docs/NOTEBOOKS.md`; `data/vectors/` (297,265 vectors in shards) and `indexes/mdpr_flat.faiss` (about 0.91 GB), both on your laptop only. A short note in `docs/PROGRESS.md` with encoding time and file size.
- **Done when:** the notebook prints `ALL CHECKS PASSED` and `04_build_faiss.py` prints `vectors: (297265, 768)`.
- **How:** run the notebook on Kaggle (test run, full run, checks, zip), download, build the index.

## Step 4: mDPR search and quality score
- **Scripts:** `scripts/05_mdpr_search.py` (search) and `scripts/evaluate.sh` (nDCG@10, Recall@100, MRR@10 for any run file).
- **Result:** nDCG@10 0.6860, Recall@100 0.9477, MRR@10 0.7081 (see `results/scores.csv`).
- **Deliverable:** `scripts/05_mdpr_search.py`, `results/run_mdpr.txt` (local), nDCG@10, Recall@100 and MRR@10 written in `docs/PROGRESS.md` (BM25 gets its MRR@10 here too: `trec_eval -M 10 -m recip_rank`).
- **Done when:** the run covers all 411 queries with 1,000 passages each, and the scores are sensible. The proposal quotes 0.443 for zero-shot mDPR. Ours is fine-tuned on Bengali, so it should be near that or higher. If it is far below, we check the pooling before going on.

## Step 5: Hybrid (RRF) search and quality score
- **Script:** `scripts/06_hybrid_rrf.py` merges the two run files for the quality scores only. The energy-measured hybrid (Step 7) runs both searches live and merges them the same way.
- **Deliverable:** `scripts/06_hybrid_rrf.py`, `results/run_hybrid.txt` (local), nDCG@10, Recall@100 and MRR@10 in `docs/PROGRESS.md`.
- **Done when:** hybrid uses RRF with k = 60 over the two 1,000-passage lists, and its scores are written next to BM25 and mDPR. MIRACL's own hybrid is 0.654, but it merges scores differently, so ours may differ. We report ours as it is.

## Step 6: Energy pilot with `perf`
- **Deliverable:** `scripts/07_measure.sh` (or `.py`), `docs/measurement_protocol.md` (the exact steps and settings), raw outputs in `results/pilot/`.
- **Use the 1,631 training queries for the pilot, not the 411 dev queries.** The proposal says training queries serve only for script and timing tests.
- **Done when:** we know (a) whether the counter can be switched on only around the query stage, (b) how many passes of 411 queries make a run last at least 30 seconds, (c) the idle power and its spread on that day. If the on/off control fails, the fallback is to measure a run with zero queries and subtract it. The decision is written in the protocol.

## Step 11: Query router (F6; faculty phase, after Step 10)
- **Idea:** a small ML model looks at the query and picks BM25, mDPR or hybrid for it. The question: can routing save energy compared with always using the best single method, without losing quality?
- **Models:** logistic regression, random forest and gradient boosting (scikit-learn). Learned fusion is not used.
- **Features:** only what is known before searching, such as query length, how rare the words are in the index, and whether there are digits or Latin letters. If a feature needs the mDPR encoder, its energy counts too.
- **Label:** the method with the best nDCG@10 for that query. When methods tie, the one that used less energy in the pilot.
- **Data:** the 411 dev queries with 5-fold cross-validation, tuning inside the training folds only. The training queries are not used, because mDPR has learned from them.
- **Compare with:** always BM25, always mDPR, always hybrid, a random choice, and the perfect choice (upper limit).
- **Deliverable:** `scripts/09_router.py`, `results/router_cv.csv` (one line per query: fold, model, chosen method), router scores in `results/scores.csv`.
- **Done when:** every dev query has a choice from a model that did not see it, the three ML models are compared, and one is chosen for Step 7 by a rule written down before looking at the results. If the router does not help, we report that.

## Step 7: Full energy runs
- **Deliverable:** raw `perf` files in `results/perf/` (never deleted) and `results/run_log.csv` (one line per run: method, repetition, start time, passes, seconds, joules, idle reading, latency per query = seconds / (passes x 411)).
- **Done when:** each of the 3 methods (BM25, mDPR, hybrid) has 10 valid repetitions (at least 5), in random order, with cool-downs. Bad runs are marked, not deleted. In the faculty phase the router gets 10 valid runs too, including the energy of its features and its prediction, with some runs of the other methods mixed in to check that conditions match.
- **Also recorded (F5):** latency of each query in a separate timing run (for the median and 95th percentile), and peak memory.

## Step 8: Build-stage energy
- **Deliverable:** `results/build_energy.csv`: (a) BM25 index built locally with `perf` and Pyserini's Bengali analyzer (`bn`), as the proposal says, (b) a local sample of passages encoded with `perf`, scaled to the full corpus, (c) FAISS build energy, (d) all index sizes from `du`.
- **Done when:** every build number has a repetition count and a note on how it was measured. Kaggle energy is never mixed in. The scaled encoding energy is labelled "estimated".

## Step 9: Analysis
- **Deliverable:** `scripts/08_analyze.py`, `results/summary.csv`, graphs in `results/figures/`, and `docs/results.md` (one table and one quality-versus-energy graph, in plain words).
- **Done when:** median, mean, SD and 95% CI per method; Mann-Whitney on energy; paired Wilcoxon on per-query quality; Holm correction; incremental cost; dominated methods named.
- **More evaluation (F5), supplementary:**
  - Quality: MAP, Precision@10, Recall@10, Recall@1000, nDCG@100.
  - Efficiency: median and 95th percentile latency, queries per second, peak memory, energy-delay product.
  - Protocols: per-query wins, ties and losses against BM25; bootstrap confidence intervals for quality; RRF with other k values as a sensitivity check (k = 60 stays the main result); incremental cost per Recall@100 gain, because hybrid and mDPR are almost equal in nDCG@10.

## Step 10: Paper and repo
- **F3:** a new section, "Implementation and Performance Evaluation", just before the Conclusion: setup, how each pipeline and the router were built, then quality, energy, latency, memory and index size.
- **F4:** a related work and gap table in Section 2, one row per paper: method, data and language, quality metrics, energy measured or not, gap. Checked against `docs/LITERATURE.md`.
- **F6:** abstract, introduction, methodology and conclusion no longer say that no new model is trained.
- **Deliverable:** the proposal in `paper/` updated with real numbers (or a results section added), README final, all docs read once from the top.
- **Done when:** every number in the paper can be found in `results/` or `docs/results.md`, and the paper limits (abstract 250-300 words, section page limits) still hold.

---
Each step uses the same routine: patch from Claude, apply, `rm *.patch`, run, send the output
to Claude for review, commit, push. Claude adds the review to `docs/REVIEW.md` and the push to
`docs/PROGRESS.md`.

---
## Checklist: what the submitted proposal promises

| Promise in the proposal | Where | Step |
|---|---|---|
| Bengali MIRACL: 297,265 passages, 411 dev queries, counts checked, original ids kept | Block 1 | 1, 3 |
| Training queries only for script and timing tests | Block 1 | 6 |
| BM25 built with Pyserini, Bengali analyzer | Block 2 | 1, 8 |
| mDPR `castorini/mdpr-tied-pft-msmarco-ft-miracl-bn`, 768-number vectors, exact FAISS index (about 0.91 GB) | Block 2 | 2, 3 |
| Kaggle GPU may make the vectors; local encoding energy estimated from samples | Block 2 | 3, 8 |
| Hybrid by RRF with k = 60, 1,000 passages per method | Block 2 | 5 |
| Energy with `perf`, whole processor package, in joules | Block 3 | 6, 7 |
| Indexing and query energy measured separately; loading excluded; idle subtracted (Eq. 2) | Block 3 | 6, 7, 8 |
| Same settings every session: charger, fixed power mode, apps closed, network off (changed: Wi-Fi on, Pyserini needs it to start; see `REVIEW.md`) | Block 4 | 6 |
| Settling period, idle reading, warm-up, at least 30 s per measurement | Block 4 | 6, 7 |
| 10 repetitions (at least 5), random order, cool-downs, all runs kept, small pilot first | Block 4 | 6, 7 |
| nDCG@10, Recall@100, MRR@10 (supplement) | Block 5 | 4, 5 |
| Indexing energy, query energy, energy per query, latency, index size | Block 5 | 7, 8 |
| BM25 and mDPR first checked against published Bengali scores | Block 5 | 1, 4 |
| Pairwise comparison, incremental cost (Eq. 3), dominated methods set aside | Block 6 | 9 |
| Median, mean, SD, 95% CI; Mann-Whitney; Wilcoxon; multiple-comparison correction | Block 7 | 9 |
| Table and quality-energy plot of the three methods | Block 7 | 9 |
| Limits stated: one laptop, no physical meter, no training energy | Block 7 | 10 |

## Checklist: faculty suggestions

| No. | Suggestion | Step |
|---|---|---|
| F3 | Implementation and performance evaluation before the Conclusion | 10, with results from 5 to 9 and 11 |
| F4 | Related work or gap analysis as a table | 10 |
| F5 | More evaluation protocols | 7, 9, 11 |
| F6 | ML models: query router | 11, measured in 7 |
