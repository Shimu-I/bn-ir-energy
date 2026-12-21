"""Step 4: search the FAISS index with the Bengali MIRACL dev queries (mDPR).

Needs indexes/mdpr_flat.faiss and indexes/mdpr_docids.txt (made by 04_build_faiss.py).
Writes a TREC run file with 1,000 passages per query.

Usage:  python scripts/05_mdpr_search.py            # all 411 dev queries
        python scripts/05_mdpr_search.py --limit 20 # quick test
"""
import argparse
import time

import faiss
import numpy as np
import torch
from pyserini.search import get_topics
from transformers import AutoModel, AutoTokenizer

ap = argparse.ArgumentParser()
ap.add_argument("--out", default="results/run_mdpr.txt")
ap.add_argument("--k", type=int, default=1000)
ap.add_argument("--limit", type=int, default=0, help="only the first N queries (for a test)")
ap.add_argument("--batch", type=int, default=32)
a = ap.parse_args()

MODEL = "castorini/mdpr-tied-pft-msmarco-ft-miracl-bn"
torch.set_grad_enabled(False)

t0 = time.time()
tok = AutoTokenizer.from_pretrained(MODEL)
model = AutoModel.from_pretrained(MODEL).eval()
index = faiss.read_index("indexes/mdpr_flat.faiss")
docids = open("indexes/mdpr_docids.txt", encoding="utf-8").read().split("\n")
assert index.ntotal == len(docids), "index and docids do not match"
print(f"loaded model and index ({index.ntotal} passages) in {time.time() - t0:.1f} s")

topics = get_topics("miracl-v1.0-bn-dev")
qids = list(topics)
if a.limit:
    qids = qids[:a.limit]
queries = [topics[q]["title"] for q in qids]

t1 = time.time()
vecs = []
for i in range(0, len(queries), a.batch):
    enc = tok(queries[i:i + a.batch], padding=True, truncation=True, max_length=64, return_tensors="pt")
    vecs.append(model(**enc).last_hidden_state[:, 0].numpy())  # cls pooling, same as the passages
qvecs = np.vstack(vecs).astype(np.float32)
t_enc = time.time() - t1

t2 = time.time()
scores, ids = index.search(qvecs, a.k)
t_search = time.time() - t2

with open(a.out, "w", encoding="utf-8") as out:
    for qi, qid in enumerate(qids):
        for rank, (s, j) in enumerate(zip(scores[qi], ids[qi]), start=1):
            if j >= 0:
                out.write(f"{qid} Q0 {docids[j]} {rank} {s:.6f} mdpr\n")
print(f"{len(qids)} queries: encode {t_enc:.1f} s, search {t_search:.1f} s, wrote {a.out}")
