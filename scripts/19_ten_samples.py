"""Work through the whole method with 10 questions and 10 passages. For understanding only, not a result of the study.

Steps 1 to 4 (prepare, index, search, join) are calculated inside a small collection of 10 passages.
Steps 5 to 8 (quality, statistics, energy, router) use the real scores that the same 10 questions got in the study.
Usage:   python scripts/19_ten_samples.py       (needs Java 21, the BM25 index, the mDPR model and the FAISS index)
Output:  results/extra/ten_samples.json         (explained in docs/TEN_SAMPLES.md)
"""
import itertools, json, math, os
os.environ.setdefault("HF_HUB_OFFLINE", "1")
from collections import Counter
import faiss, numpy as np, pandas as pd, torch
from pyserini.analysis import Analyzer, get_lucene_analyzer
from pyserini.search import get_qrels, get_topics
from scipy import stats
from transformers import AutoModel, AutoTokenizer
from router_features import live_features, IdfFeatures, TEXT_NAMES

QIDS = ["1845", "1377", "1435", "1501", "1387", "515", "884", "1296", "366", "115"]
K1, B, K = 0.9, 0.4, 60                                    # BM25 settings of Pyserini, and k of RRF
M = ["bm25", "mdpr", "hybrid"]
R = {}

# 1. samples: every question with its relevant passage that stands highest in the hybrid list
T = {str(k): v["title"] for k, v in get_topics("miracl-v1.0-bn-dev").items()}
J = {str(k): {d for d, v in q.items() if int(v) > 0} for k, q in get_qrels("miracl-v1.0-bn-dev").items()}
runs = {m: {q: [] for q in QIDS} for m in M}
for m in M:
    for line in open(f"results/run_{m}.txt", encoding="utf-8"):
        q, _, d, rank, s, _ = line.split()
        if q in runs[m]: runs[m][q].append((d, float(s)))
docids = [next(d for d, _ in runs["hybrid"][q] if d in J[q]) for q in QIDS]
assert len(set(docids)) == 10
text = {}
for line in open("data/corpus_bn/docs.jsonl", encoding="utf-8"):
    if any(d in line[:60] for d in docids):
        r = json.loads(line); i = str(r.get("id", r.get("docid", r.get("_id"))))
        if i in docids: text[i] = r
an = Analyzer(get_lucene_analyzer(language="bn"))
full = lambda r: r.get("contents") or (r.get("title", "") + " " + r.get("text", ""))
R["samples"] = [dict(q=f"Q{i + 1}", qid=q, question=T[q], p=f"P{i + 1}", docid=d, passage=full(text[d]), judged_relevant=len(J[q])) for i, (q, d) in enumerate(zip(QIDS, docids))]

# 2. inverted index of the 10 passages
terms = [an.analyze(s["passage"]) for s in R["samples"]]; tf = [Counter(t) for t in terms]
dl = [len(t) for t in terms]; avg = sum(dl) / 10; df = Counter(w for t in tf for w in t)
idf = lambda w: math.log(1 + (10 - df[w] + .5) / (df[w] + .5))
def part(w, p): f = tf[p][w]; return idf(w) * f / (f + K1 * (1 - B + B * dl[p] / avg))
R["index"] = dict(lengths=dl, average=avg, different_words=len(df))
def order(s): return sorted(range(10), key=lambda i: (-s[i], i))

# 3. BM25 and mDPR inside the 10 passages
tok = AutoTokenizer.from_pretrained("castorini/mdpr-tied-pft-msmarco-ft-miracl-bn"); torch.set_grad_enabled(False)
model = AutoModel.from_pretrained("castorini/mdpr-tied-pft-msmarco-ft-miracl-bn").eval()
ix = faiss.read_index("indexes/mdpr_flat.faiss", faiss.IO_FLAG_MMAP); pos = {d: i for i, d in enumerate(open("indexes/mdpr_docids.txt", encoding="utf-8").read().split("\n"))}
PV = np.vstack([ix.reconstruct(pos[d]) for d in docids])
QV = np.vstack([model(**tok([T[q]], truncation=True, max_length=64, return_tensors="pt")).last_hidden_state[0, 0].numpy() for q in QIDS])
DOT = QV @ PV.T
for i, q in enumerate(QIDS):                               # the same numbers as in the full run
    s = dict(runs["mdpr"][q]).get(docids[i]); assert s is None or abs(s - DOT[i, i]) < .01, (q, s, DOT[i, i])
