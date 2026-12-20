"""Build the exact (flat) FAISS index from the vector shards downloaded from Kaggle.

Put the Kaggle files in data/vectors/ first. Output goes to indexes/ (not on GitHub).
"""
import glob
import os

import faiss
import numpy as np

shards = sorted(glob.glob("data/vectors/vec_*.npy"))
if not shards:
    raise SystemExit("No files in data/vectors/. Copy the Kaggle output there first.")

vecs, docids = [], []
for f in shards:
    vecs.append(np.load(f))
    with open(f.replace("vec_", "docids_").replace(".npy", ".txt"), encoding="utf-8") as fh:
        docids += fh.read().split("\n")
vecs = np.vstack(vecs).astype(np.float32)
assert len(vecs) == len(docids), "vectors and docids do not match"
print("vectors:", vecs.shape, "(MIRACL Bengali should have 297265 rows)")

index = faiss.IndexFlatIP(vecs.shape[1])  # exact search, inner product
index.add(vecs)
os.makedirs("indexes", exist_ok=True)
faiss.write_index(index, "indexes/mdpr_flat.faiss")
with open("indexes/mdpr_docids.txt", "w", encoding="utf-8") as fh:
    fh.write("\n".join(docids))
print("saved indexes/mdpr_flat.faiss")
