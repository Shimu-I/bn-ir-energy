# Review log

An honest review of each step. Done steps are reviewed on the real output. Later steps
list what will be checked when you send the results. Newest review at the bottom of its step.

## Compliance review against the submitted proposal (21 Dec)
The submitted proposal (`paper/proposal_submitted.pdf`) is the specification. Checked against
the plan and the work so far:

**Fine:** dataset counts, the three pipelines, RRF k = 60, 1,000 passages, `perf` package
energy, 10 repetitions (at least 5), pilot first, preliminary 47.35 J idle and 210.22 J load.

**Gaps found and fixed in the plan:**
1. **MRR@10 and latency** are promised in the proposal. The plan had MRR@10 as a cut and no latency. Both are now required (Steps 4, 5, 7).
2. **Pilot data:** the proposal says training queries serve only for script and timing tests. The pilot (Step 6) now uses the 1,631 training queries, not the dev queries.
3. **Indexing energy:** Step 1 used a ready-made BM25 index. Step 8 builds our own with the Bengali analyzer, as the proposal says.

**Wording to fix in the final paper (Step 10):**
- "BM25 and mDPR are first checked against the published Bengali scores." The published mDPR number we cite (0.443) is for the zero-shot model. Ours is fine-tuned on Bengali, so only BM25 can be checked exactly. The paper should say this.
- The proposal says "network off" during measurement. Kaggle and downloads happen outside the measured runs.

## Scope change after faculty feedback (29 Dec)
The faculty asked for six improvements (`docs/faculty_suggestions/SUGGESTIONS.md`, F1 to F6). What changes against the submitted proposal:
- **A query router is added (F6, new Step 11).** The proposal says the study trains no new model and proposes no new retrieval algorithm. That is no longer true. The abstract, introduction, methodology and conclusion must say so. BM25, mDPR and hybrid stay unchanged.
- **Learned fusion is not used.** The hybrid stays plain RRF with k = 60.
- **More evaluation is added (F5).** nDCG@10 and Recall@100 stay the main metrics; the others are supplementary.
- **An implementation and performance evaluation section (F3) and a related-work table (F4) are added to the paper.**

**Risks:** 411 dev queries is a small set for training a router, so it may not beat always using mDPR. We report that if it happens. mDPR was fine-tuned on the training queries, so they are not used to train the router.

## Step 1: Setup and BM25 baseline
**Verdict: good.**
- BM25 matches the published Bengali numbers (0.5079 vs 0.508, 0.9088 vs 0.909). The pipeline and the evaluation are correct.
- 411 queries took 17.7 s. Fast, so many repetitions are cheap.
- **Gap:** we used Pyserini's ready-made index. The proposal says indexing energy is measured. A ready-made index has no indexing energy to measure, so Step 8 builds our own BM25 index. Check that its scores still match.
- Run files are about 20 MB and are kept out of GitHub on purpose.

## Step 2: Encoder check
**Verdict: good, but a small test.**
- `cls` with `pair` is the safest choice (MRR@10 0.975). `mean` pooling was not better on MRR.
- Only 20 queries and about 2,000 passages. The real test is Step 4. Far below 0.443 there means we re-check pooling.
- `cls` and `pair` equal `cls` and `text_only` exactly. That is possible with a small test, but it is a small reason to keep an eye on the title handling.
- My first script version had a bug (relevance labels were text). It is fixed.

## Step 3: Kaggle encoding and FAISS index
**Process note (22 Dec):** two commits were pushed with messages that mention an executed run and an encode log, before the Kaggle run happened. Nothing is wrong with the files, but the messages say more than was true. From now on, commit messages are written after the result exists.

**Review of the Kaggle run (run 1): good.**
- All checks passed on the first full run: 297,265 vectors, 297,265 unique passage ids, no bad values, 15 shards.
- The corpus download worked first time (one file, as expected) and the passage count matches MIRACL exactly.
- 816 s (13.6 min) on a Tesla T4, about 364 passages per second. Kaggle gave two T4s; the script used one.
- Zip size 0.85 GB. This is expected: 297,265 x 768 x 4 bytes is about 0.91 GB, and the zip is slightly smaller.
- The model downloaded twice in two file formats (`pytorch_model.bin` and `model.safetensors`). It is harmless. The Hugging Face warning about unauthenticated requests is also harmless.
- The Kaggle time is for time only. It is not energy and is never used as energy in the paper.
- **FAISS index built on the laptop (22 Dec):** `vectors: (297265, 768)`, index file 871 MB (297,265 x 768 x 4 bytes = 0.91 GB decimal), ids file 2.6 MB. Step 3 is done.
- **Still open:** whether `cls` pooling is right is only proven in Step 4, on all 411 dev queries.
- A mistake to avoid: the downloaded zip first landed in the repo folder. `*.zip` is now in `.gitignore`.