R["search"] = []
for i, q in enumerate(QIDS):
    qt = an.analyze(T[q]); bs = [sum(part(w, p) for w in qt) for p in range(10)]
    bl = [p for p in order(bs) if bs[p] > 0]; ml = order(DOT[i])
    fused = {p: sum(1 / (K + l.index(p) + 1) for l in (bl, ml) if p in l) for p in range(10)}; hl = sorted(fused, key=lambda p: (-fused[p], p))
    R["search"].append(dict(q=f"Q{i + 1}", terms=[dict(term=w, df=df[w], idf=idf(w), tf=[tf[p][w] for p in range(10)], part=[part(w, p) for p in range(10)]) for w in qt],
        bm25_scores=bs, bm25_list=[p + 1 for p in bl], mdpr_scores=DOT[i].tolist(), mdpr_list=[p + 1 for p in ml], rrf={p + 1: fused[p] for p in range(10)}, hybrid_list=[p + 1 for p in hl],
        rank_of_answer=dict(bm25=bl.index(i) + 1 if i in bl else None, mdpr=ml.index(i) + 1, hybrid=hl.index(i) + 1)))
R["vectors"] = dict(question1=QV[0, :6].tolist(), passage1=PV[0, :6].tolist(), first6=float(QV[0, :6] @ PV[0, :6]), all768=float(DOT[0, 0]))

# 5. quality in the real study (297,265 passages)
P = pd.read_csv("results/per_query.csv", dtype={"qid": str}).set_index("qid"); R["quality"] = []
for i, q in enumerate(QIDS):
    row = dict(q=f"Q{i + 1}", relevant=len(J[q]))
    for m in M:
        ranks = [r for r, (d, _) in enumerate(runs[m][q], 1) if d in J[q]]
        nd = sum(1 / math.log2(r + 1) for r in ranks if r <= 10) / sum(1 / math.log2(r + 1) for r in range(1, min(10, len(J[q])) + 1))
        rec = sum(r <= 100 for r in ranks) / len(J[q]); mrr = 1 / ranks[0] if ranks and ranks[0] <= 10 else 0
        for a, b in ((nd, "ndcg_at_10"), (rec, "recall_at_100"), (mrr, "mrr_at_10")): assert abs(a - P.loc[q, f"{b}_{m}"]) < 2e-4, (q, m, b, a, P.loc[q, f"{b}_{m}"])
        row[m] = dict(ranks=[r for r in ranks if r <= 100], ndcg=nd, recall=rec, mrr=mrr)
    R["quality"].append(row)
mean = {m: {x: float(np.mean([r[m][x] for r in R["quality"]])) for x in ("ndcg", "recall", "mrr")} for m in M}; R["mean"] = mean

# 6. statistics on the 10 questions
def wilcoxon(a, b):
    d = [round(y - x, 4) for x, y in zip(a, b)]; nz = [v for v in d if v]; rk = stats.rankdata([abs(v) for v in nz])
    plus = sum(r for r, v in zip(rk, nz) if v > 0); minus = sum(r for r, v in zip(rk, nz) if v < 0); w = min(plus, minus)
    allw = [sum(r for r, s in zip(rk, sg) if s) for sg in itertools.product((0, 1), repeat=len(nz))]; tot = sum(rk)
    hit = sum(min(x, tot - x) <= w + 1e-9 for x in allw)
    return dict(diff=d, ranks=[None if not v else float(rk[[i for i, z in enumerate(d) if z].index(j)]) for j, v in enumerate(d)], plus=float(plus), minus=float(minus), patterns=len(allw), as_extreme=hit, p=hit / len(allw))
