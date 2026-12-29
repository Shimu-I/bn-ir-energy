"""Draw the methodology architecture diagram (one A4 portrait page) as SVG, PDF and PNG.

Usage: python scripts/15_method_diagram.py      (needs google-chrome and pdftoppm)
Output: paper/figures/methodology_architecture.{svg,pdf,png}
"""
import os, re, subprocess, tempfile
from xml.sax.saxutils import escape
from PIL import ImageFont

W, H = 1240, 1754                      # A4 portrait, 1 unit = 210/1240 mm
OUT = "paper/figures/methodology_architecture"
NAVY, BLUE, TEAL, PURPLE, INDIGO = "#172554", "#2563EB", "#0D9488", "#7C3AED", "#4F46E5"
AMBER, CORAL, GREEN, GREY, INK = "#B45309", "#C8553D", "#059669", "#F8FAFC", "#1E293B"
LINE = {AMBER: "#D97706", CORAL: "#E76F51"}      # outline colour; the darker tone is for text
PALE = {BLUE: "#EFF6FF", TEAL: "#F0FDFA", PURPLE: "#F5F3FF", INDIGO: "#EEF2FF", AMBER: "#FFFBEB",
        CORAL: "#FEF4F1", GREEN: "#ECFDF5", NAVY: "#EEF2F9"}
FS, LH = 15.5, 20.5                    # body text size and line height
FD = "/usr/share/fonts/truetype/liberation/LiberationSans-"
_f = {}
def width(t, size, bold=False):
    k = (size, bold)
    if k not in _f: _f[k] = ImageFont.truetype(FD + ("Bold" if bold else "Regular") + ".ttf", int(size * 10))
    return _f[k].getlength(t) / 10

S, problems = [], []
def rect(x, y, w, h, fill, stroke, sw=1.3, r=5, dash=""):
    S.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"'
             + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
def text(x, y, t, size=FS, fill=INK, bold=False, anchor="start", maxw=None):
    """**x** = bold. Records a problem when the text is wider than maxw."""
    parts = [p for p in re.split(r"(\*\*.+?\*\*)", t) if p]
    n = sum(width(p.strip("*"), size, bold or p.startswith("**")) for p in parts)
    if maxw and n > maxw: problems.append(f"{n - maxw:.0f} too wide: {t}")
    body = "".join(f'<tspan font-weight="700">{escape(p[2:-2])}</tspan>' if p.startswith("**") else escape(p) for p in parts)
    S.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"' + (' font-weight="700"' if bold else "") + f' xml:space="preserve">{body}</text>')
