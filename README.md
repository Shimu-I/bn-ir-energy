# bn-ir-energy

Energy-effectiveness trade-offs in Bengali information retrieval:
BM25 vs mDPR vs Hybrid (RRF) on Bengali MIRACL. Energy is measured with Linux `perf`.

## Folders
- `scripts/`  code, numbered in the order you run it
- `results/`  small result files and raw `perf` outputs (keep them all)
- `paper/`    the Overleaf proposal
- `notebooks/`  Kaggle notebooks, clean and with outputs (log in `docs/NOTEBOOKS.md`)
- `docs/`     `FILES.md` (**start here**: what every step and file does), `PLAN.md` (steps), `PROGRESS.md` (push log), `REVIEW.md` (reviews), `tools.md` (installed tools), `SOURCES.md` (where each data set, tool and idea comes from), `LITERATURE.md`, `LITERATURE_GAPS.md`, `LITERATURE_FLOWS.md`, `references.bib` (the literature review as text), `PATCHES.md` (patch serial log)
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
- [ ] Update paper
