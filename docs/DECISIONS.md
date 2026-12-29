# Decisions: what, why, how and where

Last update: 29 December 2026. This file puts the engineering decisions of the study in one place.

- **What**: what was decided. **Why**: the reason. **How**: how it was done. **Where**: the script, result or note to check.
- The reasons come from the submitted proposal, the notes in `docs/` and the code. If a reason was never written down, this file says so.
- Paper numbers like [11] are explained in `SOURCES.md`.

| Part | Decisions |
|---|---|
| A. Study design | 1 to 3 |
| B. Search methods | 4 to 9 |
| C. Energy measurement | 10 to 17 |
| D. Index building | 18 to 20 |
| E. Evaluation | 21 to 24 |
| F. Query router | 25 to 30 |
| G. Paper | 31 to 32 |
| H. Options we did not use | List at the end |

## A. Study design

### 1. Compare three existing methods
- **What:** BM25, a Bengali fine-tuned mDPR, and a hybrid of the two.
- **Why:** they stand for the three main types: sparse, dense and hybrid. None of the reviewed studies measures both energy and quality for them in Bengali.
- **How:** same queries, passages, laptop and settings. Only the search method changes.
- **Where:** `paper/proposal_submitted.pdf`, `LITERATURE_GAPS.md`, `PLAN.md`.

### 2. Use the Bengali part of MIRACL
- **What:** 297,265 passages and 411 development queries with 4,206 judgments.
- **Why:** native speakers wrote the queries and judged the passages, and there are published Bengali scores to check BM25 against.
- **How:** the counts were checked and the original ids were kept.
- **Where:** `SOURCES.md` [12], `results/step3_encode_log.json`.

### 3. Keep the 1,631 training queries out of the results
- **What:** training queries are used only to test scripts and timing. Final results use the 411 development queries.
- **Why:** mDPR has already learned from the training queries, so its scores on them would be too good.
- **How:** the pilot used `--split train`, the final runs `--split dev`.
- **Where:** `scripts/07_measure.py`, `REVIEW.md` (compliance review).

## B. Search methods

### 4. BM25 with Pyserini and its Bengali analyzer
- **What:** BM25 on the ready-made Bengali MIRACL index of Pyserini.
- **Why:** BM25 is the standard keyword method, and this setup can be checked against the MIRACL paper.
- **How:** 1,000 passages per query. It gave nDCG@10 0.508, the same as the paper.
- **Where:** `scripts/01_bm25.py`, `REVIEW.md` Step 1.

### 5. A ready fine-tuned mDPR model
- **What:** `castorini/mdpr-tied-pft-msmarco-ft-miracl-bn`. We did not train it.
- **Why:** earlier work found that fine-tuning helps [6]. The published hybrid used mDPR without fine-tuning, so it was not known if a tuned model still needs BM25.
- **How:** downloaded from Hugging Face. It scored nDCG@10 0.686.
- **Where:** `scripts/00_check_model.py`, `scripts/05_mdpr_search.py`, `REVIEW.md` Step 4.

### 6. Vector from the first token, title and text together
- **What:** `cls` pooling with the `pair` format.
- **Why:** the model page does not explain how to make the vectors, so it had to be tested.
- **How:** four ways were tested on 20 queries. This one had the best MRR@10 (0.975), but `cls` with text only scored the same. The full test in Step 4 confirmed that it works.
- **Where:** `scripts/02_check_encoder.py`, `REVIEW.md` Steps 2 and 4.

### 7. Make the passage vectors on a Kaggle GPU
- **What:** all passages were turned into vectors once on a Tesla T4.
- **Why:** it took 13.6 minutes there. On the laptop it would take an estimated 8 hours.
- **How:** the vectors were downloaded and checked. Kaggle energy was never measured or used.
- **Where:** `notebooks/`, `NOTEBOOKS.md`.

