"""Step 8: measure the energy of ONE build stage with perf. One process = one run.

  bm25    build the BM25 index from the passages (Pyserini, Bengali analyzer)
  encode  encode 1,000 random passages with mDPR on this laptop (a different 1,000 in each repetition)
  faiss   build the exact FAISS index from the ready vectors and save it to disk

Loading (Python, Java start, model, vectors) is not measured. Then: cool-down -> idle window ->
measured window of at least 30 s (whole builds, repeated if one build is shorter).
The builds are written to a work folder on the Linux disk (~/.cache/bn-ir-energy-build), because
the project folder is on an NTFS disk whose driver uses extra processor time.

Usage:  PERF_CMD="sudo perf" python scripts/08_build_measure.py --stage bm25 --rep 1
        python scripts/08_build_measure.py --stage encode --no-perf --passages 64   # test, time only
"""
import argparse, atexit, csv, datetime, json, os, random, shutil, sys, time
sys.path.insert(0, os.path.dirname(__file__))
import perf_tools as pt

ap = argparse.ArgumentParser()
ap.add_argument("--stage", required=True, choices=["bm25", "encode", "faiss"])
ap.add_argument("--rep", type=int, default=1)
ap.add_argument("--passages", type=int, default=1000, help="encode: passages per repetition")
ap.add_argument("--batch", type=int, default=32)
ap.add_argument("--min-seconds", type=float, default=30)
ap.add_argument("--idle-seconds", type=float, default=30)
ap.add_argument("--cooldown", type=float, default=60)
ap.add_argument("--tag", default="build")
ap.add_argument("--no-perf", action="store_true", help="test the script: time only, nothing is saved in results/")
ap.add_argument("--keep", default="", help="copy the last built index here (used to check a build)")
a = ap.parse_args()

N_ALL, SEED = 297265, 42
# one BM25 build takes about 30 s, so without this some runs would do 1 build and others 2
MIN_BUILDS = 2 if a.stage == "bm25" and not a.no_perf else 1
CORPUS = "data/corpus_bn"
WORK = os.path.expanduser(f"~/.cache/bn-ir-energy-build/{os.getpid()}")   # own folder, removed at the end
RAW, OUT = "results/perf/raw", "results/perf/build_runs.csv"
stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
if a.stage != "faiss" and not os.path.exists(f"{CORPUS}/docs.jsonl"):
    sys.exit("run scripts/08_prepare_corpus.py first")


def sync(path):
    """Make sure the files are really on disk before the window ends."""
    for p in ([os.path.join(path, f) for f in os.listdir(path)] if os.path.isdir(path) else [path]):
        fd = os.open(p, os.O_RDONLY); os.fsync(fd); os.close(fd)


def size(path):
    if os.path.isdir(path):
        return sum(os.path.getsize(os.path.join(path, f)) for f in os.listdir(path))
    return os.path.getsize(path)


# ---------- load (not measured). Each stage gives work(n) -> path of what it wrote ----------
os.makedirs(WORK)
atexit.register(shutil.rmtree, WORK, ignore_errors=True)
if a.stage == "bm25":
    import pyserini.index.lucene  # noqa: F401  must come first: starts Java with the Anserini classes
    from jnius import autoclass
    Indexer = autoclass("io.anserini.index.IndexCollection")
    units = N_ALL

    def work(n):
        out = f"{WORK}/bm25_{n}"
        # same options as the ready-made index (positions, document vectors, raw text). One input file = one thread.
        Indexer.main(["-collection", "MrTyDiCollection", "-input", CORPUS, "-index", out,
                      "-generator", "DefaultLuceneDocumentGenerator", "-threads", "1", "-language", "bn",
                      "-storePositions", "-storeDocvectors", "-storeRaw"])
        sync(out)
        return out

