# bn-ir-energy

Energy-effectiveness trade-offs in Bengali information retrieval:
BM25 vs mDPR vs Hybrid (RRF) on Bengali MIRACL. Energy is measured with Linux `perf`.

## Folders
- `scripts/`  code, numbered in the order you run it
- `results/`  small result files and raw `perf` outputs (keep them all)
- `paper/`    the Overleaf proposal
- `docs/`     `PLAN.md` (steps), `PROGRESS.md` (push log), `REVIEW.md` (reviews), `tools.md` (installed tools)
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
# then on Kaggle (GPU + Internet on), with the winner from the line above:
#   !git clone https://github.com/Shimu-I/bn-ir-energy
#   !python bn-ir-energy/scripts/03_encode_kaggle.py --pooling cls --fmt pair
# download /kaggle/working/vectors and put the files in data/vectors/
python scripts/04_build_faiss.py     # -> indexes/mdpr_flat.faiss
```

## Progress
- [x] Setup, model check, BM25 run
- [ ] Encode passages (Kaggle GPU), FAISS index
- [ ] mDPR + Hybrid-RRF runs
- [ ] perf pilot
- [ ] Full energy runs
- [ ] Analysis, update paper