nd = {m: [r[m]["ndcg"] for r in R["quality"]] for m in M}
R["wilcoxon"] = {f"{a}-{b}": wilcoxon(nd[a], nd[b]) for a, b in (("bm25", "mdpr"), ("bm25", "hybrid"), ("mdpr", "hybrid"))}
ps = sorted((v["p"], k) for k, v in R["wilcoxon"].items()); top = 0; R["holm"] = []
for i, (p, k) in enumerate(ps): top = max(top, min(1, p * (3 - i))); R["holm"].append(dict(pair=k, p=p, times=3 - i, p_holm=top))

# 7. energy: the 10 real runs of each method
E = pd.read_csv("results/perf/equal_threads_runs.csv"); E = E[E.tag == "equal_threads"]
R["energy_runs"] = {m: sorted(E[E.method == m].net_j_per_query.tolist()) for m in M + ["router_nb"]}
r = E[E.method == "mdpr"].iloc[0]; R["energy_example"] = {c: float(r[c]) for c in ("idle_pkg_j", "idle_window_s", "pkg_j", "window_s", "queries_done", "idle_power_w", "net_pkg_j", "net_j_per_query")}
R["energy_mean"] = {m: float(np.mean(v)) for m, v in R["energy_runs"].items()}; e = R["energy_mean"]
x, y = R["energy_runs"]["bm25"], R["energy_runs"]["mdpr"]; R["mann_whitney"] = dict(u=sum(b > a for a in x for b in y), pairs=100, p_study=float(stats.mannwhitneyu(x, y, method="exact").pvalue))
R["trade"] = [dict(a=a, b=b, extra_j=e[b] - e[a], gain=mean[b]["ndcg"] - mean[a]["ndcg"], j_per_001=(e[b] - e[a]) / (mean[b]["ndcg"] - mean[a]["ndcg"]) * .01) for a, b in (("bm25", "mdpr"), ("bm25", "hybrid"), ("mdpr", "hybrid"))]

# 8. router
C = pd.read_csv("results/ml_equal_threads/choices.csv", dtype={"qid": str}); idx = IdfFeatures(); names = TEXT_NAMES + ["idf_mean", "idf_max", "idf_min", "idf_std", "idf_sum"]; R["router"] = []
for i, q in enumerate(QIDS):
    c = C[C.qid == q]; first = c[c["repeat"] == 1].iloc[0]; best = max(M, key=lambda m: (round(P.loc[q, f"ndcg_at_10_{m}"], 4), -M.index(m))); assert best == first["best"]
    R["router"].append(dict(q=f"Q{i + 1}", features=dict(zip(names, map(float, live_features(T[q], idx)))), label=best, choice=first["Naive Bayes"], choices_5_repeats=c["Naive Bayes"].tolist(), ndcg=float(P.loc[q, f"ndcg_at_10_{first['Naive Bayes']}"])))
R["router_total"] = dict(ndcg=float(np.mean([r["ndcg"] for r in R["router"]])), est_j=float(np.mean([e[r["choice"]] for r in R["router"]])))
f = "idf_mean"; learn, test = R["router"][:8], R["router"][8:]; nb = dict(feature=f, classes={}, test=[])   # a very small naive Bayes with one feature
for m in M:
    v = [r["features"][f] for r in learn if r["label"] == m]
    if len(v) > 1: nb["classes"][m] = dict(n=len(v), prior=len(v) / 8, mean=float(np.mean(v)), sd=float(np.std(v)), values=v)
for r in test:
    s = {m: c["prior"] * math.exp(-(r["features"][f] - c["mean"]) ** 2 / (2 * c["sd"] ** 2)) / (c["sd"] * math.sqrt(2 * math.pi)) for m, c in nb["classes"].items()}; t = sum(s.values())
    nb["test"].append(dict(q=r["q"], x=r["features"][f], label=r["label"], score=s, chance={m: v / t for m, v in s.items()}, choice=max(s, key=s.get)))
R["small_bayes"] = nb
json.dump(R, open("results/extra/ten_samples.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=lambda o: o.item()); print("wrote results/extra/ten_samples.json")
