"""Steps 6-7: measure energy of one method with `perf stat`.

One process = one run:  load (not measured) -> warm-up pass (not measured)
-> cool-down -> idle window -> measured window -> one row in results/perf/runs.csv

Methods: idle | bm25 | mdpr | hybrid | router (the router picks one of the three for each query) | router_nb.
router = the first router (its 10 runs are not valid, see docs/REVIEW.md).  router_nb = Step 12: naive Bayes, and every
query is routed by a model that never saw it (made by scripts/13_router_models.py).  Queries are handled one at a time
(batch = 1) so we get the cost of an online query.

Examples
  PERF_CMD="sudo perf" python scripts/07_measure.py --method bm25 --split train --cooldown 20 --tag pilot
  python scripts/07_measure.py --method idle --min-seconds 10 --tag test     # no model needed
"""
import argparse, csv, os, random, shutil, subprocess, sys, time, datetime
sys.path.insert(0, os.path.dirname(__file__))
import perf_tools as pt

ap = argparse.ArgumentParser()
ap.add_argument("--method", required=True, choices=["idle", "bm25", "mdpr", "hybrid", "router", "router_nb"])
ap.add_argument("--split", default="train", choices=["train", "dev"],
                help="train = pilot (proposal: training queries are for script and timing tests); dev = final runs")
ap.add_argument("--nq", type=int, default=411, help="number of queries in one pass")
ap.add_argument("--min-seconds", type=float, default=30, help="measured window is at least this long")
ap.add_argument("--idle-seconds", type=float, default=30)
ap.add_argument("--cooldown", type=float, default=60)
ap.add_argument("--rep", type=int, default=1)
ap.add_argument("--tag", default="pilot")
ap.add_argument("--events", default=",".join(pt.ENERGY_EVENTS),
                help="first event = package, second (optional) = cores")
ap.add_argument("--out", default="results/perf/runs.csv")
ap.add_argument("--timing-dir", help="no energy: time every query 3 times, save it here with the peak memory, and stop")
a = ap.parse_args()
events = a.events.split(",")
THREADS = 6                                       # one per real core of the Ryzen 5 7430U
os.makedirs("results/perf", exist_ok=True)
stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
rawdir = "results/perf/raw"; os.makedirs(rawdir, exist_ok=True)


def window(seconds=None, work=None, name="x"):
    """Run perf, count only while `work` runs (or for `seconds` of sleep)."""
    raw = f"{rawdir}/{stamp}_{a.method}_{a.rep}_{name}.csv"
    s = pt.PerfSession(events, raw); s.start()
    t0 = time.perf_counter(); s.enable()
    info = work() if work else (time.sleep(seconds) or None)
    t1 = time.perf_counter(); s.disable()
    tot = s.finish()
    return tot, t1 - t0, info


def joules(tot, ev):
    v = tot.get(ev, (None,))[0]
    return "" if v is None else round(v, 4)