## Step 4: mDPR search
**Verdict: good. The pooling is right.**
- All 411 queries ran with 1,000 passages each.
- nDCG@10 0.6860, Recall@100 0.9477, MRR@10 0.7081. This is clearly above zero-shot mDPR (0.443) and above BM25 (0.5079), so `cls` pooling with the title-plus-text format works. No re-encoding is needed.
- Fine-tuning on Bengali matters a lot: +0.243 nDCG@10 over the zero-shot number in the proposal (a different model, so only a rough comparison), and +0.178 over BM25 on our own run. This fits Litschko et al. [6], who found that fine-tuning helps.
- Effect on the story: the proposal's graph shows zero-shot mDPR below BM25. Our tuned model is far above it. So RQ3 ("is the hybrid worth its extra energy") is now a real question, because the dense model alone is already strong.
- BM25 also got its MRR@10 here (0.5362).
- **Do not read the timings as results.** One uncontrolled pass: query encoding 9.9 s and search 0.9 s for 411 queries, against 17.7 s for BM25 in Step 1. They include warm-up, nothing was repeated and no energy was measured. They only show that the energy runs will be quick. The offline cost (encoding 297,265 passages, 13.6 min on a GPU) is the big cost for mDPR.
- One thing to keep in mind for Step 6: the first call of each method includes warm-up. The protocol must warm up before measuring.

## Step 5: Hybrid RRF
**To check:** k = 60, rank starts at 1, passages found by only one method still count, ties handled the same way each time.

## Step 6: Energy pilot
**To check:**
- Idle power measured on the same day and settings as the runs.
- Whether the on/off counter worked (the `--control` option has not been tested by me).
- Runs are at least 30 s, and the spread is small enough (the earlier test had 2.4% for load and 7.7% for idle).
- Known limit: package energy is not checked against a physical meter. It stays in the paper as a limit.

## Step 7: Full energy runs
**To check:** random order, cool-down between runs, no other program running, charger and power mode fixed, no run silently deleted, and Java start-up and model loading excluded from query energy.

**Review of the first full runs (29 Dec, 01:39 to 03:36). These numbers are replaced by the equal-thread runs below.**
- 40 of 40 runs finished in 118 minutes, in the fixed random order (seed 42), none failed.
- Mean net package energy per query: BM25 0.297 J, mDPR 2.150 J, hybrid 2.347 J. The spread (SD) is about 0.5% of the mean or less, with no clear drift over time.
- Conditions: browser and VS Code closed, sleep blocked with `systemd-inhibit`, laptop charging (battery log).
- **Change from the proposal: Wi-Fi was on, because the runs fail without it.** The proposal says "network off". Checked on 29 Dec in a sandbox with no network: Pyserini 2.5.0 downloads its list of ready-made indexes each time it is imported, so the script stops with a network error. The mDPR model loads fine offline (`HF_HUB_OFFLINE=1`). This download is in the loading stage, before the idle and measured windows, so it is not in the query energy. Wi-Fi was on for all methods, the order was random, and idle power was measured in every run and stayed steady (1.65 to 1.73 W). So the comparison is very unlikely to be affected and the runs are kept. The paper must say Wi-Fi was on.
- **The 10 router runs are not valid for the final comparison.** The live model was trained on the same 411 queries it was measured on, and its choices differ from the cross-validated ones for 37% of the queries. The files are kept. The runs are repeated in the faculty phase, with a model that never saw the query.

**Problem found on 29 Dec (evening): the thread count was not the same for every method.**
- FAISS (the vector search) used 12 threads in the mDPR runs but 6 in the hybrid and router runs. The cause is the order in which the libraries are loaded: the hybrid and the router load Lucene first. The encoder used 6 threads in all of them.
- It was found because the router seemed to save 18%, while its choices can only explain about 6%. The same 366 queries took 106.4 ms in the mDPR program and 89.7 ms in the router program.
- After setting 6 threads and the same loading order for all methods, the two programs differ by -0.5% to +1.8% (three short tests, 60 queries, laptop not quiet).
- **Effect:** the energy and latency of mDPR in Step 7 are probably too high, so its comparisons with BM25 and the hybrid can change. The quality scores do not change. BM25 does not use FAISS.
- **Fix:** all four methods are measured again in one session (`scripts/14_run.sh`). The old runs are kept and not mixed with the new ones.
- Rules fixed before the repeat: 10 usable runs per method; a run with idle power above 2.0 W is kept in the file but not used, and is repeated; the long part starts only if the mDPR and router programs differ by 5% or less on the same queries.