elif a.stage == "encode":
    import numpy as np, torch
    from transformers import AutoModel, AutoTokenizer
    torch.set_grad_enabled(False)
    M = "castorini/mdpr-tied-pft-msmarco-ft-miracl-bn"
    tok = AutoTokenizer.from_pretrained(M); model = AutoModel.from_pretrained(M).eval()
    order = random.Random(SEED).sample(range(N_ALL), N_ALL)      # fixed random order; repetitions never overlap
    pick = set(order[(a.rep - 1) * a.passages: a.rep * a.passages])
    with open(f"{CORPUS}/docs.jsonl", encoding="utf-8") as f:
        docs = [json.loads(line) for i, line in enumerate(f) if i in pick]
    assert len(docs) == a.passages
    docs.sort(key=lambda d: len(d["text"]))                      # similar lengths together, as on Kaggle
    units = a.passages

    def encode(part):                                            # cls pooling, title + text, 256 tokens (Step 3)
        enc = tok([d["title"] for d in part], [d["text"] for d in part],
                  padding=True, truncation=True, max_length=256, return_tensors="pt")
        return model(**enc).last_hidden_state[:, 0].numpy()

    encode(docs[:a.batch])                                       # warm-up (not measured)

    def work(n):
        out = f"{WORK}/vec_{n}.npy"
        np.save(out, np.vstack([encode(docs[i:i + a.batch]) for i in range(0, len(docs), a.batch)]).astype("float32"))
        sync(out)
        return out

else:
    import glob
    import faiss, numpy as np
    vecs = np.vstack([np.load(f) for f in sorted(glob.glob("data/vectors/vec_*.npy"))]).astype("float32")
    assert vecs.shape == (N_ALL, 768)
    units = N_ALL

    def work(n):
        out = f"{WORK}/flat.faiss"                               # same file each time, to save disk space
        ix = faiss.IndexFlatIP(vecs.shape[1]); ix.add(vecs)
        faiss.write_index(ix, out)
        sync(out)
        return out


def window(fn, name):
    if a.no_perf:
        t0 = time.perf_counter(); r = fn(); return (0.0, 0.0), time.perf_counter() - t0, r
    s = pt.PerfSession(pt.ENERGY_EVENTS, f"{RAW}/{stamp}_{a.tag}-{a.stage}_{a.rep}_{name}.csv"); s.start()
    s.enable(); t0 = time.perf_counter()
    r = fn()
    t1 = time.perf_counter(); s.disable()
    tot = s.finish()
    j = tuple(tot.get(e, (None,))[0] for e in pt.ENERGY_EVENTS)
    if j[0] is None:
        sys.exit("perf could not count the package energy")
    return j, t1 - t0, r


def builds():
    t0, n = time.perf_counter(), 0
    while True:
        last = work(n); n += 1
        if n >= MIN_BUILDS and time.perf_counter() - t0 >= a.min_seconds:
            return n, last


if not a.no_perf:
    os.makedirs(RAW, exist_ok=True)
print(f"loaded; cool-down {a.cooldown:.0f} s", flush=True)
time.sleep(a.cooldown)
(ip, ic), it, _ = window(lambda: time.sleep(a.idle_seconds), "idle")
(wp, wc), wt, (n, last) = window(builds, "work")
p_idle = ip / it
net = wp - p_idle * wt
row = dict(time=stamp, tag=a.tag, stage=a.stage, rep=a.rep, builds=n, units_per_build=units,
           window_s=round(wt, 3), idle_window_s=round(it, 3), idle_pkg_j=round(ip, 4), pkg_j=round(wp, 4),
           core_j="" if wc is None else round(wc, 4), idle_power_w=round(p_idle, 4),
           avg_power_w=round(wp / wt, 4), net_pkg_j=round(net, 4), seconds_per_build=round(wt / n, 3),
           net_j_per_build=round(net / n, 4), net_j_per_passage=round(net / n / units, 8), bytes_written=size(last))
print(row)
if a.keep:
    (shutil.copytree if os.path.isdir(last) else shutil.copy)(last, a.keep)
if not a.no_perf:
    new = not os.path.exists(OUT)
    with open(OUT, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(row))
        if new:
            w.writeheader()
        w.writerow(row)