### 8. Exact vector search
- **What:** a flat FAISS index that compares each query with every passage.
- **Why:** nothing is skipped, so the quality scores do not depend on a shortcut in the search.
- **How:** 768 numbers per passage, 916 MB on disk with the list of ids.
- **Where:** `scripts/04_build_faiss.py`.

### 9. Join the two lists with RRF, k = 60
- **What:** Reciprocal Rank Fusion of the BM25 and mDPR lists.
- **Why:** the scores of the two methods are on different scales, so positions are used instead. The reason for the value 60 was not written down; it was fixed in the proposal, before any result.
- **How:** other values (10, 30, 100, 200) were tested only as a check. After correction, none made the hybrid clearly different from mDPR on nDCG@10. We kept 60, because choosing k on the test queries would be unfair.
- **Where:** `scripts/06_hybrid_rrf.py`, `results/extra/rrf_k.csv`.

## C. Energy measurement

### 10. Linux `perf`, processor package energy
- **What:** `perf` reads the energy of the whole processor package in joules.
- **Why:** it reads the processor's own counters directly while any program runs. The proposal chose it over CodeCarbon.
- **How:** first tested with five 30-second runs: 47.35 J idle and 210.22 J under load. Limit: it was not checked with a power meter and does not include the screen or disk.
- **Where:** `scripts/perf_tools.py`, `measurement_protocol.md`.

### 11. Count energy only while queries run
- **What:** loading the model and the index is not counted.
- **Why:** loading happens once, but query energy is paid for every query.
- **How:** the counter starts switched off and is switched on only around the measured part.
- **Where:** `scripts/perf_tools.py`, `measurement_protocol.md`.

### 12. Subtract idle energy
- **What:** net energy = measured energy minus idle power times seconds, divided by the number of queries processed.
- **Why:** the laptop uses energy even when it does nothing. Idle power can also change between runs.
- **How:** idle power is read for 30 seconds inside every run.
- **Where:** `scripts/07_measure.py`, Eq. 2 in the paper.

### 13. Warm-up, cool-down and at least 30 seconds
- **What:** one warm-up pass, 60 seconds of cool-down, 30 seconds of idle reading, then at least 30 seconds of queries.
- **Why:** earlier studies use warm-up, cool-down and repeated runs to get steady readings [1], [4]. The first pass also includes start-up work.
- **How:** only whole passes of the 411 queries are run, so the number of queries is exact. BM25 is fast and needs 3 passes.
- **Where:** `scripts/07_measure.py`, `measurement_protocol.md`.

### 14. Ten runs per method in random order
- **What:** 10 runs each, in a random order that is saved. No run is deleted.
- **Why:** energy software can be wrong and must be repeated under the same conditions [1]. Random order stops slow changes, such as heat, from helping one method (a standard reason, not written in the notes).
- **How:** the order comes from a fixed seed (43 in the final runs).
- **Where:** `scripts/14_run_all.py`, `results/perf/equal_threads_runs.csv`.

### 15. One query at a time
- **What:** queries are not grouped.
- **Why:** this gives the cost of an online query, as in a real search system.
- **How:** batch size 1 for every method.
- **Where:** `scripts/07_measure.py`.

### 16. Keep Wi-Fi on
- **What:** a change from the proposal, which said network off.
- **Why:** Pyserini downloads its list of indexes when it starts, and the run fails without a network.
- **How:** Wi-Fi was on for every method. The download happens before the measured part. The charger was in, the power mode was Balanced, and the browser and VS Code were closed.
- **Where:** `REVIEW.md` Step 7, `measurement_protocol.md`.

### 17. Repeat all energy runs with six threads
- **What:** the first energy results were replaced.
- **Why:** the vector search used 12 threads for mDPR but 6 for the hybrid and the router, so the comparison was not fair. It was noticed because the router seemed to save 18%, but its choices could explain only about 6%.
- **How:** 6 threads for every method, one per processor core. A test before the runs showed the mDPR and router programs were 3.6% apart (limit 5%). A run with idle power above 2.0 W would be repeated; none was.
- **Result:** mDPR changed from 2.150 to 1.705 J per query, and the hybrid from 2.347 to 2.286 J.
- **Where:** `REVIEW.md` Step 7, `scripts/14_run_all.py`. The old runs are kept in `results/perf/runs.csv`.

