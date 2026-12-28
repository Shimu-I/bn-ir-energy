"""Step 8, preparation (not measured): write the Bengali passages to one JSONL file.

The ready-made Pyserini index stores every passage as docid, title and text, so nothing has to be
downloaded. Checks the count and that the ids are the same as in the mDPR index.

Usage:  python scripts/08_prepare_corpus.py        -> data/corpus_bn/docs.jsonl (not on GitHub)
"""
import json
import os

from pyserini.search.lucene import LuceneSearcher

OUT = "data/corpus_bn/docs.jsonl"
s = LuceneSearcher.from_prebuilt_index("miracl-v1.0-bn")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
ids = []
with open(OUT + ".part", "w", encoding="utf-8") as f:
    for i in range(s.num_docs):
        d = json.loads(s.doc(i).raw())
        ids.append(d["docid"])
        f.write(json.dumps({"docid": d["docid"], "title": d["title"], "text": d["text"]}, ensure_ascii=False) + "\n")
want = open("indexes/mdpr_docids.txt", encoding="utf-8").read().split("\n")
assert len(ids) == 297265, f"expected 297265 passages, got {len(ids)}"
assert len(set(ids)) == len(ids) and set(ids) == set(want), "ids differ from the mDPR index"
os.replace(OUT + ".part", OUT)
print(f"wrote {len(ids)} passages to {OUT} ({os.path.getsize(OUT) / 1e6:.0f} MB); ids match the mDPR index")
