"""Encode all Bengali MIRACL passages with mDPR. Run this on Kaggle (GPU on, Internet on).

Example:  python 03_encode_kaggle.py --pooling cls --fmt pair
Saves vectors in shards, so if Kaggle stops you can run it again and it continues.
"""
import argparse
import glob
import gzip
import json
import os

import numpy as np
import torch
from huggingface_hub import snapshot_download
from transformers import AutoModel, AutoTokenizer

ap = argparse.ArgumentParser()
ap.add_argument("--pooling", choices=["cls", "mean"], required=True)
ap.add_argument("--fmt", choices=["pair", "text_only"], required=True)
ap.add_argument("--out", default="/kaggle/working/vectors")
ap.add_argument("--shard", type=int, default=20000)
ap.add_argument("--batch", type=int, default=128)
ap.add_argument("--limit", type=int, default=0, help="only the first N passages (for a test)")
a = ap.parse_args()

MODEL = "castorini/mdpr-tied-pft-msmarco-ft-miracl-bn"
os.makedirs(a.out, exist_ok=True)

folder = snapshot_download("miracl/miracl-corpus", repo_type="dataset", allow_patterns="miracl-corpus-v1.0-bn/*")
files = sorted(glob.glob(os.path.join(folder, "miracl-corpus-v1.0-bn", "*.jsonl*")))
print("corpus files:", files)
docs = []
for f in files:
    with (gzip.open(f, "rt", encoding="utf-8") if f.endswith(".gz") else open(f, encoding="utf-8")) as fh:
        docs += [json.loads(line) for line in fh]
if a.limit:
    docs = docs[:a.limit]
print("passages:", len(docs), "(MIRACL Bengali should have 297265)")

dev = "cuda" if torch.cuda.is_available() else "cpu"
tok = AutoTokenizer.from_pretrained(MODEL)
model = AutoModel.from_pretrained(MODEL).to(dev).eval()
print("device:", dev)

for s in range(0, len(docs), a.shard):
    name = f"{s // a.shard:03d}"
    if os.path.exists(f"{a.out}/vec_{name}.npy"):
        continue  # already done
    part = docs[s:s + a.shard]
    order = sorted(range(len(part)), key=lambda i: len(part[i]["text"]))  # similar lengths together = faster
    vecs = np.zeros((len(part), model.config.hidden_size), dtype=np.float32)
    for b in range(0, len(order), a.batch):
        idx = order[b:b + a.batch]
        titles = [part[i]["title"] for i in idx]
        texts = [part[i]["text"] for i in idx]
        args = (titles, texts) if a.fmt == "pair" else (texts,)
        enc = tok(*args, padding=True, truncation=True, max_length=256, return_tensors="pt").to(dev)
        with torch.no_grad(), torch.autocast(dev, dtype=torch.float16, enabled=(dev == "cuda")):
            h = model(**enc).last_hidden_state
        if a.pooling == "cls":
            v = h[:, 0]
        else:
            m = enc["attention_mask"].unsqueeze(-1)
            v = (h * m).sum(1) / m.sum(1)
        vecs[idx] = v.float().cpu().numpy()
    with open(f"{a.out}/docids_{name}.txt", "w") as fh:
        fh.write("\n".join(d["docid"] for d in part))
    np.save(f"{a.out}/vec_{name}.npy", vecs)
    print("shard", name, "done", flush=True)