## D. Index building

### 18. Measure building separately from queries
- **What:** building the BM25 index, encoding the passages and building the vector index each have their own energy number.
- **Why:** building is paid once, queries are paid every time [11].
- **How:** 5 runs per stage in random order.
- **Where:** `scripts/08_run_all.py`, `results/build_energy.csv`.

### 19. Build our own BM25 index
- **What:** a second BM25 index, built on the laptop.
- **Why:** a ready-made index has no building energy to measure.
- **How:** same options as the ready-made one. Both give the same top 1,000 passages for all 411 queries.
- **Where:** `scripts/08_build_measure.py`, `REVIEW.md` Step 8.

### 20. Estimate the encoding energy from a sample
- **What:** 567 kJ is an estimate, not a full measurement.
- **Why:** encoding everything on the laptop would take about 8 hours for one run.
- **How:** 5,000 random passages were measured (5 times 1,000) and scaled to 297,265. It is always called "estimated".
- **Where:** `scripts/08_build_summary.py`, `measurement_protocol.md`.

## E. Evaluation

### 21. Main quality measures: nDCG@10 and Recall@100
- **What:** nDCG@10 for the top of the list, Recall@100 for finding most relevant passages.
- **Why:** MIRACL uses both, so our BM25 can be checked. They also answer two different needs (this second reason was not written down at the time).
- **How:** MRR@10, MAP, Precision@10, Recall@10, Recall@1000 and nDCG@100 support them. The extra measures were fixed before their results were seen.
- **Where:** `scripts/10_analyze.py`, `scripts/12_extra_evaluation.py`.

### 22. Statistical tests
- **What:** Wilcoxon for quality, Mann-Whitney for energy and latency, Holm correction.
- **Why:** all methods answer the same queries, so quality is compared in pairs. Energy runs are separate runs, so they are not paired. Neither test needs a normal distribution. Holm corrects for testing several pairs. The proposal names the tests but does not explain them; these are the standard reasons.
- **How:** corrected over the three pairs of methods for each measure.
- **Where:** `scripts/10_analyze.py`, `results/tests.csv`.

### 23. Extra energy for each quality gain
- **What:** extra energy divided by extra nDCG@10. A method that uses more energy without better quality is called dominated.
- **Why:** it shows what each gain costs, not only which method is best.
- **How:** if the quality gain is not significant, the number is not treated as reliable. This is the case for mDPR against the hybrid.
- **Where:** `results/tradeoff.csv`, `results.md`, Eq. 3 in the paper.

### 24. Report energy, not only time
- **What:** energy, latency, power, memory and index size are all reported.
- **Why:** an earlier study found that latency is not a reliable replacement for energy [4]. We saw the same: mDPR took 3.0 times as long as BM25 but used 5.9 times the energy.
- **How:** slow-query latency and memory come from separate timing runs.
- **Where:** `results/latency_memory.csv`, `results/summary.csv`.

## F. Query router

### 25. Add a query router
- **What:** a small model picks BM25, mDPR or the hybrid for each query. This was not in the proposal.
- **Why:** the faculty asked for machine learning models. A router asks directly if energy can be saved without losing quality. Learned fusion was left out, so the hybrid stays plain RRF.
- **How:** the best method for a query is its label. Ties go to the method that uses less energy.
- **Where:** `REVIEW.md` (scope change), `ml_protocol.md`.