**Repeat done (29 Dec, 18:21 to 20:15): good.**
- 40 of 40 runs usable, none repeated. Idle power 1.53 to 1.61 W. Every row was recomputed from its raw `perf` files and matches.
- Fairness test before the runs: mDPR and router programs 3.6% apart on the same 366 queries (limit 5%).
- Net energy per query: BM25 0.291 J, mDPR 1.705 J, hybrid 2.286 J, router 1.716 J. mDPR is 21% lower than in the first runs, the hybrid 3% lower and BM25 2% lower.
- **Effect on the conclusions:** the hybrid uses 34% more energy than mDPR, not 9%. mDPR uses 5.9 times the energy of BM25, not 7.2 times.
- **The router saves no energy:** 1.716 J against 1.705 J (+0.6%, p = 0.43). By the rule fixed before the runs, it does not save energy.
- Why the estimate was wrong: from its choices alone the router should need 1.628 J (4.5% less than mDPR). In the router program each mDPR query took about 3 ms longer than in the mDPR program, and this uses up the gain. The cause of these 3 ms was not tested; predicting the method takes less than 1 ms.
- Step 9, the energy-delay product and the seven-model estimates were redone. Naive Bayes is still the chosen model (estimated saving 4.4%), and 99.7% of its choices are the same.

## Step 11: Query router (faculty phase, after Step 10)
**To check:** features use only the query and index statistics, no judgments and no search results; every dev query is routed by a model that did not see it; tuning happens inside the training folds; the router's own energy is counted; it is compared with always using one method.

## Step 8: Build-stage energy
**Verdict: good (29 Dec, 03:58 to 04:36).** 15 of 15 runs finished, none failed, every row matches its raw `perf` file.

| Stage | Net energy (mean of 5) | SD | Time | Size |
|---|---|---|---|---|
| BM25 index | 270.8 J | 0.9% | 23 s | 291 MB |
| mDPR encoding, all passages | **estimated** 567 kJ (0.158 kWh) | 1.1% | estimated 8.0 h | - |
| FAISS index | 10.6 J | 2.6% | 3.3 s | 916 MB with the id list |

- Encoding is almost the whole one-time cost of mDPR: about 2,100 times the BM25 index build. It equals the query energy of about 332,000 mDPR queries (with the equal-thread energy).
- The encoding number is the mean energy per passage of 5,000 random passages (5 x 1,000) times 297,265. It is for this laptop's processor and batch size 32. The Kaggle GPU run was not measured.
- Conditions: separate Ubuntu terminal, browser, VS Code and other apps closed, charger in, Wi-Fi on. Idle power 1.65 to 1.72 W.
- A first try was started with those programs open and stopped. It gave no row in `build_runs.csv`. Its raw files (`20261229_035353_build-faiss_3_*`) are kept but not used.
- The Step 1 gap is closed: our own BM25 index gives the same top 1,000 as the ready-made one for all 411 queries.

**To check:** the local sample is a real random sample, the scaling to 297,265 passages is shown, "estimated" is written wherever it applies, and Kaggle energy is never mixed with laptop energy.

## Step 9: Analysis
**Verdict: good (29 Dec).** Main table, tests and answers are in `results.md`.
- The mean energies, Eq. 3 for BM25 to mDPR and the mDPR-hybrid Wilcoxon test were recomputed separately and match.
- All tests named in the proposal are done: Mann-Whitney, paired Wilcoxon, Holm correction over the three pairs of each measure.
- The router runs are left out. The extra faculty measures (F5) are not done yet.
- Take care in the paper: the mDPR to hybrid cost by Eq. 3 (398 J per nDCG) divides by a gain of 0.0005 and is not a reliable number.

**To check:** every number comes from the raw files, the tests match the proposal (Mann-Whitney, paired Wilcoxon, Holm), and "dominated" is claimed only when the data show it.

## Step 10: Paper and repo
**To check:** each paper number traces to `results/`, abstract still 250-300 words, section page limits hold, and the paper claims nothing the data do not show. If the data differ from what the proposal expects, the paper says so.

## Whole-project risks (kept up to date)
1. **Faculty rule:** "improve an existing method". This is a comparison study. Confirm with your faculty that it is accepted.
2. **Counter control** (`perf --control`) is untested. Step 6 decides it.
3. **No physical power meter.** State this as a limit.
4. **Encoding energy** is estimated from a local sample, not measured on Kaggle.
5. **No references** yet for `perf`, BM25, RRF, Pyserini or FAISS in the paper. Send the BibTeX if you want them added.
