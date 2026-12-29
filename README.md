# Energy-Effectiveness Trade-offs in Bengali Information Retrieval
### A Controlled Evaluation of Sparse, Dense, and Hybrid Retrieval

**Course:** EEE 4261: Green Computing, B.Sc. in Computer Science and Engineering, United International University (UIU)

This research was carried out as an individual course work project.

**Author:** Jasmin Sultana Shimu, Department of Computer Science and Engineering, UIU, Dhaka, Bangladesh

## Research purpose
To find out whether better Bengali search is worth the extra energy it uses.

## The story in short
Imagine that someone asks a search system, in Bengali, where the poet Jibanananda Das was born. The answer exists: a passage says that he was born in the city of Barishal. But the question says "birthplace", and the passage says "was born in". A person sees at once that they belong together. A system that only matches words does not.

This is a real question from the data. BM25, which matches words, put the right passage at rank 45. mDPR, a neural model that compares meaning, put it first.

So why not always use the neural model? Because it works harder, and work needs energy. This study ran three search methods on the same laptop, with the same 411 Bengali questions, and measured both the quality of the results and the energy they used.

The neural model found clearly better results, but it used 5.9 times the energy of BM25. Joining both methods used 7.9 times the energy. The joined method found more of the right passages in the first 100 results, but its first ten results were not clearly better ordered. No method wins everywhere. The best choice depends on what you need.

## Problem
- Bengali is a low-resource language, and a Bengali search system may have to run on a small computer.
- Earlier work shows which method finds better Bengali results, but not how much energy it uses.
- None of the 12 reviewed studies measures both energy and quality for Bengali search.

## Solution
One fair test that measures both. Three methods get the same data, the same laptop and the same settings:

| Method | How it searches | Quality of the first ten (nDCG@10) | Right passages found in the first 100 (Recall@100) | Energy per question |
|---|---|---|---|---|
| **BM25** | Matches words | 0.508 | 0.909 | 0.291 J |
| **mDPR** | Compares meaning with a neural model | 0.686 | 0.948 | 1.705 J |
| **Hybrid** | Joins both lists | 0.686 | 0.994 | 2.286 J |

**Which one to use**
- **BM25** for the lowest energy.
- **mDPR** for good results at the top of the list.
- **Hybrid** for finding most of the right passages.

## Methodology
![The whole method in one picture](paper/figures/methodology_pipeline.png)

- **Data:** the Bengali part of MIRACL, with 297,265 Wikipedia passages and 411 questions.
- **Indexes:** a word index for BM25, and a vector index for mDPR (each passage becomes 768 numbers).
- **Search:** each question goes to BM25, mDPR and the hybrid, which joins both lists with Reciprocal Rank Fusion.
- **Energy:** Linux `perf` reads the energy of the processor. The energy the laptop uses when idle is subtracted.
- **Fair runs:** every method runs 10 times in random order, with the same settings.
- **Quality:** nDCG@10 and Recall@100 are the main scores, with six more to support them.
- **Statistics:** Wilcoxon and Mann-Whitney tests check whether a difference could be only luck.
- **Query router:** seven small machine learning models try to pick the best method for each question. The selected one is then measured too.

## Contributions
- A fair comparison of BM25, a Bengali fine-tuned mDPR and their hybrid, with both quality and energy measured.
- Separate energy figures for building the indexes and for answering questions.
- The extra energy paid for each gain in quality, with statistical tests, and advice on which method suits which need.
- A first test of seven query routers. The selected one was estimated to save 4.4% energy, but the measurement showed no saving.

This work does not propose a new search method. It brings existing methods together in one controlled test for Bengali.

## Limitations
- One dataset with 411 questions, which is few for training a router.
- Only the energy of the processor was measured, and the readings were not checked with a power meter.
- The energy of encoding all passages is an estimate from 5,000 passages. The energy of the Kaggle GPU and of training the model is not included.
- One neural model, one way of joining the lists and one laptop. Other systems may give different numbers.

## Future work
- Check the readings with a power meter.
- Repeat the test on other computers and other Bengali datasets.
- Test more neural models and smaller vectors.
- Train the router with more questions.

---

# Project guide

## Folders
- `scripts/`  code, numbered in the order you run it
- `results/`  small result files and raw `perf` outputs (keep them all)
- `paper/`    the submitted proposal and the diagrams (the full paper is still under final review)
- `notebooks/`  Kaggle notebooks, clean and with outputs (log in `docs/NOTEBOOKS.md`)
- `docs/`     `README.md` (**start here**: what each document is for), `DECISIONS.md` (what, why, how and where), `results.md` (all results), `SCRIPTS.md` (every script), `FILES.md` (what every step and file does), `PLAN.md` (steps), `PROGRESS.md` (push log), `REVIEW.md` (reviews), `tools.md` (installed tools), `SOURCES.md` (where each data set, tool and idea comes from), `LITERATURE.md`, `LITERATURE_GAPS.md`, `LITERATURE_FLOWS.md`, `references.bib` (the literature review as text), `PATCHES.md` (patch serial log)
- `data/`, `indexes/`  big files, created locally, NOT on GitHub

## Setup (once)
```
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
sudo apt install openjdk-21-jdk      # Pyserini needs Java
```
Every new terminal: `source .venv/bin/activate`

## Run
```
python scripts/00_check_model.py     # does the mDPR checkpoint exist?
python scripts/01_bm25.py            # BM25 run file -> results/run_bm25.txt
python -m pyserini.eval.trec_eval -c -m ndcg_cut.10 -m recall.100 miracl-v1.0-bn-dev results/run_bm25.txt
```
Paper numbers to compare with (BM25, Bengali dev): nDCG@10 0.508, Recall@100 0.909.
Our result: nDCG@10 0.5079, Recall@100 0.9088.

### Dense vectors (mDPR)
```
python scripts/02_check_encoder.py   # laptop: which pooling and format work best
# then on Kaggle (GPU + Internet on): import and run notebooks/step3_kaggle_encode.ipynb
# download vectors_download.zip and unzip it into data/vectors/
python scripts/04_build_faiss.py     # -> indexes/mdpr_flat.faiss   (or: bash scripts/step3_local.sh data/vectors_download.zip)
python scripts/05_mdpr_search.py     # -> results/run_mdpr.txt
bash scripts/evaluate.sh results/run_mdpr.txt     # nDCG@10, Recall@100, MRR@10
python scripts/06_hybrid_rrf.py      # BM25 + mDPR with RRF -> results/run_hybrid.txt
bash scripts/evaluate.sh results/run_hybrid.txt
```

## Progress
- [x] Setup, model check, BM25 run
- [x] Encode passages (Kaggle GPU), FAISS index
- [x] mDPR run (nDCG@10 0.6860)
- [x] Hybrid-RRF run (nDCG@10 0.6865)
- [x] perf pilot
- [x] Full energy runs with equal threads (BM25 0.291 J, mDPR 1.705 J, hybrid 2.286 J per query)
- [x] Energy of the query router (1.716 J per query: no saving against mDPR)
- [x] Build-stage energy (`bash scripts/08_run.sh`)
- [x] Analysis (`python scripts/10_analyze.py`, results in `docs/results.md`)
- [x] Write the full paper
- [ ] Final review of the paper
