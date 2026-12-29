"""Draw the simple, visual methodology diagram (Fig. 1 of the paper) as SVG, PDF and PNG.

Usage: python scripts/16_method_diagram_simple.py      (needs google-chrome and pdftoppm)
Output: paper/figures/methodology_simple.{svg,pdf,png}
"""
import math, os, subprocess, tempfile
W, H = 1000, 1010
OUT = "paper/figures/methodology_simple"
NAVY, BLUE, TEAL, PURPLE, INDIGO, AMBER, GREEN, GREY = "#172554", "#2563EB", "#0D9488", "#7C3AED", "#4F46E5", "#D97706", "#059669", "#94A3B8"
PALE = {BLUE: "#EFF6FF", TEAL: "#F0FDFA", PURPLE: "#F5F3FF", INDIGO: "#EEF2FF", AMBER: "#FFFBEB", GREEN: "#ECFDF5", NAVY: "#F1F5F9"}
S = []
add = S.append
def rect(x, y, w, h, fill="#fff", stroke="none", sw=2, r=10): add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
def text(x, y, t, size=20, fill="#334155", bold=False, a="middle"): add(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{a}"{" font-weight=" + chr(34) + "700" + chr(34) if bold else ""}>{t}</text>')
def line(x1, y1, x2, y2, c, sw=2.5, cap="round", dash=""): add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{sw}" stroke-linecap="{cap}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
def dot(x, y, r, c, stroke="none", sw=2): add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{stroke}" stroke-width="{sw}"/>')
def arrow(pts, c=NAVY, dash=False, sw=4):
    add(f'<path d="M{" L".join(f"{x} {y}" for x, y in pts)}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linejoin="round" marker-end="url(#m{c[1:]})"' + (' stroke-dasharray="9 7"' if dash else "") + "/>")
def badge(x, y, n): dot(x, y, 15, NAVY); text(x, y + 7, n, 19, "#fff", True)
def panel(x, y, w, h, c, n=None):
    rect(x, y, w, h, PALE[c], c, 2.5, 14)
    if n: badge(x + 4, y + 4, n)
def ranked(x, y, c, w=70, n=4, gap=15, th=8):              # a ranked list: bars that get shorter
    for i in range(n): rect(x, y + i * gap, w * (1 - 0.17 * i), th, c, r=4)

# 1 data
panel(250, 24, 500, 112, BLUE, 1)
for i in (2, 1, 0): rect(290 + i * 11, 48 - i * 8 + 8, 52, 66, "#fff", BLUE, 2.5, 5)
for i in range(4): line(299, 72 + i * 13, 333 if i % 2 == 0 else 322, 72 + i * 13, BLUE, 3)
text(552, 74, "Bengali MIRACL", 25, BLUE, True); text(552, 106, "297,265 passages · 411 queries", 20)

# 2 three methods
y = 192; PH = 222; X = [24, 352, 680]; PW = 296
rect(8, y - 16, 984, PH + 32, '#F8FAFC', GREY, 2.5, 18)          # frame: arrows reach all three methods
for x, c, t, s in zip(X, (TEAL, INDIGO, PURPLE), ("BM25", "Hybrid", "mDPR"), ("matches words", "joins both lists", "matches meaning")):
    panel(x, y, PW, PH, c); text(x + PW / 2, y + 176, t, 25, c, True); text(x + PW / 2, y + 204, s, 20)
badge(14, y - 10, 2)
# BM25: a magnifier over text with marked words
x0 = X[0] + 68
for i, (a, b) in enumerate(((0, 40), (56, 48), (20, 44), (74, 34))):
    line(x0, y + 40 + i * 28, x0 + 150, y + 40 + i * 28, "#B6DAD5", 9); line(x0 + a, y + 40 + i * 28, x0 + a + b, y + 40 + i * 28, TEAL, 9)
dot(x0 + 112, y + 84, 34, "rgba(255,255,255,.55)", TEAL, 6); line(x0 + 137, y + 109, x0 + 160, y + 132, TEAL, 10)
# hybrid: two lists become one
x0 = X[1]
ranked(x0 + 30, y + 26, TEAL, 74, 3); ranked(x0 + 30, y + 92, PURPLE, 74, 3)
arrow([(x0 + 116, y + 46), (x0 + 162, y + 72)], TEAL); arrow([(x0 + 116, y + 110), (x0 + 162, y + 88)], PURPLE)
for i, c in enumerate((PURPLE, TEAL, PURPLE, TEAL, PURPLE)): rect(x0 + 178, y + 40 + i * 17, 88 - i * 11, 10, c, r=5)
# mDPR: a small neural network that gives a vector
x0 = X[2] + 48; L = [[(0, 48), (0, 80), (0, 112)], [(58, 32), (58, 64), (58, 96), (58, 128)], [(116, 48), (116, 80), (116, 112)]]
for A, B in zip(L, L[1:]):
    for p in A:
        for q in B: line(x0 + p[0], y + p[1], x0 + q[0], y + q[1], "#CDBBF6", 1.8)
for l in L:
    for p in l: dot(x0 + p[0], y + p[1], 9, PURPLE)
arrow([(x0 + 130, y + 80), (x0 + 160, y + 80)], PURPLE)
for i, o in enumerate((1, .45, .75, .25, .6)): add(f'<rect x="{x0 + 174}" y="{y + 32 + i * 19}" width="24" height="19" fill="{PURPLE}" fill-opacity="{o}" stroke="#fff"/>')
arrow([(330, 136), (330, 156), (172, 156), (172, 189)]); arrow([(670, 136), (670, 156), (828, 156), (828, 189)])
arrow([(320, y + 80), (349, y + 80)], TEAL); arrow([(680, y + 80), (651, y + 80)], PURPLE)

# 3 fair test
y3 = 466
panel(24, y3, 624, 112, NAVY, 3)
rect(74, y3 + 24, 84, 54, "#fff", NAVY, 4, 6); add(f'<path d="M58 {y3 + 88} H174 L166 {y3 + 97} H66 Z" fill="{NAVY}"/>')
add(f'<path d="M120 {y3 + 30} l-16 24 h12 l-5 18 l18 -25 h-12 z" fill="{AMBER}"/>')
text(404, y3 + 50, "Same fair test for all", 25, NAVY, True); text(404, y3 + 82, "1 laptop · 6 threads · 10 runs each", 20)
arrow([(336, 208 + PH), (336, y3 - 3)])

# 4 quality and energy
y4 = 630; h4 = 150
panel(24, y4, 300, h4, GREEN, 4); panel(348, y4, 300, h4, AMBER)
for i, good in enumerate((1, 1, 0, 1)):
    rect(54, y4 + 32 + i * 24, 60 - i * 8, 12, GREEN if good else "#A7D8C5", r=6)
    if good: add(f'<path d="M124 {y4 + 38 + i * 24} l5 6 l10 -13" fill="none" stroke="{GREEN}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
text(230, y4 + 58, "Quality", 25, GREEN, True); text(230, y4 + 90, "nDCG@10", 20); text(230, y4 + 116, "Recall@100", 20)
cx, cy = 420, y4 + 88
for k, c in enumerate(("#FDE68A", "#FBBF24", AMBER)):
    a, b = math.pi * (1 - k / 3), math.pi * (1 - (k + 1) / 3)
    add(f'<path d="M{cx + 44 * math.cos(a):.1f} {cy - 44 * math.sin(a):.1f} A44 44 0 0 1 {cx + 44 * math.cos(b):.1f} {cy - 44 * math.sin(b):.1f}" fill="none" stroke="{c}" stroke-width="14"/>')
line(cx, cy, cx + 24, cy - 24, NAVY, 5); dot(cx, cy, 7, NAVY)
text(556, y4 + 58, "Energy", 25, "#B45309", True); text(556, y4 + 90, "joules and", 20); text(556, y4 + 116, "time per query", 20)
arrow([(174, y3 + 112), (174, y4 - 3)]); arrow([(498, y3 + 112), (498, y4 - 3)])

# 5 trade-off
y5 = 832; h5 = 150
panel(24, y5, 624, h5, BLUE, 5)
line(80, y5 + 24, 80, y5 + 118, NAVY, 4); line(80, y5 + 118, 232, y5 + 118, NAVY, 4)
add(f'<path d="M100 {y5 + 100} Q128 {y5 + 48} 216 {y5 + 44}" fill="none" stroke="{GREY}" stroke-width="2.5" stroke-dasharray="6 6"/>')
dot(100, y5 + 98, 11, TEAL); dot(160, y5 + 54, 11, PURPLE); dot(208, y5 + 44, 11, INDIGO)
text(156, y5 + 139, "energy", 17); add(f'<text transform="translate(68 {y5 + 72}) rotate(-90)" font-size="17" fill="#334155" text-anchor="middle">quality</text>')
text(444, y5 + 64, "Trade-off", 25, BLUE, True); text(444, y5 + 97, "Is better quality worth the energy?", 20)
arrow([(174, y4 + h4), (174, y5 - 3)]); arrow([(498, y4 + h4), (498, y5 - 3)])

# 6 router
panel(700, y3 + 22, 276, y5 + h5 - y3 - 22, INDIGO, 6)
cx = 838; yy = y3 + 22
text(cx, yy + 44, "Query router", 25, INDIGO, True)
rect(cx - 52, yy + 68, 104, 42, "#fff", INDIGO, 3, 21); text(cx, yy + 96, "query ?", 20, INDIGO, True)
arrow([(cx, yy + 110), (cx, yy + 138)], INDIGO)
add(f'<path d="M{cx} {yy + 142} l52 40 l-52 40 l-52 -40 z" fill="{INDIGO}"/>'); text(cx, yy + 189, "ML", 24, "#fff", True)
for dx, c, t in ((-84, TEAL, "BM25"), (0, INDIGO, "Hybrid"), (84, PURPLE, "mDPR")):
    sx = cx + dx * 0.45; arrow([(sx, yy + 222 - abs(dx) * 0.33 + 4), (cx + dx, yy + 262)], c, dash=False, sw=3.5)
    dot(cx + dx, yy + 282, 15, c); text(cx + dx, yy + 322, t, 19, "#334155")
text(cx, yy + 380, "7 models tested,", 20); text(cx, yy + 408, "1 selected", 20)
text(cx, yy + 452, "Picks one method", 20, INDIGO, True); text(cx, yy + 478, "for each query", 20, INDIGO, True)
arrow([(838, yy), (838, 208 + PH + 4)], INDIGO)
arrow([(648, y5 + 75), (697, y5 + 75)], GREEN, True)

cs = {NAVY, TEAL, PURPLE, INDIGO, GREEN}
defs = "".join(f'<marker id="m{c[1:]}" markerUnits="userSpaceOnUse" markerWidth="18" markerHeight="16" refX="13" refY="8" orient="auto"><path d="M0 0 L16 8 L0 16 z" fill="{c}"/></marker>' for c in cs)
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Liberation Sans, Arial, Helvetica, sans-serif"><defs>{defs}</defs><rect width="{W}" height="{H}" fill="#fff"/>' + "\n".join(S) + "</svg>"
open(OUT + ".svg", "w", encoding="utf-8").write(svg)
with tempfile.TemporaryDirectory() as d:
    page = os.path.join(d, "p.html")
    open(page, "w", encoding="utf-8").write(f'<meta charset="utf-8"><style>@page{{size:{W}px {H}px;margin:0}}html,body{{margin:0}}svg{{display:block;height:{H - 1}px}}</style>' + svg)
    subprocess.run(["google-chrome", "--headless", "--disable-gpu", f"--user-data-dir={d}/u", "--no-pdf-header-footer", f"--print-to-pdf={os.path.abspath(OUT)}.pdf", "file://" + page], check=True, capture_output=True)
subprocess.run(["pdftoppm", "-r", "210", "-png", "-singlefile", OUT + ".pdf", OUT], check=True)
