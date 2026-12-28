"""Query features for the router (Step 11). Used by 09_router.py (training) and 07_measure.py (live)."""
import numpy as np

TEXT_NAMES = ["n_chars", "n_words", "avg_word_len", "n_digits", "n_latin", "n_punct", "n_bengali"]
IDF_NAMES = ["idf_mean", "idf_max", "idf_min"]


def text_features(q):
    words = q.split()
    return [len(q), len(words), np.mean([len(w) for w in words]) if words else 0,
            sum(c.isdigit() for c in q), sum(("a" <= c.lower() <= "z") for c in q),
            sum(not c.isalnum() and not c.isspace() for c in q),
            sum("\u0980" <= c <= "\u09ff" for c in q)]  # Bengali letters


class IdfFeatures:
    """Word rarity from the BM25 index (document frequency of each query word)."""

    def __init__(self):
        from pyserini.analysis import Analyzer, get_lucene_analyzer
        from pyserini.index.lucene import LuceneIndexReader
        self.reader = LuceneIndexReader.from_prebuilt_index("miracl-v1.0-bn")
        self.an = Analyzer(get_lucene_analyzer(language="bn"))
        self.N = self.reader.stats()["documents"]

    def __call__(self, q):
        idf = [np.log((self.N + 1) / (self.reader.get_term_counts(t, analyzer=None)[0] + 1))
               for t in self.an.analyze(q)]
        return [np.mean(idf), np.max(idf), np.min(idf)] if idf else [0, 0, 0]
