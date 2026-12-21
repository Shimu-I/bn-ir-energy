#!/usr/bin/env bash
# Scores a run file on Bengali MIRACL dev: nDCG@10, Recall@100 and MRR@10.
# Usage:  bash scripts/evaluate.sh results/run_bm25.txt
cd "$(dirname "$0")/.."
source .venv/bin/activate
RUN="${1:?usage: bash scripts/evaluate.sh results/run_X.txt}"
python -m pyserini.eval.trec_eval -c -m ndcg_cut.10 -m recall.100 miracl-v1.0-bn-dev "$RUN"
python -m pyserini.eval.trec_eval -c -M 10 -m recip_rank miracl-v1.0-bn-dev "$RUN"
