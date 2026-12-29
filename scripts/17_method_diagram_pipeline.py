"""Draw the pipeline-style methodology diagram with icons (all work of the study) as SVG, PDF and PNG.

Usage: python scripts/17_method_diagram_pipeline.py      (needs google-chrome, pdftoppm and a Bengali font)
Output: paper/figures/methodology_pipeline.{svg,pdf,png}
"""
import math, os, subprocess, tempfile
from PIL import ImageFont
W, H = 1200, 1150
OUT = "paper/figures/methodology_pipeline"
INK, BLUE, TEAL, PURPLE, INDIGO, AMBER, GREEN, GREY = "#1F2937", "#2563EB", "#0D9488", "#7C3AED", "#4F46E5", "#D97706", "#059669", "#6B7280"
S, bad = [], []
add = S.append
F = "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf"
def tw(t, z, b): return ImageFont.truetype(F % ("Bold" if b else "Regular"), 100).getlength(t) * z / 100
def text(x, y, t, z=20, c=INK, b=False, a="middle", mw=None):
    if mw and tw(t, z, b) > mw: bad.append(f"{t}: {tw(t, z, b):.0f} > {mw}")
    add(f'<text x="{x}" y="{y}" font-size="{z}" fill="{c}" text-anchor="{a}"{" font-weight=" + chr(34) + "700" + chr(34) if b else ""}>{t}</text>')