### 26. Seven models from seven families
- **What:** logistic regression, naive Bayes, k-nearest neighbours, SVM, random forest, gradient boosting and a small neural network.
- **Why:** the best family for this small data set was not known. All of them can learn from few examples and decide much faster than one search. Large neural models were left out, because they would use much of the energy we want to save.
- **How:** the same data, features and folds for all.
- **Where:** `ml_protocol.md`, `scripts/11_ml_models.py`.

### 27. Only features known before the search
- **What:** 12 features: 7 from the query text and 5 about word rarity.
- **Why:** the router must decide before any search starts. mDPR vectors are not used, because making them costs energy.
- **How:** the energy of the features and of the choice is part of the measured router energy.
- **Where:** `scripts/router_features.py`, `scripts/07_measure.py`.

### 28. Nested cross-validation
- **What:** 5 folds, repeated 5 times.
- **Why:** there are only 411 queries. Every query must be routed by a model that never saw it.
- **How:** tuning happens only inside the training part. A test with shuffled labels looked for leakage and found no sign of it.
- **Where:** `scripts/11_ml_models.py`, `results/ml_equal_threads/checks.csv`.

### 29. A choosing rule written before the seven models were run
- **What:** the lower end of the 95% interval must stay above -0.02 nDCG@10 compared with mDPR, and the router must beat a random mix. The lowest estimated energy wins.
- **Why:** a rule fixed first stops us from picking the result we like.
- **How:** naive Bayes was chosen, with an estimated saving of 4.4%. Limit: an earlier small test on the same queries had already been seen, so this part is exploratory.
- **Where:** `ml_protocol.md`, `results/ml_equal_threads/summary.csv`.

### 30. Measure the router, do not trust the estimate
- **What:** the chosen router got its own 10 energy runs.
- **Why:** the estimate does not include the cost of the router itself.
- **How:** it was measured in the same session as the other methods.
- **Result:** no saving: 1.716 J against 1.705 J for mDPR (p = 0.43). Each mDPR query took about 3 ms longer in the router program. The cause was not tested.
- **Where:** `results/router_energy.csv`, `REVIEW.md` Step 7.

## G. Paper

### 31. Keep only facts and real results
- **What:** the paper follows what was really done, even where the proposal said something else.
- **Why:** this was the author's decision. A finished paper must match its results.
- **How:** the changes from the proposal are Wi-Fi on, the added router and the added measures. The two old graphs with results of other papers were removed.
- **Where:** `paper/research_paper_v2.docx`, `REVIEW.md`.

### 32. At most 16 pages, all evaluation in one place
- **What:** the paper is in the Springer format and has 16 pages with references.
- **Why:** 16 pages is the limit set by the author. One evaluation section is easier to follow than a separate part for added measures.
- **How:** the Word and LaTeX versions have the same text, and all their table values were compared.
- **Where:** `latex-zip/` (only on the laptop), Section 3.9 of the paper.

## H. Options we did not use

| Option | Used instead | Why not |
|---|---|---|
| CodeCarbon for energy | Linux `perf` | `perf` reads the processor counters directly |
| Averaging all tokens (`mean` pooling) | First token (`cls`) | It was not better in the 20-query test. Only the best score of that test was saved, not all four |
| Passage text without the title | Title and text together | It scored the same in the small test. Title and text was kept |
| Encoding all passages on the laptop | Kaggle GPU | It would take about 8 hours |
| Other k values in RRF (10, 30, 100, 200) | k = 60 | Choosing k on the test queries would be unfair |
| Learned fusion, where a model joins the scores | Plain RRF | The author chose the router as the machine learning part |
| Network off during the runs | Wi-Fi on | Pyserini cannot start without a network |
| The first energy runs | The repeat with six threads | The threads were not equal |
| Training queries for the router | Cross-validation on the 411 development queries | mDPR has already learned from the training queries |
| A single decision tree | Random forest | The forest covers it |
| Large neural models, or mDPR vectors as router features | Small models with 12 simple features | They would use much of the energy we want to save |
| The first router test with three models | Seven models with repeated folds | It was small, and its live runs used a model that had already seen the queries |
