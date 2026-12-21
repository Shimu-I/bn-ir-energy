# Plan: step by step

Project: Energy-effectiveness trade-offs in Bengali retrieval (BM25, mDPR, Hybrid-RRF on
Bengali MIRACL, energy with `perf`). This plan follows the 7 blocks of the proposal's
methodology diagram. We do **one step at a time**. A step is finished only when its
**deliverable** exists and its **done when** line is true. Each finished step is one push.

Deadline: Monday 28 December 2026 (one week from the start on 21 December).

| Step | What | Proposal block | Target day | Push |
|---|---|---|---|---|
| 1 | Setup and BM25 baseline | 1, 2 | Mon 21 Dec | P1 |
| 2 | Check how to turn mDPR output into vectors | 2 | Mon 21 Dec | P2 |
| 3 | Encode passages on Kaggle, build FAISS index | 2 | Tue 22 Dec | P4 |
| 4 | mDPR search and quality score | 2, 5 | Wed 23 Dec | P5 |
| 5 | Hybrid (RRF) search and quality score | 2, 5 | Wed 23 Dec | P6 |
| 6 | Energy pilot with `perf` | 3, 4 | Thu 24 Dec | P7 |
| 7 | Full energy runs | 3, 4 | Fri 25 - Sat 26 Dec | P8 |
| 8 | Build-stage energy (index, encoding sample, FAISS) | 3, 4 | Sat 26 Dec | P9 |
| 9 | Analysis, tables, graphs | 6, 7 | Sun 27 Dec | P10 |
| 10 | Update the paper and finish the repo | all | Mon 28 Dec | P11 |

P3 is the push that adds these three plan documents. Total planned pushes: **11**.

If time runs short, cut in this order: (1) repetitions from 10 to 5, (2) Step 8 encoding
sample from 5,000 to 2,000 passages, (3) the MRR@10 extra metric. Never cut the raw `perf` files.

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
- **Deliverable:** `data/vectors/` (297,265 vectors in shards), `indexes/mdpr_flat.faiss` (about 0.91 GB). Both stay on your laptop, not on GitHub. A short note in `docs/PROGRESS.md` with encoding time and the file size.
- **Done when:** `04_build_faiss.py` prints `vectors: (297265, 768)`.
- **How:** Kaggle test with `--limit 2000`, then the full run, download, build the index.

## Step 4: mDPR search and quality score
- **Deliverable:** `scripts/05_mdpr_search.py`, `results/run_mdpr.txt` (local), nDCG@10 and Recall@100 written in `docs/PROGRESS.md`.
- **Done when:** the run covers all 411 queries with 1,000 passages each, and the scores are sensible. The proposal quotes 0.443 for zero-shot mDPR. Ours is fine-tuned on Bengali, so it should be near that or higher. If it is far below, we check the pooling before going on.

## Step 5: Hybrid (RRF) search and quality score
- **Deliverable:** `scripts/06_hybrid_rrf.py`, `results/run_hybrid.txt` (local), scores in `docs/PROGRESS.md`.
- **Done when:** hybrid uses RRF with k = 60 over the two 1,000-passage lists, and its scores are written next to BM25 and mDPR. MIRACL's own hybrid is 0.654, but it merges scores differently, so ours may differ. We report ours as it is.

## Step 6: Energy pilot with `perf`
- **Deliverable:** `scripts/07_measure.sh` (or `.py`), `docs/measurement_protocol.md` (the exact steps and settings), raw outputs in `results/pilot/`.
- **Done when:** we know (a) whether the counter can be switched on only around the query stage, (b) how many passes of 411 queries make a run last at least 30 seconds, (c) the idle power and its spread on that day. If the on/off control fails, the fallback is to measure a run with zero queries and subtract it. The decision is written in the protocol.

## Step 7: Full energy runs
- **Deliverable:** raw `perf` files in `results/perf/` (never deleted) and `results/run_log.csv` (one line per run: method, repetition, start time, passes, seconds, joules, idle reading).
- **Done when:** each of the 3 methods has 10 valid repetitions (at least 5), in random order, with cool-downs. Bad runs are marked, not deleted.

## Step 8: Build-stage energy
- **Deliverable:** `results/build_energy.csv`: (a) BM25 index built locally with `perf`, (b) a local sample of passages encoded with `perf`, scaled to the full corpus, (c) FAISS build energy, (d) all index sizes from `du`.
- **Done when:** every build number has a repetition count and a note on how it was measured. Kaggle energy is never mixed in. The scaled encoding energy is labelled "estimated".

## Step 9: Analysis
- **Deliverable:** `scripts/08_analyze.py`, `results/summary.csv`, graphs in `results/figures/`, and `docs/results.md` (one table and one quality-versus-energy graph, in plain words).
- **Done when:** median, mean, SD and 95% CI per method; Mann-Whitney on energy; paired Wilcoxon on per-query quality; Holm correction; incremental cost; dominated methods named.

## Step 10: Paper and repo
- **Deliverable:** the proposal in `paper/` updated with real numbers (or a results section added), README final, all docs read once from the top.
- **Done when:** every number in the paper can be found in `results/` or `docs/results.md`, and the paper limits (abstract 250-300 words, section page limits) still hold.

---
Each step uses the same routine: patch from Claude, apply, `rm *.patch`, run, send the output
to Claude for review, commit, push. Claude adds the review to `docs/REVIEW.md` and the push to
`docs/PROGRESS.md`.
