# bn-ir-energy

Energy-effectiveness trade-offs in Bengali information retrieval:
BM25 vs mDPR vs Hybrid (RRF) on Bengali MIRACL. Energy is measured with Linux `perf`.

## Folders
- `scripts/`  code, numbered in the order you run it
- `results/`  run files and raw `perf` outputs (small files, keep them all)
- `paper/`    the Overleaf proposal
- `data/`, `indexes/`  big files, created locally, NOT on GitHub

## Setup (once)
```
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
sudo apt install openjdk-21-jdk      # Pyserini needs Java
```

## Run
```
python scripts/00_check_model.py     # does the mDPR checkpoint exist?
python scripts/01_bm25.py            # BM25 run file -> results/run_bm25.txt
python -m pyserini.eval.trec_eval -c -m ndcg_cut.10 -m recall.100 miracl-v1.0-bn-dev results/run_bm25.txt
```
Paper numbers to compare with (BM25, Bengali dev): nDCG@10 0.508, Recall@100 0.909.

## Progress
- [ ] Day 1: setup, model check, BM25 run
- [ ] Day 2: encode passages (Kaggle GPU), FAISS index
- [ ] Day 3: mDPR + Hybrid-RRF runs
- [ ] Day 4: perf pilot
- [ ] Day 5-6: full energy runs
- [ ] Day 7: analysis, update paper