# ---------- load (not measured) ----------
search = None
if a.method != "idle":
    from pyserini.search import get_topics
    topics = None
    for name in ([f"miracl-v1.0-bn-{a.split}"] + (["miracl-v1.0-bn-dev"] if a.split == "train" else [])):
        try:
            topics = get_topics(name); used = name; break
        except Exception as e:
            print(f"topics {name} not available: {e}")
    if topics is None:
        sys.exit("no query set found")
    if used.endswith("dev") and a.split == "train":
        print("WARNING: train topics not found, pilot uses dev queries (fine for a script test only)")
    queries = [t["title"] for t in list(topics.values())[:a.nq]]
    print(f"{len(queries)} queries from {used}")

    if a.method in ("bm25", "hybrid", "router", "router_nb"):
        from pyserini.search.lucene import LuceneSearcher
        bm = LuceneSearcher.from_prebuilt_index("miracl-v1.0-bn"); bm.set_language("bn")
    if a.method in ("mdpr", "hybrid", "router", "router_nb"):
        # Same library order and thread count for every method. Before 29 Dec 2026 (evening) this was not fixed: FAISS got
        # 12 threads in the mdpr runs but 6 in the hybrid and router runs, so they could not be compared fairly.
        from pyserini.search.lucene import LuceneSearcher  # noqa: F401  (must come before faiss, also for mdpr)
        import faiss, numpy as np, torch
        faiss.omp_set_num_threads(THREADS); torch.set_num_threads(THREADS)
        from transformers import AutoModel, AutoTokenizer
        torch.set_grad_enabled(False)
        M = "castorini/mdpr-tied-pft-msmarco-ft-miracl-bn"
        tok = AutoTokenizer.from_pretrained(M); model = AutoModel.from_pretrained(M).eval()
        index = faiss.read_index("indexes/mdpr_flat.faiss")
        docids = open("indexes/mdpr_docids.txt", encoding="utf-8").read().split("\n")
        if (faiss.omp_get_max_threads(), torch.get_num_threads()) != (THREADS, THREADS):
            sys.exit(f"STOP: threads are not {THREADS}: FAISS {faiss.omp_get_max_threads()}, torch {torch.get_num_threads()}")
        print(f"threads: FAISS {THREADS}, torch {THREADS}")

    def dense(q):
        enc = tok([q], truncation=True, max_length=64, return_tensors="pt")
        v = model(**enc).last_hidden_state[:, 0].numpy().astype("float32")
        sc, ids = index.search(v, 1000)
        return [docids[j] for j in ids[0] if j >= 0]

    def sparse(q):
        return [h.docid for h in bm.search(q, k=1000)]

    def rrf(lists, k=60):  # same rule as scripts/06_hybrid_rrf.py
        s = {}
        for l in lists:
            for r, d in enumerate(l, start=1):
                s[d] = s.get(d, 0.0) + 1.0 / (k + r)
        return sorted(s, key=lambda d: (-s[d], d))[:1000]

    def hybrid(q):
        return rrf([sparse(q), dense(q)])

    route = None
    if a.method == "router":
        # features, prediction and the chosen search are all inside the measured window
        import joblib
        from router_features import IdfFeatures, text_features
        pack = joblib.load("results/router_model.joblib")
        idf = IdfFeatures() if "idf_mean" in pack["names"] else None
        chosen_by_router = {"bm25": sparse, "mdpr": dense, "hybrid": hybrid}

        def route(q):
            f = text_features(q) + (idf(q) if idf else [])
            m = pack["methods"][int(pack["model"].predict([f])[0])]
            return chosen_by_router[m](q)

    if a.method == "router_nb":
        # as above, all inside the measured window. Repetition r uses cross-validation repeat (r - 1) % 5 + 1.
        import joblib
        from router_features import IdfFeatures, live_features
        pack = joblib.load("results/ml/router_nb_models.joblib")
        part = pack["repeats"][(a.rep - 1) % len(pack["repeats"])]
        idf, search_by, picked = IdfFeatures(), {"bm25": sparse, "mdpr": dense, "hybrid": hybrid}, {}
        fold_of = {t["title"]: part["fold_of"][str(q)] for q, t in topics.items()} if used.endswith("dev") else {}

        def route(q):
            model, t = part["models"][fold_of.get(q, 0)]
            p = model.predict_proba([live_features(q, idf)])[0]            # classes: bm25, mdpr, hybrid
            best = int(p.argmax())
            m = pack["methods"][best if p[best] - p[1] > t else 1]          # mDPR is the safe default
            picked[q] = m
            return search_by[m](q)

    one = {"bm25": sparse, "mdpr": dense, "hybrid": hybrid, "router": route, "router_nb": route}[a.method]

    def passes_for(min_s):
        t0 = time.perf_counter(); n = 0; p = 0
        while True:
            for q in queries:
                one(q); n += 1
            p += 1
            if time.perf_counter() - t0 >= min_s:
                return n, p

    one(queries[0])
    for q in queries: one(q)                      # warm-up pass (not measured)
    print("warm-up done")
    if a.method == "router_nb" and used.endswith("dev"):
        want = {t["title"]: part["choice"][str(q)] for q, t in topics.items()}
        wrong = [q for q in queries if picked[q] != want[q]]
        if wrong:
            sys.exit(f"STOP: {len(wrong)} live choices differ from results/ml/choices.csv")
        print("live choices equal the cross-validated choices for all", len(queries), "queries")

    if a.timing_dir:
        time.sleep(a.cooldown)
        ms = []
        for _ in range(3):
            for i, q in enumerate(queries):
                t0 = time.perf_counter(); one(q); ms.append((i, 1000 * (time.perf_counter() - t0)))
        peak = next(int(x.split()[1]) / 1024 for x in open("/proc/self/status") if x.startswith("VmHWM"))
        os.makedirs(a.timing_dir, exist_ok=True)
        with open(f"{a.timing_dir}/{a.method}.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow(["query_no", "ms", "peak_memory_mib"])
            w.writerows((i, round(t, 3), round(peak, 1)) for i, t in ms)
        print(f"timing saved, peak memory {peak:.0f} MiB"); sys.exit(0)

# ---------- cool-down, idle window, measured window ----------
print(f"cool-down {a.cooldown:.0f} s ..."); time.sleep(a.cooldown)
idle_tot, idle_t, _ = window(seconds=a.idle_seconds, name="idle")
if a.method == "idle":
    work_tot, work_t, n, p = idle_tot, idle_t, 0, 0
else:
    work_tot, work_t, (n, p) = window(work=lambda: passes_for(a.min_seconds), name="work")

pkg_i, pkg_w = idle_tot[events[0]][0], work_tot[events[0]][0]
if pkg_i is None or pkg_w is None:
    sys.exit(f"perf could not count {events[0]} (<not supported>?). Run scripts/07_perf_check.sh")
p_idle = pkg_i / idle_t
row = dict(
    time=stamp, tag=a.tag, method=a.method, rep=a.rep, split=a.split if a.method != "idle" else "",
    queries_done=n, passes=p, window_s=round(work_t, 3),
    idle_window_s=round(idle_t, 3), idle_pkg_j=joules(idle_tot, events[0]),
    idle_core_j=joules(idle_tot, events[1]) if len(events) > 1 else "",
    pkg_j=joules(work_tot, events[0]), core_j=joules(work_tot, events[1]) if len(events) > 1 else "",
    idle_power_w=round(p_idle, 4), avg_power_w=round(pkg_w / work_t, 4),
    net_pkg_j=round(pkg_w - p_idle * work_t, 4),
    net_j_per_query=round((pkg_w - p_idle * work_t) / n, 6) if n else "",
    latency_ms=round(1000 * work_t / n, 3) if n else "",
    perf_cmd=os.environ.get("PERF_CMD", "perf"))
new = not os.path.exists(a.out)
with open(a.out, "a", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(row))
    if new: w.writeheader()
    w.writerow(row)
print(row)