def arrow(pts, dash=False, color=NAVY, sw=1.9):
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    S.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" marker-end="url(#a{color[1:]})"' + (' stroke-dasharray="6 4"' if dash else "") + "/>")

def layer(n, title, y, h, tag="", tagc=NAVY):
    rect(X0, y, X1 - X0, h, GREY, "#94A3B8", 1.2, 7)
    if n:
        S.append(f'<circle cx="{X0 + 18}" cy="{y + 16}" r="10.5" fill="{NAVY}"/>')
        text(X0 + 18, y + 21, str(n), 14, "#FFFFFF", True, "middle")
    text(X0 + 36, y + 21.5, title, 16, NAVY, True)
    if tag:
        w = width(tag, 13, True) + 18
        rect(X1 - w - 10, y + 6, w, 20, "#FFFFFF", LINE.get(tagc, tagc), 1.2, 10)
        text(X1 - w / 2 - 10, y + 20.5, tag, 13, tagc, True, "middle")
def module(x, y, w, h, title, color, lines=(), cols=1, bullet=True, split=None):
    rect(x, y, w, h, PALE[color], LINE.get(color, color))
    text(x + 10, y + 19, title, 15.5, color, True, maxw=w - 16)
    rows = split or -(-len(lines) // cols)
    cw = (w - 14) / cols
    for i, t in enumerate(lines):
        cx, cy = x + 10 + (i // rows) * cw, y + 19 + LH * (i % rows + 1) + 1
        if bullet and not t.startswith("~"):
            S.append(f'<circle cx="{cx + 3}" cy="{cy - 5}" r="2" fill="{color}"/>')
            text(cx + 11, cy, t, maxw=cw - 13)
        else:
            text(cx + (11 if t.startswith("~") else 0), cy, t.lstrip("~"), maxw=cw - (13 if t.startswith("~") else 4))
def chip(x, y, w, t, color, h=27, solid=False):
    rect(x, y, w, h, color if solid else "#FFFFFF", color, 1.2, 4)
    text(x + w / 2, y + h / 2 + 5.4, t, FS, "#FFFFFF" if solid else INK, solid, "middle", maxw=w - 8)

X0, X1 = 58, W - 58                    # the lanes left and right of the layers carry long arrows
P, G = 12, 12                          # padding inside a layer, gap between modules
IN = X1 - X0 - 2 * P
def cols(ws):                          # split the inner width by weights
    k = (IN - G * (len(ws) - 1)) / sum(ws); out = []; x = X0 + P
    for w in ws: out.append((x, w * k)); x += w * k + G
    return out

text(W / 2, 36, "Research Methodology and Experimental Architecture", 20, NAVY, True, "middle")
y, GAP = 50, 26

# 1 data and environment
h1 = 33 + 21 + 4 * LH + 19; y1 = y
layer(1, "DATASET AND EXPERIMENTAL FOUNDATION", y, h1)
(a, wa), (b, wb) = cols([1, 1.12])
module(a, y + 33, wa, h1 - 43, "Bengali MIRACL dataset", BLUE, ["**297,265** passages from **63,762** articles", "**411** development queries: all final results",
       "**4,206** relevance judgments", "**1,631** training queries: script and timing tests only"])
module(b, y + 33, wb, h1 - 43, "Hardware and environment (one laptop)", NAVY, ["AMD Ryzen 5 7430U, **16 GB** RAM, Ubuntu 24.04", "Charger connected, Balanced power mode",
       "Other applications closed, Wi-Fi on", "Energy counter test (30 s): idle **47.35 J**, load **210.22 J**"])
y += h1 + GAP

# 2 offline preparation
c3 = cols([1, 1, 1]); mid = [x + w / 2 for x, w in c3]
h2 = 33 + 27 + 16 + 21 + 3 * LH + 19; y2 = y
layer(2, "DATA PREPARATION AND INDEX CONSTRUCTION", y, h2, "OFFLINE: done once", BLUE)
chip(X0 + P, y + 33, IN, "Shared passage preparation: dataset counts validated, original passage and query IDs preserved", BLUE)
m2 = y + 33 + 27 + 16
for i, (t, c, l) in enumerate([("Sparse index: BM25", TEAL, ["Bengali text analysis", "Inverted index construction", "Output: **BM25 index**"]),
                               ("Hybrid preparation", INDIGO, ["Reuses the BM25 index", "Reuses the FAISS index", "No new index is built"]),
                               ("Dense index: mDPR", PURPLE, ["mDPR model fine-tuned on Bengali", "**768**-dimensional vectors, Kaggle GPU", "Output: **exact FAISS index**"])]):
    module(c3[i][0], m2, c3[i][1], h2 - (m2 - y) - 10, t, c, l)
    if i != 1: arrow([(mid[i], y + 60), (mid[i], m2 - 1)])
my = m2 + 48
arrow([(c3[0][0] + c3[0][1], my), (c3[1][0] - 1, my)]); arrow([(c3[2][0], my), (c3[1][0] + c3[1][1] + 1, my)])
arrow([(W / 2, y1 + h1), (W / 2, y - 1)])
y += h2 + GAP

# 3 online retrieval
ch, cg = 27, 13
h3 = 33 + 27 + 16 + 26 + 4 * ch + 3 * cg + 20; y3 = y
layer(3, "THREE PARALLEL RETRIEVAL ARCHITECTURES", y, h3, "ONLINE: every query", GREEN)
qy = y + 33
chip(X0 + P, qy, IN, "Bengali query (one at a time)", NAVY, solid=True)
m3 = qy + 27 + 16; hm = h3 - (m3 - y) - 10
row = [m3 + 26 + i * (ch + cg) for i in range(4)]
gut = 24                                # room beside the hybrid for the converging arrows
b3 = [(c3[0][0], c3[0][1] - gut / 2), (c3[1][0] + gut / 2 - 6, c3[1][1] - gut + 12), (c3[2][0] + gut / 2, c3[2][1] - gut / 2)]
for (x, w), t, c, st in [(b3[0], "BM25 sparse retrieval", TEAL, ["Query term analysis", "Inverted index lookup", "BM25 scoring", "Ranked list: Top 1,000"]),
                         (b3[2], "mDPR dense retrieval", PURPLE, ["Query encoder", "768-dimensional query vector", "FAISS similarity search", "Ranked list: Top 1,000"])]:
    module(x, m3, w, hm, t, c)
    for i, s in enumerate(st):
        chip(x + 12, row[i], w - 24, s, c, solid=i == 3)
        if i: arrow([(x + w / 2, row[i - 1] + ch), (x + w / 2, row[i] - 1)], color=c)
    arrow([(x + w / 2, qy + 27), (x + w / 2, m3 - 1)])
x, w = b3[1]
module(x, m3, w, hm, "Hybrid retrieval", INDIGO); arrow([(x + w / 2, qy + 27), (x + w / 2, m3 - 1)])
chip(x + 12, row[0], w - 24, "Runs both searches in turn", INDIGO)
hw = (w - 24 - 12) / 2
chip(x + 12, row[1], hw, "BM25 ranked list", TEAL); chip(x + 24 + hw, row[1], hw, "mDPR ranked list", PURPLE)
chip(x + 12, row[2], w - 24, "Reciprocal Rank Fusion (RRF), k = 60", INDIGO); chip(x + 12, row[3], w - 24, "Fused list: Top 1,000", INDIGO, solid=True)
for cx, c in ((x + 12 + hw / 2, TEAL), (x + 24 + hw * 1.5, PURPLE)):
    arrow([(cx, row[0] + ch), (cx, row[1] - 1)], color=INDIGO); arrow([(cx, row[1] + ch), (cx, row[2] - 1)], color=c)
arrow([(x + w / 2, row[2] + ch), (x + w / 2, row[3] - 1)], color=INDIGO)
gl = (b3[0][0] + b3[0][1] + x) / 2; gr = (x + w + b3[2][0]) / 2
arrow([(b3[0][0] + b3[0][1] - 12, row[3] + ch / 2), (gl, row[3] + ch / 2), (gl, row[1] + ch / 2), (x + 11, row[1] + ch / 2)], color=TEAL)
arrow([(b3[2][0] + 12, row[3] + ch / 2), (gr, row[3] + ch / 2), (gr, row[1] + ch / 2), (x + w - 11, row[1] + ch / 2)], color=PURPLE)
arrow([(mid[0], y2 + h2), (mid[0], y - 1)]); arrow([(mid[2], y2 + h2), (mid[2], y - 1)])
y += h3 + GAP

# 4 validation
h4 = 33 + 21 + 3 * LH + 19; y4 = y
layer(4, "SYSTEM VALIDATION AND FAIR EXPERIMENTAL CONTROL", y, h4)
c4 = cols([1.12, 1.0, 1.0, 1.0]); g = [("System validation", ["BM25 nDCG@10: ours **0.508**", "~published **0.508**", "Rebuilt index: same results"]),
      ("Thread standardization", ["First session: mDPR **12**,", "~hybrid and router **6**", "Now **6** for all methods"]),
      ("Timing test before repeat", ["mDPR and router programs", "Difference **3.6%**", "Allowed: at most **5%**"]),
      ("Final experiment", ["All **40** runs repeated:", "~(3 methods + router) × 10", "Only these are reported"])]
for (x, w), (t, l) in zip(c4, g): module(x, y + 33, w, h4 - 43, t, CORAL, l)
for i in (1, 2): arrow([(c4[i][0] + c4[i][1], y + 33 + (h4 - 43) / 2), (c4[i + 1][0] - 1, y + 33 + (h4 - 43) / 2)], color="#E76F51")
arrow([(W / 2, y3 + h3), (W / 2, y - 1)], True)
y += h4 + GAP

# 5 measurement
h5 = 33 + 21 + 4 * LH + 2 * 27 + 24; y5 = y
layer(5, "ENERGY AND PERFORMANCE MEASUREMENT (Linux perf, processor package)", y, h5)
c5 = cols([0.92, 2.1, 0.78]); mh = h5 - 43
module(*[c5[0][0], y + 33, c5[0][1], mh], "A. Indexing energy (offline)", AMBER, ["BM25 index build: **5** runs", "FAISS index build: **5** runs", "Passage encoding: estimated", "~from **5,000** random", "~passages, **5** runs"])
x, w = c5[1]
module(x, y + 33, w, mh, "B. Query-time energy (online)", AMBER, ["1. Load model and indexes (not counted)", "2. One warm-up pass (not counted)", "3. Cool-down: **60 s**", "4. Read idle energy: **30 s**",
       "5. Run all **411** queries, one at a time", "6. Whole passes, at least **30 s** per run", "7. Subtract idle energy", "8. Repeat **10** times, random order"], 2, False)
ey = y + 33 + 19 + 4 * LH + 10
chip(x + 10, ey, w - 20, "Net energy = measured energy − idle power × time", AMBER, 25); chip(x + 10, ey + 29, w - 20, "Energy per query = net energy ÷ number of queries processed", AMBER, 25)
module(c5[2][0], y + 33, c5[2][1], mh, "C. Performance", AMBER, ["Latency per query", "Peak memory", "~", "~**Separate timing run**,", "~not mixed with the", "~energy runs"])
arrow([(W / 2, y4 + h4), (W / 2, y - 1)], True)
y += h5 + GAP

# 6 analysis
h6 = 33 + 21 + 5 * LH + 19; y6 = y
layer(6, "RETRIEVAL QUALITY AND ENERGY–EFFECTIVENESS ANALYSIS", y, h6)
c6 = cols([1, 1.12])
module(c6[0][0], y + 33, c6[0][1], h6 - 43, "A. Retrieval effectiveness", GREEN, ["Primary: **nDCG@10**, **Recall@100**", "Supporting: **MRR@10**", "Additional: MAP, Precision@10, Recall@10,", "~Recall@1000, nDCG@100", "RRF sensitivity: k from **10** to **200**"])
module(c6[1][0], y + 33, c6[1][1], h6 - 43, "B. Energy–effectiveness analysis", AMBER, ["Extra energy per quality gain; dominated methods", "Energy–Delay Product (EDP)", "Quality: **Wilcoxon** signed-rank test", "Energy and latency: **Mann–Whitney** test", "**Holm** correction for multiple comparisons"])
arrow([(c6[0][0] + c6[0][1], y + 33 + (h6 - 43) / 2), (c6[1][0] - 1, y + 33 + (h6 - 43) / 2)], True)
arrow([(c6[1][0] + c6[1][1] / 2, y5 + h5), (c6[1][0] + c6[1][1] / 2, y + 32)], True)
ly = y3 + h3 / 2
arrow([(X0, ly), (X0 - 24, ly), (X0 - 24, y + 33 + 40), (c6[0][0] - 1, y + 33 + 40)])
S.append(f'<text transform="translate({X0 - 31} {(ly + y6) / 2}) rotate(-90)" font-size="13.5" fill="{NAVY}" text-anchor="middle">Ranked lists for quality evaluation</text>')
y += h6 + GAP + 4

# 7 router
h7 = 33 + 21 + 7 * LH + 19; y7 = y
layer(7, "MACHINE-LEARNING QUERY ROUTER: extension, selects an existing method", y, h7, "Not a fourth retrieval method", INDIGO)
c7 = cols([1.12, 0.86, 1.1, 1.12]); mh = h7 - 43
ha = (mh - 8) / 2
module(c7[0][0], y + 33, c7[0][1], ha, "A. Query features: 12", NAVY, ["**7** from the query text", "**5** from word rarity"])
module(c7[0][0], y + 33 + ha + 8, c7[0][1], ha, "B. Training labels", NAVY, ["Best method for each query", "Tie: lower-energy method"])
module(c7[1][0], y + 33, c7[1][1], mh, "C. Seven classifiers", NAVY, ["Naive Bayes", "Logistic Regression", "K-Nearest Neighbours", "Support Vector Machine", "Random Forest", "Gradient Boosting", "Neural Network"])
module(c7[2][0], y + 33, c7[2][1], mh, "D. Router validation", NAVY, ["Nested cross-validation:", "~**5** folds × **5** repeats", "nDCG@10 loss limit **0.02**", "~(95% interval, vs mDPR)", "Must beat a random mix", "Label shuffling to detect", "~data leakage"])
module(c7[3][0], y + 33, c7[3][1], mh, "E. Final router", INDIGO, ["**Naive Bayes** selected", "Lowest estimated energy", "~among accepted routers", "Real energy: **10** runs, same", "~procedure as layer 5"])
chip(c7[3][0] + 10, y + 33 + mh - 36, c7[3][1] - 20, "BM25, mDPR or Hybrid", INDIGO, solid=True)
for i in (1, 2): arrow([(c7[i][0] + c7[i][1], y + 33 + mh / 2), (c7[i + 1][0] - 1, y + 33 + mh / 2)])
for q in (y + 33 + ha / 2, y + 33 + ha * 1.5 + 8): arrow([(c7[0][0] + c7[0][1], q), (c7[1][0] - 1, q)])
fx = c7[0][0] + c7[0][1] / 2
arrow([(fx, y6 + h6), (fx, y + 0 - 1)], True, "#059669")
text(fx + 12, y - 8, "Feedback: baseline results per query", 13.5, GREEN, True)
ry = y + 33 + mh - 22.5
arrow([(c7[3][0] + c7[3][1] - 10, ry), (X1 + 24, ry), (X1 + 24, qy + 13.5), (X0 + P + IN + 1, qy + 13.5)], color=INDIGO, sw=2.2)
S.append(f'<text transform="translate({X1 + 40} {(ry + qy) / 2}) rotate(-90)" font-size="13.5" fill="{INDIGO}" font-weight="700" text-anchor="middle">Routed query goes to the one selected method</text>')
y += h7 + GAP

# output
h8 = 33 + 3 * LH + 10; y8 = y
rect(X0, y, X1 - X0, h8, NAVY, GREEN, 2.4, 7)
text(W / 2, y + 23, "COMPARATIVE FINDINGS AND RESEARCH QUESTIONS", 16, "#FFFFFF", True, "middle")
items = ["BM25, mDPR, Hybrid and Query Router", "Retrieval effectiveness", "Energy consumption", "Energy–effectiveness trade-offs", "Statistical findings", "Comparison with previous research", "Research limitations", "**Answers to RQ1–RQ5**"]
for i, (x, w) in enumerate(cols([1.2, 1.05, 0.9])):
    for j, t in enumerate(items[i * 3:i * 3 + 3]):
        S.append(f'<circle cx="{x + 13}" cy="{y + 33 + LH * (j + 1) - 9}" r="2.3" fill="#6EE7B7"/>'); text(x + 22, y + 33 + LH * (j + 1) - 4, t, FS, "#FFFFFF", maxw=w - 24)
arrow([(W / 2, y7 + h7), (W / 2, y - 1)])
arrow([(X0, y6 + h6 - 24), (X0 - 24, y6 + h6 - 24), (X0 - 24, y + h8 / 2), (X0 - 2, y + h8 / 2)], True)
S.append(f'<text transform="translate({X0 - 31} {(y6 + h6 + y8) / 2}) rotate(-90)" font-size="13.5" fill="{NAVY}" text-anchor="middle">Main comparison results</text>')
y += h8 + 22

# legend
x = X0 + 150
arrow([(x, y), (x + 44, y)]); text(x + 54, y + 5, "Data flow", 14); x += 170
arrow([(x, y), (x + 44, y)], True); text(x + 54, y + 5, "Measurement or analysis", 14); x += 265
arrow([(x, y), (x + 44, y)], True, "#059669"); text(x + 54, y + 5, "Feedback to router training", 14); x += 285
arrow([(x, y), (x + 44, y)], color=INDIGO, sw=2.2); text(x + 54, y + 5, "Routed query", 14)
print(f"bottom of the drawing: {y + 12:.0f} of {H}")

used = {NAVY, TEAL, PURPLE, INDIGO, "#E76F51", "#059669"}
defs = "".join(f'<marker id="a{c[1:]}" markerUnits="userSpaceOnUse" markerWidth="11" markerHeight="10" refX="9.5" refY="5" orient="auto"><path d="M0 0.6 L10 5 L0 9.4 z" fill="{c}"/></marker>' for c in sorted(used))
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 {W} {H}" font-family="Liberation Sans, Arial, Helvetica, sans-serif">'
       f'<defs>{defs}</defs><rect width="{W}" height="{H}" fill="#FFFFFF"/>' + "\n".join(S) + "</svg>")
open(OUT + ".svg", "w", encoding="utf-8").write(svg)
with tempfile.TemporaryDirectory() as d:
    page = os.path.join(d, "p.html")
    open(page, "w", encoding="utf-8").write('<meta charset="utf-8"><style>@page{size:210mm 297mm;margin:0}html,body{margin:0}svg{display:block;width:210mm;height:296.8mm}</style>' + svg)
    subprocess.run(["google-chrome", "--headless", "--disable-gpu", f"--user-data-dir={d}/u", "--no-pdf-header-footer", f"--print-to-pdf={os.path.abspath(OUT)}.pdf", "file://" + page], check=True, capture_output=True)
subprocess.run(["pdftoppm", "-r", "300", "-png", "-singlefile", OUT + ".pdf", OUT], check=True)
print("text problems:", problems or "none")