def rect(x, y, w, h, f="#fff", s="none", sw=2, r=8, dash=""): add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{s}" stroke-width="{sw}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
def line(x1, y1, x2, y2, c=INK, sw=2.5, dash=""): add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{sw}" stroke-linecap="round"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
def dot(x, y, r, f, s="none", sw=2): add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{s}" stroke-width="{sw}"/>')
def path(d, f="none", s=INK, sw=2.5): add(f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>')
def arrow(p, c=INK, dash=False, sw=3): add(f'<path d="M{" L".join(f"{x} {y}" for x, y in p)}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linejoin="round" marker-end="url(#m{c[1:]})"' + (' stroke-dasharray="8 6"' if dash else "") + "/>")
def phase(x, y, w, h, fill, n, t, c):
    rect(x, y, w, h, fill, "none", 0, 20); k = tw(t, 24, True) + 38; x0 = x + (w - k) / 2
    dot(x0 + 13, y + 24, 13, "#fff", c, 2.5); text(x0 + 13, y + 30.5, str(n), 18, c, True); text(x0 + 36, y + 32, t, 24, c, True, "start")
def group(x, y, w, h, c): rect(x, y, w, h, "#fff", c, 2.2, 10, "8 5")
def box(x, y, w, h, t, c, solid=True, z=20): rect(x, y, w, h, c if solid else "#fff", c, 2, 7); text(x + w / 2, y + h / 2 + z * .35, t, z, "#fff" if solid else INK, solid, mw=w - 6)
def cyl(x, y, w, h, f, c):
    e = w * .2; path(f"M{x} {y + e} V{y + h - e} A{w / 2} {e} 0 0 0 {x + w} {y + h - e} V{y + e}", f, c, 3); add(f'<ellipse cx="{x + w / 2}" cy="{y + e}" rx="{w / 2}" ry="{e}" fill="{f}" stroke="{c}" stroke-width="3"/>')
    for k in (1, 2): yy = y + e + k * (h - 2 * e) / 3; path(f"M{x} {yy} A{w / 2} {e} 0 0 0 {x + w} {yy}", "none", c, 2.5)
def page(x, y, w, h, c, n=4):
    path(f"M{x} {y} H{x + w - 14} L{x + w} {y + 14} V{y + h} H{x} Z", "#fff", c, 2.5); path(f"M{x + w - 14} {y} V{y + 14} H{x + w}", "#E5E7EB", c, 2)
    for i in range(n): line(x + 9, y + 22 + i * (h - 30) / max(1, n - 1), x + w - (10 if i % 2 else 18), y + 22 + i * (h - 30) / max(1, n - 1), c, 2.5)
def note(x, y, w, h, t, c=BLUE):              # a query card with Bengali text
    path(f"M{x} {y} H{x + w - 14} L{x + w} {y + 14} V{y + h} H{x} Z", "#fff", c, 2.5); path(f"M{x + w - 14} {y} V{y + 14} H{x + w}", "#DBEAFE", c, 2)
    add(f'<text x="{x + w / 2}" y="{y + h / 2 + 9}" font-size="23" fill="{c}" text-anchor="middle" font-family="Noto Sans Bengali, Noto Serif Bengali, sans-serif" font-weight="700">{t}</text>')
def ranked(x, y, cs, w=56, gap=13, th=8):
    for i, c in enumerate(cs): rect(x, y + i * gap, w * (1 - .13 * i), th, c, r=4)
def vec(x, y, cell, ops, c, vert=True):
    for i, o in enumerate(ops): add(f'<rect x="{x + (0 if vert else i * cell)}" y="{y + (i * cell if vert else 0)}" width="{cell}" height="{cell}" fill="{c}" fill-opacity="{o}" stroke="#fff" stroke-width="1.5"/>')
def trap(x, y, w, h, t, c):                   # encoder
    path(f"M{x} {y} L{x + w} {y + h * .2} V{y + h * .8} L{x} {y + h} Z", "#DDD6FE", c, 2.5); text(x + w / 2, y + h / 2 + 7, t, 19, c, True)
def tick(x, y, c=GREEN): path(f"M{x} {y} l6 7 l11 -15", "none", c, 4)

# Offline | Online
text(300, 32, "Offline (done once)", 23, GREY, True); text(906, 32, "Online (every query)", 23, GREY, True)
line(616, 14, 616, 440, GREY, 2.5, "7 7")

# 1 data
phase(16, 50, 170, 382, "#E8F0FE", 1, "Data", BLUE)
cyl(66, 98, 70, 74, "#BFDBFE", BLUE); text(101, 196, "MIRACL", 20, INK, True); text(101, 219, "Bengali", 20)
page(74, 238, 54, 62, BLUE); text(101, 324, "297,265 passages", 18.5, mw=166)
note(56, 340, 90, 46, "প্রশ্ন"); text(101, 412, "411 queries", 19)

# 2 indexing
phase(202, 50, 396, 382, "#FFF4E5", 2, "Index building", "#B45309")
group(214, 94, 372, 146, TEAL); group(214, 254, 372, 166, PURPLE)
box(226, 142, 122, 50, "Text analyzer", TEAL, z=18)
arrow([(348, 167), (384, 167)], TEAL)
for i, n in enumerate((3, 2, 4)):              # inverted index: word -> passages
    yy = 122 + i * 31; rect(390, yy, 54, 24, "#99F6E4", TEAL, 2, 4); line(398, yy + 12, 434, yy + 12, TEAL, 4); line(444, yy + 12, 456, yy + 12, TEAL, 2)
    for k in range(n): rect(456 + k * 29, yy, 25, 24, "#fff", TEAL, 2, 3)
text(480, 230, "Inverted index", 19, TEAL, True); text(287, 122, "Sparse", 19, TEAL, True)
trap(232, 292, 86, 84, "mDPR", PURPLE); text(275, 404, "Kaggle GPU", 18)
arrow([(320, 334), (350, 334)], PURPLE)
for r in range(4): vec(358, 298 + r * 19, 19, [(1, .4, .7, .25), (.3, .8, .5, .95), (.6, .2, .9, .45), (.85, .55, .3, .7)][r], PURPLE, False)
text(396, 404, "768-d vectors", 18); arrow([(440, 334), (474, 334)], PURPLE)
cyl(484, 292, 74, 80, "#DDD6FE", PURPLE); text(522, 404, "FAISS index", 18, PURPLE, True); text(250, 282, "Dense", 19, PURPLE, True)
arrow([(136, 262), (194, 262), (194, 167), (222, 167)]); arrow([(194, 262), (194, 334), (228, 334)])

# 3 retrieval
phase(634, 50, 550, 382, "#EEF2FF", 3, "Three retrieval methods", INDIGO)
note(646, 226, 84, 48, "প্রশ্ন"); text(690, 298, "411", 19); text(690, 320, "queries", 19)
group(762, 110, 268, 100, TEAL); group(762, 254, 268, 166, PURPLE)
text(960, 134, "BM25", 21, TEAL, True); box(774, 140, 130, 42, "Word match", TEAL, z=18); arrow([(904, 161), (944, 161)], TEAL); ranked(952, 139, [TEAL] * 4)
text(896, 282, "mDPR", 21, PURPLE, True); trap(769, 296, 74, 78, "", PURPLE); text(805, 341, "Encoder", 17, PURPLE, True); vec(849, 303, 16, (1, .4, .75, .25), PURPLE)
box(874, 312, 62, 46, "FAISS", PURPLE, z=18); arrow([(936, 335), (950, 335)], PURPLE); ranked(956, 312, [PURPLE] * 4)
text(982, 384, "Top 1,000", 17); text(982, 204, "Top 1,000", 17)
arrow([(730, 240), (746, 240), (746, 161), (770, 161)]); arrow([(746, 240), (746, 335), (766, 335)])
group(1046, 134, 126, 246, INDIGO); text(1109, 160, "Hybrid", 21, INDIGO, True)
dot(1109, 200, 23, INDIGO); text(1109, 206, "RRF", 18, "#fff", True); arrow([(1109, 223), (1109, 252)], INDIGO)
ranked(1076, 262, [PURPLE, TEAL, PURPLE, TEAL, PURPLE], 66); text(1109, 348, "Top 1,000", 17); text(1109, 371, "k = 60", 17)
arrow([(1012, 161), (1038, 161), (1038, 194), (1083, 194)], TEAL); arrow([(1016, 335), (1038, 335), (1038, 208), (1083, 208)], PURPLE)
arrow([(586, 157), (608, 157), (608, 98), (839, 98), (839, 137)], TEAL, True); arrow([(558, 350), (606, 350), (606, 412), (905, 412), (905, 361)], PURPLE, True)

# 4 fair measurement
phase(16, 484, 700, 282, "#FFF7D6", 4, "Fair energy measurement", "#92400E")
rect(44, 540, 90, 58, "#fff", INK, 4, 6); path("M28 608 H150 L142 617 H36 Z", INK, INK, 1); path("M94 546 l-17 25 h13 l-5 20 l19 -27 h-13 z", AMBER, AMBER, 1)
text(89, 642, "1 laptop", 19); text(89, 665, "Linux perf", 19)
group(168, 528, 534, 144, AMBER)
for i, (t, u) in enumerate((("Warm-up", "1 pass"), ("Cool-down", "60 s"), ("Idle power", "30 s"), ("411 queries", "at least 30 s"))):
    x = 180 + i * 130; c = AMBER if i == 3 else "#FDE68A"
    path(f"M{x} 546 H{x + 106} L{x + 122} 570 L{x + 106} 594 H{x} L{x + 14} 570 Z", c, "#B45309", 2); text(x + 63, 576, t, 17, "#fff" if i == 3 else INK, True, mw=100); text(x + 60, 618, u, 18)
text(435, 656, "Repeat 10 times, random order (index builds: 5 times)", 19, "#92400E", True, mw=526)
for i, (t, x) in enumerate((("BM25 = published score", 34), ("6 threads for all", 292), ("same timing", 480), ("40 runs", 624))):
    tick(x, 702); text(x + 24, 708, t, 18.5, a="start")
text(366, 746, "net energy per query = (measured − idle) ÷ queries", 19, INK, mw=680)

# 5 evaluation
phase(740, 484, 444, 282, "#E7F8F0", 5, "Evaluation", GREEN)
group(752, 528, 206, 136, GREEN); group(970, 528, 202, 136, AMBER)
for i, g in enumerate((1, 1, 0, 1)):
    rect(766, 544 + i * 17, 42 - i * 5, 9, GREEN if g else "#A7D8C5", r=4)
    if g: tick(814, 548 + i * 17)
text(896, 562, "Quality", 21, GREEN, True); text(896, 588, "nDCG@10", 18); text(855, 630, "Recall@100", 18); text(855, 653, "+ 6 more measures", 18)
cx, cy = 1012, 588
for k, c in enumerate(("#FDE68A", "#FBBF24", AMBER)):
    a, b = math.pi * (1 - k / 3), math.pi * (1 - (k + 1) / 3); path(f"M{cx + 25 * math.cos(a):.1f} {cy - 25 * math.sin(a):.1f} A25 25 0 0 1 {cx + 25 * math.cos(b):.1f} {cy - 25 * math.sin(b):.1f}", "none", c, 9)
line(cx, cy, cx + 14, cy - 14, INK, 4); dot(cx, cy, 5, INK)
text(1106, 562, "Cost", 21, "#B45309", True); text(1106, 588, "energy", 18); text(1071, 630, "time, memory", 18); text(1071, 653, "index size", 18)
rect(752, 676, 420, 78, "#fff", GREEN, 2, 10); text(962, 706, "Statistical tests", 20, GREEN, True); text(962, 736, "Wilcoxon · Mann–Whitney · Holm", 19, mw=410)

# 6 router
phase(16, 812, 846, 314, "#F3E8FF", 6, "Query router (machine learning)", PURPLE)
note(32, 928, 84, 48, "প্রশ্ন"); text(74, 1000, "query", 19); arrow([(116, 952), (142, 952)])
for i in range(12): rect(150 + (i % 3) * 25, 902 + (i // 3) * 25, 22, 22, "#93C5FD" if i < 7 else "#FCD34D", "#fff", 1, 4)
text(187, 1028, "12 features", 19, INK, True); text(187, 1052, "7 text", 18, BLUE); text(187, 1074, "5 rare-word", 18, "#B45309"); arrow([(228, 952), (252, 952)])
group(258, 866, 262, 172, PURPLE)
for i, t in enumerate(("Naive Bayes", "Logistic", "Neural net", "k-NN", "Forest", "SVM", "Boosting")):
    x, yy = 268 + (i % 2) * 124, 876 + (i // 2) * 39; sel = i == 0
    if i == 6: x = 330
    box(x, yy, 118, 33, t, PURPLE, sel, 18)
text(389, 1066, "7 models compared", 19, INK, True); arrow([(520, 952), (546, 952)])
for r in range(5):
    for k in range(5): rect(556 + k * 22, 894 + r * 22, 19, 19, AMBER if r == k else "#DDD6FE", "none", 0, 3)
text(610, 1034, "Nested tests", 19, INK, True); text(610, 1057, "5 folds × 5", 18); arrow([(668, 952), (692, 952)])
path("M740 912 l44 40 l-44 40 l-44 -40 z", PURPLE, PURPLE); text(740, 948, "Naive", 16, "#fff", True); text(740, 966, "Bayes", 16, "#fff", True)
for yy, c, t in ((886, TEAL, "BM25"), (952, INDIGO, "Hybrid"), (1018, PURPLE, "mDPR")):
    arrow([(784 if yy == 952 else 764, 952 if yy == 952 else (928 if yy < 952 else 976)), (802, yy)], c); dot(816, yy, 10, c); text(816, yy + 29, t, 17, mw=90)
text(439, 1106, "Picks one method for each query", 20, PURPLE, True)

# 7 findings
phase(894, 812, 290, 314, "#FDECEC", 7, "Findings", "#B91C1C")
rect(908, 858, 262, 128, "#fff", "#FCA5A5", 2, 10); line(946, 870, 946, 958, INK, 3); line(946, 958, 1150, 958, INK, 3)
path("M966 944 Q1010 894 1130 886", "none", "#9CA3AF", 2); dot(966, 942, 9, TEAL); dot(1062, 895, 9, PURPLE); dot(1130, 886, 9, INDIGO)
text(1048, 979, "energy", 17); add('<text transform="translate(934 914) rotate(-90)" font-size="17" fill="#1F2937" text-anchor="middle">quality</text>')
dot(944, 1040, 21, "#FDE68A", INK, 2.5); path("M936 1062 H952 M938 1069 H950", "none", INK, 3); path("M938 1042 l6 7 l6 -7 M944 1049 V1060", "none", INK, 2)
text(1072, 1036, "Is better quality", 19); text(1072, 1059, "worth the energy?", 19)
box(924, 1080, 230, 36, "Answers to RQ1–RQ5", "#B91C1C", z=19)

# links between the phases
arrow([(690, 432), (690, 481)], AMBER); arrow([(1000, 432), (1000, 481)], GREEN); text(1012, 464, "ranked lists", 18, GREEN, False, "start")
arrow([(716, 625), (737, 625)], AMBER)
arrow([(800, 766), (800, 809)], PURPLE, True); text(790, 795, "best method per query (labels)", 18, PURPLE, False, "end")
arrow([(1040, 766), (1040, 809)], "#B91C1C"); arrow([(862, 1040), (891, 1040)], "#B91C1C")
arrow([(200, 812), (200, 769)], AMBER, True); text(212, 795, "measured the same way", 18, "#92400E", False, "start")

cs = {INK, BLUE, TEAL, PURPLE, INDIGO, AMBER, GREEN, "#B91C1C"}
defs = "".join(f'<marker id="m{c[1:]}" markerUnits="userSpaceOnUse" markerWidth="15" markerHeight="13" refX="11" refY="6.5" orient="auto"><path d="M0 0 L13 6.5 L0 13 z" fill="{c}"/></marker>' for c in cs)
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Liberation Sans, Arial, Helvetica, sans-serif"><defs>{defs}</defs><rect width="{W}" height="{H}" fill="#fff"/>' + "\n".join(S) + "</svg>"
open(OUT + ".svg", "w", encoding="utf-8").write(svg)
with tempfile.TemporaryDirectory() as d:
    pg = os.path.join(d, "p.html")
    open(pg, "w", encoding="utf-8").write(f'<meta charset="utf-8"><style>@page{{size:{W}px {H}px;margin:0}}html,body{{margin:0}}svg{{display:block;height:{H - 1}px}}</style>' + svg)
    subprocess.run(["google-chrome", "--headless", "--disable-gpu", f"--user-data-dir={d}/u", "--no-pdf-header-footer", f"--print-to-pdf={os.path.abspath(OUT)}.pdf", "file://" + pg], check=True, capture_output=True)
subprocess.run(["pdftoppm", "-r", "190", "-png", "-singlefile", OUT + ".pdf", OUT], check=True)
print("too wide:", bad or "none")
