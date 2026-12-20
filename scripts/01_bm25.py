"""Run BM25 on the Bengali MIRACL dev queries and save a run file.

Needs Java 21 (Pyserini uses it). Uses the ready-made Pyserini index.
"""
import time
from pyserini.search.lucene import LuceneSearcher
from pyserini.search import get_topics

searcher = LuceneSearcher.from_prebuilt_index("miracl-v1.0-bn")
searcher.set_language("bn")
topics = get_topics("miracl-v1.0-bn-dev")  # 411 queries

start = time.time()
with open("results/run_bm25.txt", "w", encoding="utf-8") as out:
    for qid, q in topics.items():
        hits = searcher.search(q["title"], k=1000)
        for rank, h in enumerate(hits, start=1):
            out.write(f"{qid} Q0 {h.docid} {rank} {h.score:.6f} bm25\n")
print(f"{len(topics)} queries in {time.time() - start:.1f} s")
