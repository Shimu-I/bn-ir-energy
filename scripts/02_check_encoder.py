"""Small test of the mDPR encoder (laptop CPU, a few minutes).

The model card does not say how to turn the model output into one vector, so we test
2 ways to pool (cls, mean) x 2 passage formats (pair, text_only) on a small sample
and see which one finds the right passages best. Use the winner for the full encoding.
"""
import json
import random

import numpy as np
import torch
from pyserini.search import get_qrels, get_topics
from pyserini.search.lucene import LuceneSearcher
from transformers import AutoModel, AutoTokenizer

MODEL = "castorini/mdpr-tied-pft-msmarco-ft-miracl-bn"
N_QUERIES, N_DISTRACTORS, BATCH = 20, 2000, 16
random.seed(0)

tok = AutoTokenizer.from_pretrained(MODEL)
model = AutoModel.from_pretrained(MODEL).eval()
print("architecture:", model.config.architectures, "| hidden size:", model.config.hidden_size)

searcher = LuceneSearcher.from_prebuilt_index("miracl-v1.0-bn")
topics = {str(k): v for k, v in get_topics("miracl-v1.0-bn-dev").items()}
qrels = {str(k): v for k, v in get_qrels("miracl-v1.0-bn-dev").items()}


def passage(doc):
    raw = doc.raw()
    if raw is None:
        raise SystemExit("This index does not store passage text. Tell Claude.")
    try:
        d = json.loads(raw)
        return d["docid"], d.get("title", ""), d.get("text", "")
    except (ValueError, KeyError):
        return doc.docid(), "", raw


# pick queries that have at least one correct passage
qids = random.sample([q for q in sorted(qrels) if q in topics and any(int(r) > 0 for r in qrels[q].values())], N_QUERIES)
pos = {q: {d for d, r in qrels[q].items() if int(r) > 0} for q in qids}

pool = {}
for q in qids:
    for d in pos[q]:
        doc = searcher.doc(d)
        if doc is not None:
            pool[d] = passage(doc)
for i in random.sample(range(searcher.num_docs), N_DISTRACTORS):
    docid, title, text = passage(searcher.doc(i))
    pool[docid] = (docid, title, text)
ids = list(pool)
print(f"{len(qids)} queries, {len(ids)} passages in the test pool")


def encode(a, b=None, max_len=256):
    cls, mean = [], []
    for i in range(0, len(a), BATCH):
        args = (a[i:i + BATCH],) if b is None else (a[i:i + BATCH], b[i:i + BATCH])
        enc = tok(*args, padding=True, truncation=True, max_length=max_len, return_tensors="pt")
        with torch.no_grad():
            h = model(**enc).last_hidden_state
        m = enc["attention_mask"].unsqueeze(-1)
        cls.append(h[:, 0])
        mean.append((h * m).sum(1) / m.sum(1))
    return {"cls": torch.cat(cls).numpy(), "mean": torch.cat(mean).numpy()}


Q = encode([topics[q]["title"] for q in qids], max_len=64)
P = {
    "pair": encode([pool[d][1] for d in ids], [pool[d][2] for d in ids]),
    "text_only": encode([pool[d][2] for d in ids]),
}

print("\nformat      pooling   MRR@10   Recall@10   (higher is better)")
for fmt in P:
    for pooling in ("cls", "mean"):
        scores = Q[pooling] @ P[fmt][pooling].T
        mrr, rec = [], []
        for qi, q in enumerate(qids):
            top = [ids[j] for j in np.argsort(-scores[qi])[:10]]
            hit = [rank for rank, d in enumerate(top, 1) if d in pos[q]]
            mrr.append(1 / hit[0] if hit else 0)
            have = pos[q] & set(ids)
            rec.append(len(set(top) & have) / max(len(have), 1))
        print(f"{fmt:<11} {pooling:<9} {np.mean(mrr):.3f}    {np.mean(rec):.3f}")
