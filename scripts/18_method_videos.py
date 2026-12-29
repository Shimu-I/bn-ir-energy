"""Make four narrated videos: two build a methodology diagram step by step, one works through 10 samples, one presents the whole research.

  videos/methodology_architecture.mp4   the detailed diagram of 15_method_diagram.py
  videos/methodology_pipeline.mp4       the diagram with icons of 17_method_diagram_pipeline.py (Fig. 1 of the paper)
  videos/methodology_ten_samples.mp4    the whole method with 10 questions (needs results/extra/ten_samples.json from 19_ten_samples.py)
  videos/research_presentation.mp4      the whole research, from the problem to future work
The narration is also saved as subtitles (.srt). The videos folder is ignored by Git.

Needs google-chrome, ffmpeg, Pillow and numpy, and the Piper voice (pip install piper-tts in its own environment):
  PIPER_PY = the python that has piper      PIPER_VOICE = the voice file, for example en_US-lessac-medium.onnx
Usage:  python scripts/18_method_videos.py architecture|pipeline|ten_samples|research [voice|pictures|cards|film|all]
"""
import html, json, math, os, re, subprocess, sys, wave
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME, STAGE = sys.argv[1], (sys.argv + ["all"])[2]
WORK = os.path.join(os.environ.get("VIDEO_WORK", "/tmp/bn-ir-video"), NAME); os.makedirs(WORK, exist_ok=True)
FPS, VW, VH, TOP, MID = 25, 1920, 1080, 84, 886          # title bar, picture, caption bar
LEAD, TAIL, SCALE = .7, .8, 3
NAVY, TEAL, PURPLE, INDIGO, AMBER, INK = "#172554", "#0D9488", "#7C3AED", "#4F46E5", "#D97706", "#1F2937"

# ---------------------------------------------------------------- the diagrams: run the drawing code, keep its pieces
def load(script):
    code = open(os.path.join(ROOT, "scripts", script), encoding="utf-8").read()
    ns = {"__name__": "drawing"}; exec(code[:code.index("\nsvg = ") + 1], ns)
    return ns

# ---------------------------------------------------------------- "how it works" scenes (1920 x 886)
class Card:
    def __init__(self, title, note=""):
        self.S = []; self.t(960, 70, title, 44, NAVY, True)
        if note: self.t(960, 850, note, 27, "#6B7280")
        self.new()
    def new(self): self.S.append("|")                    # start of the next brick
    def t(self, x, y, s, z=32, c=INK, b=False, a="middle", f=""):
        self.S.append(f'<text x="{x}" y="{y}" font-size="{z}" fill="{c}" text-anchor="{a}"' + (' font-weight="700"' if b else "") + (f' font-family="{f}"' if f else "") + f'>{s}</text>')
    def r(self, x, y, w, h, f="#fff", c="none", sw=3, rx=12): self.S.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}" stroke="{c}" stroke-width="{sw}"/>')
    def box(self, x, y, w, h, s, c, solid=False, z=30, f=""): self.r(x, y, w, h, c if solid else "#fff", c); self.t(x + w / 2, y + h / 2 + z * .35, s, z, "#fff" if solid else INK, True, f=f)
    def dot(self, x, y, r, f, c="none", sw=3): self.S.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{c}" stroke-width="{sw}"/>')
    def arrow(self, p, c=INK, dash=""): self.S.append(f'<path d="M{" L".join(f"{x} {y}" for x, y in p)}" fill="none" stroke="{c}" stroke-width="5" marker-end="url(#m{c[1:]})"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
BN = "Noto Sans Bengali, Noto Serif Bengali, sans-serif"

def card_words():
    k = Card("How it works: matching words", "A small example. The real index covers 297,265 passages.")
    k.t(290, 205, "Question", 30, "#6B7280"); k.box(90, 225, 400, 90, "বাংলাদেশের রাজধানী", "#2563EB", z=38, f=BN); k.t(290, 350, "(capital of Bangladesh)", 26, "#6B7280"); k.new()
    rows = [("বাংলাদেশের", "common word", (1, 2, 4, 6), 290), ("রাজধানী", "rare word", (4, 7), 480)]
    k.t(1010, 205, "Inverted index: word → passages", 30, TEAL, True)
    for w, n, ps, y in rows:
        k.new(); k.arrow([(494, 270), (560, 270), (560, y), (634, y)], TEAL); k.box(645, y - 45, 270, 90, w, TEAL, True, 36, BN); k.t(780, y + 80, n, 25, "#6B7280")
        for i, p in enumerate(ps): k.box(950 + i * 100, y - 38, 84, 76, f"P{p}", "#F59E0B" if p == 4 else TEAL, p == 4)
    k.new(); k.arrow([(1390, 385), (1475, 385)], TEAL); k.t(1660, 205, "Ranking", 30, TEAL, True)
    for i, (p, n, w) in enumerate((("P4", "both words", 330), ("P7", "rare word only", 270), ("P1", "common word only", 215))):
        k.r(1490, 240 + i * 110, w, 60, "#F59E0B" if i == 0 else "#99F6E4"); k.t(1515, 280 + i * 110, f"{i + 1}. {p}", 32, INK, True, "start"); k.t(1492, 328 + i * 110, n, 24, "#6B7280", a="start")
    k.new(); k.box(420, 670, 1080, 90, "More matching words, and rarer words, give a higher score", TEAL, z=32); return k

def card_map():
    k = Card("How it works: matching meaning", "A simple picture with 2 directions. The real vectors have 768 numbers.")
    k.t(290, 205, "Question", 30, "#6B7280"); k.box(90, 225, 400, 90, "বাংলাদেশের রাজধানী", "#2563EB", z=38, f=BN); k.new()
    k.arrow([(290, 318), (290, 380)], PURPLE); k.box(140, 392, 300, 90, "mDPR model", PURPLE, True); k.new()
    k.arrow([(290, 485), (290, 545)], PURPLE)
    for i, o in enumerate((1, .4, .75, .25, .9, .5, .3, .8)): k.S.append(f'<rect x="{130 + i * 40}" y="558" width="38" height="50" fill="{PURPLE}" fill-opacity="{o}"/>')
    k.t(290, 650, "vector: 768 numbers", 28, PURPLE, True); k.new()
    k.r(620, 130, 1200, 660, "#FAF5FF", PURPLE)
    far = [(720, 230), (790, 300), (700, 340), (860, 220), (1660, 660), (1710, 580), (1600, 720), (1740, 700), (760, 690), (840, 720), (720, 620), (1620, 230), (1700, 290), (1560, 200)]
    for x, y in far: k.dot(x, y, 14, "#C4B5FD")
    near = [(1170, 400), (1290, 370), (1310, 490)]
    for x, y in near: k.dot(x, y, 14, "#C4B5FD")
    k.t(1640, 770, "each dot = one passage", 26, "#6B7280"); k.new()
    k.arrow([(470, 583), (560, 583), (560, 445), (1205, 445)], "#2563EB", "10 8"); k.dot(1230, 445, 20, "#2563EB"); k.t(1200, 495, "question", 26, "#2563EB", True); k.new()
    k.dot(1240, 430, 135, "none", AMBER, 5)
    for i, (x, y) in enumerate(near): k.dot(x, y, 19, AMBER); k.t(x, y + 9, str(i + 1), 25, "#fff", True)
    k.t(1240, 610, "nearest passages = best results", 30, "#B45309", True); return k

def card_rrf():
    k = Card("How it works: Reciprocal Rank Fusion", "A small example with three passages.")
    col = {"A": "#2563EB", "B": AMBER, "C": "#6B7280"}
    for x, t, c, o in ((110, "BM25 list", TEAL, "ABC"), (470, "mDPR list", PURPLE, "BCA")):
        k.t(x + 130, 170, t, 34, c, True)
        for i, p in enumerate(o): k.t(x + 15, 246 + i * 110, f"{i + 1}", 32, "#6B7280", True); k.box(x + 45, 195 + i * 110, 210, 80, f"Passage {p}", col[p], True)
        k.new()
    k.box(110, 560, 615, 90, "score = 1 ÷ (60 + position), then add", INDIGO, z=30); k.new()
    k.arrow([(745, 345), (810, 345)], INDIGO); k.t(1080, 170, "Add the two scores", 34, INDIGO, True)
    for i, (p, a, b, s) in enumerate((("B", 62, 61, "0.0325"), ("A", 61, 63, "0.0323"), ("C", 63, 62, "0.0320"))):
        y = 235 + i * 110; k.t(835, y + 11, p, 38, col[p], True); k.t(1085, y + 11, f"1/{a} + 1/{b} = {s}", 36); k.new()
    k.arrow([(1330, 345), (1400, 345)], INDIGO); k.t(1620, 170, "Joined list", 34, INDIGO, True)
    for i, p in enumerate("BAC"): k.t(1435, 246 + i * 110, f"{i + 1}", 32, "#6B7280", True); k.box(1465, 195 + i * 110, 300, 80, f"Passage {p}", col[p], True)
    k.new(); k.t(1300, 612, "High in both lists → moves to the top", 34, INDIGO, True); return k

def card_energy():
    k = Card("How it works: net energy", "One real run of mDPR, 29 December 2026. The study reports the mean of 10 runs: 1.705 J.")
    x, w, tot, idle = 200, 1520, 749.64, 1.5259 * 34.07; wi = w * idle / tot
    k.t(x, 175, "Energy read from the processor: 749.64 J in 34.07 seconds", 34, INK, True, "start"); k.r(x, 200, w, 100, AMBER, rx=6); k.new()
    k.t(x, 385, "Idle energy: 1.526 W × 34.07 s = 51.99 J", 34, "#6B7280", True, "start"); k.r(x, 410, wi, 100, "#9CA3AF", rx=6); k.new()
    k.t(x + wi + 20, 555, "Net energy: 749.64 − 51.99 = 697.65 J", 34, "#B45309", True, "start"); k.r(x + wi, 580, w - wi, 100, "#F59E0B", rx=6); k.new()
    k.box(480, 720, 960, 84, "697.65 J ÷ 411 questions = 1.70 J per question", "#B45309", True, 36); return k

def card_folds():
    k = Card("How it works: testing on questions the model has not seen", "The parts are drawn equal. Each part holds about 82 questions.")
    for r in range(5):
        k.t(430, 208 + r * 100, f"Round {r + 1}", 32, INK, True, "end")
        for c in range(5): k.box(470 + c * 210, 160 + r * 100, 196, 76, "test" if r == c else "learn", AMBER if r == c else "#A78BFA", True, 28)
        k.new()
    k.t(995, 715, "411 questions in 5 parts. Every question is tested once.", 34, INK, True); k.new()
    k.box(545, 745, 900, 66, "Repeated 5 times with new splits", PURPLE, z=30); return k

def card_title(t, sub, lines):
    k = Card("", ""); k.S = []
    k.t(960, 250, t, 62, NAVY, True); k.t(960, 325, sub, 36, "#6B7280"); k.new()
    for i, (a, c) in enumerate(lines): k.box(360 + i * 410, 440, 380, 110, a, c, True, 36); k.new()
    k.t(960, 690, "Is better quality worth the extra energy?", 46, "#B45309", True); return k
M3 = [("BM25", TEAL), ("Hybrid", INDIGO), ("mDPR", PURPLE)]

# ---------------------------------------------------------------- the steps
# (step number, title, key line, narration, camera, [regions])   a card function in place of the camera = a "how it works" scene
def steps_pipeline(n):
    full = (0, 0, 1200, 1150)
    return 7, [
     (0, "How our study works", "BM25, mDPR and a hybrid, compared on Bengali search",
      "This video explains how our study works, one step at a time. We compare three ways to search Bengali text. The main question is simple. When a method gives better results, is it worth the extra energy?",
      lambda: card_title("How our study works", "Energy and quality in Bengali search", M3), []),
     (1, "Data", "One public dataset: 297,265 passages and 411 questions",
      "Step one is the data. We use the Bengali part of a public dataset called MIRACL. It has about 297 thousand passages from Wikipedia, and 411 questions. People have marked which passages answer the questions, so we can check every result.",
      (-140, 30, 480, 440), [(0, 46, 190, 434)]),
     (2, "Index building: words", "Done once. An inverted index lists the passages for every word",
      "Step two is index building. It is offline, which means it is done only once. First, the sparse index. A text analyzer splits each passage into words. Then an inverted index is built. It works like the index at the back of a book. For every word, it lists the passages that contain it.",
      (0, 0, 620, 440), [(170, 8, 430, 40), (200, 48, 600, 434), (212, 92, 588, 242), (130, 160, 226, 266)]),
     (2, "Index building: meaning", "A neural model turns each passage into 768 numbers",
      "Next, the dense index. A neural model called mDPR reads each passage and turns it into 768 numbers. This list of numbers is called a vector. Passages with a similar meaning get similar numbers. We made the vectors on a Kaggle GPU, and stored them in a FAISS index.",
      (100, 225, 610, 440), [(212, 252, 588, 422), (190, 258, 232, 338)]),
     (3, "Search method 1: BM25", "BM25 looks for passages that share words with the question",
      "Step three is searching. It is online, which means it happens for every question. The first method is BM25. It takes the words of the question, looks them up in the inverted index, and ranks the passages.",
      (560, 0, 1200, 440), [(610, 10, 622, 445), (760, 8, 1060, 40), (632, 48, 1186, 434), (760, 108, 1032, 212), (644, 224, 732, 326), (728, 158, 772, 242), (584, 96, 841, 159)]),
     (3, "How BM25 works", "More matching words and rarer words: higher score",
      "Here is a small example. The question has two words. The index shows which passages contain each word. Passage four contains both words, so it comes first. A rare word also counts more than a common word. But BM25 has one weakness. If a passage uses different words, it can be missed.", card_words, []),
     (3, "Search method 2: mDPR", "mDPR looks for passages with a similar meaning",
      "The second method is mDPR. The same model turns the question into a vector. Then FAISS compares it with the vectors of all passages, and returns the closest ones.",
      (600, 215, 1200, 440), [(760, 252, 1032, 422), (744, 238, 770, 337), (556, 348, 907, 414)]),
     (3, "How mDPR works", "Close vectors mean similar meaning",
      "Think of a map. Each dot is a passage. Dots that are close together have a similar meaning. The model puts the question on the same map. The nearest passages are the best results. So mDPR can find a good passage, even when it uses different words.", card_map, []),
     (3, "Search method 3: the hybrid", "The hybrid runs both searches and joins the two lists",
      "The third method is the hybrid. It runs both searches, one after the other. Then it joins the two lists with Reciprocal Rank Fusion, or RRF.",
      (740, 90, 1200, 430), [(1044, 132, 1174, 382), (1010, 159, 1085, 196), (1014, 206, 1085, 337)]),
     (3, "How the hybrid works", "A passage that is high in both lists moves to the top",
      "RRF uses only the positions in the two lists. From each list, a passage gets one divided by sixty plus its position. Then the two numbers are added. Passage B is second in the BM25 list and first in the mDPR list. It has the highest total, so it moves to the top.", card_rrf, []),
     (4, "Fair energy measurement", "Every run follows the same order",
      "Step four is measuring energy in a fair way. One laptop runs everything. A Linux tool called perf reads the energy counters of the processor. Every run follows the same order. One warm-up pass. Sixty seconds of cool-down. Thirty seconds to read the idle power. Then the 411 questions, for at least thirty seconds. Each method is repeated ten times, in random order.",
      (0, 440, 730, 780), [(14, 482, 718, 768), (688, 430, 692, 483)]),
     (4, "How the energy is calculated", "Net energy = measured energy − idle energy",
      "The laptop uses energy even when it does nothing. So we subtract that part. This is one real run of mDPR. The processor used about 750 joules. About 52 joules of that was idle energy. This leaves about 698 joules for 411 questions. That is 1.7 joules for each question.", card_energy, []),
     (4, "Checks before comparing", "Same conditions for every method",
      "We also checked that the comparison is fair. Our BM25 score matched the published score. Every method used six processor threads. A timing test showed that the test programs run at nearly the same speed. In total there were forty runs: ten for each of the three methods, and ten for a query router, which comes later.",
      (0, 600, 730, 775), [(30, 684, 716, 713), (150, 728, 590, 752)]),
     (5, "Evaluation", "Quality and cost are compared with statistical tests",
      "Step five is evaluation. For quality, we use two main measures. nDCG at ten is high when good passages are near the top. Recall at 100 shows how many of the good passages were found. For cost, we report energy, time, memory and index size. Statistical tests then show if a difference is clear, or could be chance.",
      (720, 425, 1200, 780), [(738, 482, 1186, 768), (998, 430, 1002, 483), (1005, 440, 1130, 470), (714, 623, 740, 627)]),
     (6, "Query router: the idea", "A small model picks one method before the search starts",
      "Step six is an extra test, called a query router. It is a small machine learning model. It picks one method for each question, before the search starts. It looks at twelve simple features. Seven come from the text, and five show how rare the words are. For training, the correct answer is the method that worked best for that question.",
      (0, 760, 560, 1140), [(14, 810, 864, 1128), (30, 926, 145, 1012), (138, 890, 254, 1082), (520, 764, 804, 811)]),
     (6, "Query router: seven models", "Seven small models are compared on the same questions",
      "We compared seven small models, because we did not know which kind would work best with so few questions. A model is accepted only if it keeps the quality close to mDPR. From the accepted models, we take the one with the lowest estimated energy.",
      (120, 840, 740, 1130), [(256, 864, 550, 1076), (542, 890, 696, 1064)]),
     (6, "How the models are tested", "The model is always tested on questions it has not seen",
      "The test must be fair too. We split the questions into five parts. A model learns from four parts, and is tested on the fifth. Then the next part is used for testing, until every question has been tested once. We repeated this five times with new splits.", card_folds, []),
     (6, "Query router: the choice", "Naive Bayes was selected and measured like the other methods",
      "The selected model is called Naive Bayes. It sends each question to BM25, mDPR or the hybrid. After that, we measured its real energy in the same way as the other methods.",
      (180, 760, 880, 1140), [(690, 866, 864, 1062), (195, 764, 420, 812), (280, 1085, 600, 1114)]),
     (7, "Findings", "Better quality costs energy, so the choice depends on the need",
      "Step seven is the findings. mDPR ranked the passages much better than BM25, but it used 5.9 times the energy for each question. The hybrid used 34 percent more energy than mDPR. It found more of the good passages in the first hundred, but its ranking of the first ten was not clearly better. The router kept the quality of mDPR, but it did not save energy.",
      (780, 750, 1200, 1140), [(892, 810, 1186, 1128), (1038, 764, 1042, 811), (860, 1038, 893, 1042)]),
     (7, "The whole method", "BM25: lowest energy. mDPR: good top results. Hybrid: finds the most",
      "This is the whole method, from data to findings. BM25 suits a system that must use little energy. mDPR suits a system where the first ten results matter most. And the hybrid suits a system that must find as many good passages as possible. These results come from one laptop and one dataset, so other systems may give different numbers. Thank you for watching.",
      full, [])]

def steps_architecture(n):
    X0, X1, y1, y2, y3, y4, y5, y6, y7, y8 = (n[k] for k in ("X0", "X1", "y1", "y2", "y3", "y4", "y5", "y6", "y7", "y8"))
    h = {i: n[f"h{i}"] for i in range(1, 9)}; c3, b3, c4, c5, c6, c7 = (n[k] for k in ("c3", "b3", "c4", "c5", "c6", "c7")); qy, m2, m3 = n["qy"], n["m2"], n["m3"]
    L = lambda y, i: (X0 - 2, y - 2, X1 + 2, y + h[i] + 2)                          # a whole layer
    mod = lambda c, y, i: (c[0] - 2, y + 31, c[0] + c[1] + 2, y + h[i] - 8)         # one module of a layer
    link = lambda y: (X0, y - 28, X1, y)                                           # arrows in the gap above a layer
    return 7, [
     (0, "The detailed map of our method", "Seven layers, built from top to bottom",
      "This video shows the detailed map of our method. It has seven layers. We will build it from top to bottom, one block at a time. The main question is simple. When a search method gives better results in Bengali, is it worth the extra energy?",
      lambda: card_title("The detailed map of our method", "Energy and quality in Bengali search", M3), []),
     (1, "Layer 1: the dataset", "297,265 passages, 411 questions for all final results",
      "Layer one is the base of the study. The dataset is the Bengali part of MIRACL. It has about 297 thousand passages, from almost 64 thousand Wikipedia articles. All final results use the 411 development questions. The training questions are used only to test the scripts and the timing. The reason is that the dense model has already learned from them.",
      (40, 10, 800, 225), [L(y1, 1), (200, 5, 1040, 45), (X0 + 10, y1 + 31, 594, y1 + h[1] - 8)]),
     (1, "Layer 1: one laptop", "Same laptop and same settings for every run",
      "Everything is measured on one laptop, with the same settings. The charger is connected, and other programs are closed. Before the study, we tested the energy counters. In thirty seconds, the processor used about 47 joules when it was idle, and 210 joules under load. So the counters clearly react to work.",
      (440, 10, 1200, 225), [(588, y1 + 31, X1, y1 + h[1] - 8)]),
     (2, "Layer 2: the word index", "Done once: an inverted index for BM25",
      "Layer two prepares the passages. This is done only once. First, we checked the number of passages and kept their original identifiers. On the left is the index for BM25. The text is split into words. Then an inverted index lists, for every word, the passages that contain it. It works like the index at the back of a book.",
      (40, 205, 800, 425), [L(y2, 2), link(y2), mod(c3[0], y2, 2), (X0, m2 - 18, 500, m2)]),
     (2, "Layer 2: the vector index", "mDPR turns each passage into 768 numbers. The hybrid reuses both indexes",
      "On the right is the index for mDPR. This neural model turns each passage into 768 numbers, called a vector. Passages with a similar meaning get similar numbers. A Kaggle GPU made the vectors, and FAISS stores them. The hybrid, in the middle, builds nothing new. It uses both indexes again.",
      (420, 205, 1200, 425), [mod(c3[1], y2, 2), mod(c3[2], y2, 2), (740, m2 - 18, X1, m2), (c3[0][0] + c3[0][1] - 3, m2 + 40, c3[1][0] + 3, m2 + 56), (c3[1][0] + c3[1][1] - 3, m2 + 40, c3[2][0] + 3, m2 + 56)]),
     (3, "Layer 3: BM25", "Match the words of the question",
      "Layer three is the search itself. It happens for every question, one question at a time. BM25 splits the question into words, looks up each word in the inverted index, and gives each passage a score. The result is a ranked list of one thousand passages.",
      (40, 405, 720, 720), [L(y3, 3), (X0, y3 - 28, 400, y3), (X0 + 8, qy - 2, X1 - 8, qy + 29), (b3[0][0] - 2, m3 - 18, b3[0][0] + b3[0][1] + 2, y3 + h[3] - 8)]),
     (3, "How BM25 works", "More matching words and rarer words: higher score",
      "Here is a small example. The question has two words. Passage four contains both words, so it comes first. A rare word counts more than a common word. But if a passage uses different words, BM25 can miss it.", card_words, []),
     (3, "Layer 3: mDPR", "Match the meaning of the question",
      "mDPR works in another way. An encoder turns the question into a vector of 768 numbers. FAISS then compares this vector with every passage vector. The closest one thousand passages become the ranked list.",
      (520, 405, 1200, 720), [(800, y3 - 28, X1, y3), (b3[2][0] - 2, m3 - 18, b3[2][0] + b3[2][1] + 2, y3 + h[3] - 8)]),
     (3, "How mDPR works", "Close vectors mean similar meaning",
      "Think of a map. Each dot is a passage, and dots that are close together have a similar meaning. The model puts the question on the same map. The nearest passages are the best results, even when they use different words.", card_map, []),
     (3, "Layer 3: the hybrid", "Run both searches, then join the two lists",
      "The hybrid is in the middle. It runs both searches, one after the other. It takes the two ranked lists and joins them with Reciprocal Rank Fusion, or RRF. The result is one new list.",
      (260, 430, 980, 720), [(b3[0][0] + b3[0][1] - 14, m3 - 18, b3[2][0] + 14, y3 + h[3] - 8)]),
     (3, "How the hybrid works", "A passage that is high in both lists moves to the top",
      "RRF looks only at positions. From each list, a passage gets one divided by sixty plus its position. The two numbers are added. Passage B is second in one list and first in the other. It has the highest total, so it moves to the top.", card_rrf, []),
     (4, "Layer 4: a problem found", "The first session was not fair, so the threads were fixed",
      "Layer four makes sure that the comparison is fair. First, our BM25 reached a quality score of 0.508, the same as the published score. But then we found a problem. In the first session, the vector search used twelve threads for mDPR, but only six for the hybrid and the router. That was not fair. So we set six threads for every method.",
      (40, 700, 720, 880), [L(y4, 4), link(y4), mod(c4[0], y4, 4), mod(c4[1], y4, 4)]),
     (4, "Layer 4: repeat the runs", "3.6% apart in the timing test, then 40 new runs",
      "Before the new runs, we did a timing test. The mDPR program and the router program were only 3.6 percent apart. Our limit was five percent. Then we repeated all forty runs: ten for each of the three methods, and ten for the router. The study reports only these new runs.",
      (420, 700, 1200, 880), [mod(c4[2], y4, 4), mod(c4[3], y4, 4), (c4[1][0] + c4[1][1] - 3, y4 + 70, c4[2][0] + 3, y4 + 90), (c4[2][0] + c4[2][1] - 3, y4 + 70, c4[3][0] + 3, y4 + 90)]),
     (5, "Layer 5: energy of building", "Each stage is measured five times",
      "Layer five measures the energy. Building the indexes is measured separately, because it is done only once. Each stage is measured five times. Encoding all passages on the laptop would take about eight hours. So we measured five thousand random passages, and estimated the rest.",
      (40, 865, 620, 1120), [L(y5, 5), link(y5), mod(c5[0], y5, 5)]),
     (5, "Layer 5: energy of searching", "Warm up, cool down, read idle power, then measure",
      "The energy of searching follows eight steps. Load the model. Do one warm-up pass. These two are not counted. Cool down for sixty seconds. Read the idle power for thirty seconds. Then run all 411 questions, for at least thirty seconds. At the end, subtract the idle energy. Each method is repeated ten times, in random order.",
      (320, 865, 960, 1120), [mod(c5[1], y5, 5)]),
     (5, "How the energy is calculated", "Net energy = measured energy − idle energy",
      "This is one real run of mDPR. The processor used about 750 joules. About 52 joules of that was idle energy, which the laptop uses even when it does nothing. This leaves about 698 joules for 411 questions. That is 1.7 joules for each question.", card_energy, []),
     (5, "Layer 5: time and memory", "A separate timing run, not mixed with the energy runs",
      "We also look at the time of each question, and at the peak memory. These come from a separate timing run. In this way, the extra timing work does not disturb the energy runs.",
      (700, 865, 1200, 1120), [mod(c5[2], y5, 5)]),
     (6, "Layer 6: quality", "Are good passages near the top, and are they found at all?",
      "Layer six is the analysis. The ranked lists come down from layer three, and we check their quality. nDCG at ten is high when good passages are near the top. Recall at 100 shows how many of the good passages were found. Other measures check if the result stays the same. We also tried other values of k in the fusion.",
      (0, 1095, 760, 1330), [L(y6, 6), mod(c6[0], y6, 6), (X0 - 45, y3 + 100, X0 + 14, y6 + 90)]),
     (6, "Layer 6: energy against quality", "How much extra energy does each quality gain cost?",
      "On the right, we compare quality with energy. How much extra energy does each quality gain cost? A method that uses more energy without better quality is called dominated. Statistical tests show if a difference is clear, or could be chance. Holm correction makes the tests stricter, because we compare several pairs.",
      (480, 1095, 1240, 1330), [mod(c6[1], y6, 6), (c6[0][0] + c6[0][1] - 3, y6 + 80, c6[1][0] + 3, y6 + 125), (700, y5 + h[5] - 2, 1000, y6 + 36)]),
     (7, "Layer 7: the query router", "A small model picks one method for each question",
      "Layer seven is an extra test, a query router. It is not a fourth search method. It is a small model that picks one of the three methods for each question. It uses twelve features: seven from the text, and five about how rare the words are. The training label is the method that worked best for that question. If two methods tie, the one with lower energy is the label.",
      (40, 1300, 700, 1570), [L(y7, 7), (X0, y7 - 34, X1, y7 + 1), mod(c7[0], y7, 7)]),
     (7, "Layer 7: seven models", "The rule for choosing was written before the test",
      "We compared seven small models from different families. A router is accepted only if it passes two rules. Its quality must stay very close to mDPR. And it must beat a random mix of the same methods. We also mixed up the labels on purpose, to check that no answers leak into the test.",
      (300, 1300, 960, 1570), [mod(c7[1], y7, 7), mod(c7[2], y7, 7), (c7[0][0] + c7[0][1] - 3, y7 + 50, c7[1][0] + 3, y7 + 200), (c7[1][0] + c7[1][1] - 3, y7 + 50, c7[2][0] + 3, y7 + 200)]),
     (7, "How the models are tested", "The model is always tested on questions it has not seen",
      "The questions are split into five parts. A model learns from four parts, and is tested on the fifth. Then the next part is used for testing, until every question has been tested once. This is repeated five times with new splits.", card_folds, []),
     (7, "Layer 7: the final router", "Naive Bayes sends each question back to one method",
      "Naive Bayes was selected. It had the lowest estimated energy among the routers that passed the rules. It sends each question back to layer three, to one selected method. Then we measured its real energy with ten runs, in the same way as the other methods.",
      (430, 400, 1240, 1580), [mod(c7[3], y7, 7), (c7[2][0] + c7[2][1] - 3, y7 + 50, c7[3][0] + 3, y7 + 200), (X1 - 40, qy, W2, y7 + h[7])]),
     (7, "Findings", "The results answer five research questions",
      "The last block collects the findings. mDPR ranked much better than BM25, but used 5.9 times the energy for each question. The hybrid used 34 percent more energy than mDPR. It found more good passages in the first hundred, but its ranking of the first ten was not clearly better. The router kept the quality of mDPR, but it did not save energy.",
      (0, 1530, 1240, 1754), [(X0 - 45, y6 + h[6] - 30, X0 + 2, y8 + h[8]), (X0 - 3, y8 - 28, X1 + 3, y8 + h[8] + 3), (150, y8 + h[8] + 4, 1150, 1754)]),
     (7, "The whole map", "Data, search, fair measurement, analysis and findings",
      "This is the whole map. The data goes in at the top. Three methods search it. Fair rules control every run. Energy and quality are measured, and then compared. The best choice depends on the need: BM25 for the lowest energy, mDPR for good top results, and the hybrid for finding the most. These results come from one laptop and one dataset. Thank you for watching.",
      (0, 0, 1240, 1754), [])]
# ---------------------------------------------------------------- third video: the whole method with 10 samples (numbers from 19_ten_samples.py)
def steps_ten(_):
    R = json.load(open(os.path.join(ROOT, "results/extra/ten_samples.json"), encoding="utf-8")); s1 = R["search"][0]; ln = R["index"]["lengths"]; avg = R["index"]["average"]
    C = {"bm25": TEAL, "mdpr": PURPLE, "hybrid": INDIGO}; N = {"bm25": "BM25", "mdpr": "mDPR", "hybrid": "Hybrid"}; M = list(N); G = "#6B7280"; OR = "#B45309"
    qs = R["quality"]; mean = R["mean"]; w = R["wilcoxon"]["bm25-mdpr"]; em = R["energy_mean"]; f3 = lambda v: f"{v:.3f}"
    EN = ["Scientific name of rice?", "Who created the logarithm?", "Another name for surface tension?", "Father of heredity (genetics)?", "Oldest Greek mythology?", "Birthplace of Jibanananda Das?", "Length of the Hooghly river?", "Scientific name of the black kite?", "Capital of Tamil Nadu?", "Currency of Kenya?"]
    AB = ["Rice", "Logarithm", "Surface tension", "Gregor Mendel", "Greek mythology", "Jibanananda Das", "Hooghly river", "Black kite", "Tamil Nadu", "Kenya"]
    def head(k, y, cols):
        for x, t, c in cols: k.t(x, y, t, 27, c, True)
    def title():
        k = Card("", ""); k.S = []; k.t(960, 230, "The whole method with 10 samples", 62, NAVY, True); k.t(960, 300, "10 real questions, 10 real passages", 36, G); k.new()
        for i in range(10): k.box(460 + (i % 5) * 205, 390 + (i // 5) * 105, 180, 80, f"Q{i + 1}", "#2563EB", True, 34)
        k.new(); k.t(960, 690, "For understanding only. The real results use 411 questions.", 38, OR, True); return k
    def data():
        k = Card("Step 1: ten questions and ten passages", "Steps 1 to 4 use only these 10 passages.")
        head(k, 135, [(500, "Question", "#2563EB"), (1090, "In English", G), (1610, "Passage with the answer", TEAL)])
        for i, x in enumerate(R["samples"]):
            y = 160 + i * 65; k.r(90, y, 1740, 56, "#EFF6FF" if i % 2 == 0 else "#fff", rx=6); k.t(150, y + 39, f"Q{i + 1}", 29, "#2563EB", True); k.t(210, y + 39, x["question"], 29, INK, False, "start", BN); k.t(870, y + 38, EN[i], 27, G, a="start")
            k.t(1430, y + 39, f"P{i + 1}", 29, TEAL, True); k.t(1490, y + 38, AB[i], 27, a="start")
            if i % 2: k.new()
        return k
    def windex():
        k = Card("Step 2: the word index", "10 passages give 504 different terms. Three of them are shown.")
        k.box(110, 330, 300, 110, "10 passages", "#2563EB", True); k.arrow([(415, 385), (485, 385)], TEAL); k.box(500, 330, 270, 110, "Text analyzer", TEAL, True); k.t(635, 480, "cuts and shortens words", 25, G); k.new()
        for i, (t, en) in enumerate(zip(s1["terms"], ("rice", "scientific", "name"))):
            y = 190 + i * 200; k.arrow([(775, 385), (815, 385), (815, y + 45), (850, y + 45)], TEAL); k.box(862, y, 270, 90, t["term"], TEAL, True, 36, BN); k.t(997, y + 125, en, 25, G)
            for j, (p, c) in enumerate([(p, c) for p, c in enumerate(t["tf"]) if c]): k.box(1165 + j * 132, y + 5, 118, 80, f"P{p + 1}", TEAL, z=30); k.t(1224 + j * 132, y + 118, f"{c} time" + ("s" if c > 1 else ""), 23, G)
            k.new()
        return k
    def vindex():
        k = Card("Step 2: the vector index", "Real numbers of the model, rounded."); v = R["vectors"]["passage1"]
        k.box(120, 330, 300, 110, "P1: rice", "#2563EB", True); k.arrow([(425, 385), (500, 385)], PURPLE); k.box(515, 330, 270, 110, "mDPR model", PURPLE, True); k.new()
        k.arrow([(790, 385), (865, 385)], PURPLE)
        for i, x in enumerate(v): k.r(880 + i * 142, 340, 132, 90, "#EDE9FE", PURPLE, 2, 6); k.t(946 + i * 142, 398, f"{x:.2f}", 34, INK, True)
        k.t(1765, 398, "...", 40, PURPLE, True); k.t(1300, 480, "768 numbers for one passage", 30, PURPLE, True); k.new()
        k.box(520, 610, 880, 100, "10 passages = a table of 10 × 768 numbers in FAISS", PURPLE, z=32); return k
    def idfc():
        k = Card("Step 3: BM25, how rare is each word?", "The question is Q1: what is the scientific name of rice?"); k.t(960, 165, "IDF = ln( 1 + (10 − df + 0.5) ÷ (df + 0.5) )", 38, TEAL, True); k.t(960, 215, "df = in how many of the 10 passages is the word?", 28, G); k.new()
        for i, (t, en) in enumerate(zip(s1["terms"], ("rice", "scientific", "name"))):
            y = 280 + i * 150; d = t["df"]; k.box(140, y, 270, 90, t["term"], TEAL, True, 36, BN); k.t(275, y + 122, en, 25, G); k.t(560, y + 57, f"df = {d}", 34, INK, True); k.t(960, y + 57, f"ln(1 + {10 - d + .5} ÷ {d + .5}) =", 34); k.t(1240, y + 57, f3(t["idf"]), 38, OR, True); k.r(1330, y + 15, t["idf"] * 220, 60, "#F59E0B", rx=6); k.new()
        k.t(960, 770, "The rarest word counts most", 36, TEAL, True); return k
    def bm():
        k = Card("Step 3: BM25, score the passages", "tf = how often the word is in the passage. K grows with the length of the passage."); k.t(960, 150, "part = IDF × tf ÷ (tf + K)", 38, TEAL, True); k.new()
        for c, p in enumerate((0, 7)):
            x = 90 + c * 890; K = .9 * (.6 + .4 * ln[p] / avg); k.r(x, 190, 850, 470, "#F0FDFA", TEAL); k.t(x + 425, 240, f"P{p + 1}: {AB[p]}   (K = {f3(K)})", 32, TEAL, True)
            for i, (t, en) in enumerate(zip(s1["terms"], ("rice", "scientific", "name"))):
                y = 310 + i * 80; a = t["tf"][p]; k.t(x + 40, y, en, 31, INK, True, "start"); k.t(x + 460, y, f"{f3(t['idf'])} × {a} ÷ ({a} + {f3(K)})" if a else "not in this passage", 30, INK if a else G); k.t(x + 805, y, f3(t["part"][p]), 32, INK, True, "end")
            k.r(x + 40, 530, 770, 3, TEAL, rx=0); k.t(x + 40, 600, "Total", 36, TEAL, True, "start"); k.t(x + 805, 600, f3(s1["bm25_scores"][p]), 42, OR, True, "end"); k.new()
        k.t(960, 745, "BM25 list:  " + ",  ".join(f"{i}. P{p}" for i, p in enumerate(s1["bm25_list"], 1)), 36, INK, True); return k
    def md():
        k = Card("Step 3: mDPR, compare the numbers", "Rounded numbers. The model gives 768 numbers for each text."); v = R["vectors"]
        for r, (n, vec, c) in enumerate((("Q1", v["question1"], "#2563EB"), ("P1", v["passage1"], PURPLE))):
            k.t(180, 225 + r * 130, n, 42, c, True)
            for i, x in enumerate(vec): k.r(280 + i * 220, 170 + r * 130, 190, 84, "#EFF6FF" if r == 0 else "#EDE9FE", c, 2, 6); k.t(375 + i * 220, 224 + r * 130, f"{x:.2f}", 34, INK, True)
            k.t(1650, 224 + r * 130, "... 768", 32, G); k.new()
        for i, (a, b) in enumerate(zip(v["question1"], v["passage1"])): k.t(375 + i * 220, 440, f"{a * b:+.2f}".replace("-0.00", "0.00"), 34, OR, True)
        k.t(180, 440, "multiply", 28, OR, True); k.new(); k.t(960, 530, f"First six products: {v['first6']:.2f}.   All 768 added: {v['all768']:.2f}", 38, OR, True); k.new()
        top = s1["mdpr_list"][:4]; k.t(300, 650, "mDPR list:", 34, PURPLE, True)
        for i, p in enumerate(top): k.box(470 + i * 330, 600, 300, 80, f"{i + 1}. P{p}: {s1['mdpr_scores'][p - 1]:.1f}", PURPLE, i == 0, 32)
        k.new(); k.t(960, 770, "Both methods put P1 first and P8, the black kite, second", 32, INK, True); return k
    def mis():
        k = Card("Step 3: why the methods differ (question Q6)", "Ranks among all 297,265 passages of the study.")
        k.t(500, 160, "The question asks", 30, "#2563EB", True); k.box(150, 185, 700, 100, "জন্মস্থান কোথায়", "#2563EB", z=42, f=BN); k.t(500, 325, "where is the birthplace", 28, G); k.new()
        k.t(1420, 160, "The passage says", 30, TEAL, True); k.box(1070, 185, 700, 100, "বরিশাল শহরে জন্মগ্রহণ করেন", TEAL, z=38, f=BN); k.t(1420, 325, "was born in the city of Barishal", 28, G); k.t(960, 250, "≠", 70, "#B91C1C", True); k.new()
        k.box(230, 440, 640, 130, f"BM25: rank {qs[5]['bm25']['ranks'][0]}", TEAL, True, 48); k.t(550, 620, "the words are different", 32, G); k.new()
        k.box(1050, 440, 640, 130, f"mDPR: rank {qs[5]['mdpr']['ranks'][0]}", PURPLE, True, 48); k.t(1370, 620, "the meaning is the same", 32, G); return k
    def rrf():
        k = Card("Step 4: join the two lists", "Question Q1, the first four places."); k.t(960, 150, "RRF = 1 ÷ (60 + BM25 rank) + 1 ÷ (60 + mDPR rank)", 38, INDIGO, True); k.new()
        head(k, 240, [(270, "Passage", G), (560, "BM25 rank", TEAL), (820, "mDPR rank", PURPLE), (1160, "Calculation", INDIGO), (1540, "Score", OR)])
        for i, p in enumerate(s1["hybrid_list"][:4]):
            y = 270 + i * 110; a, b = s1["bm25_list"].index(p) + 1, s1["mdpr_list"].index(p) + 1; k.r(140, y, 1640, 92, "#FEF3C7" if p in (7, 10) else "#EEF2FF", rx=8); k.t(270, y + 60, f"P{p}", 40, INK, True); k.t(560, y + 60, str(a), 38, TEAL, True); k.t(820, y + 60, str(b), 38, PURPLE, True); k.t(1160, y + 60, f"1/{60 + a} + 1/{60 + b}", 36); k.t(1540, y + 60, f"{s1['rrf'][str(p)]:.5f}", 38, OR, True); k.new()
        k.t(960, 775, "P10 passes P7, because mDPR ranks it much higher", 34, INDIGO, True); return k
    def ndcg():
        k = Card("Step 5: how good is one list?", "Question Q3 with mDPR, among all 297,265 passages. It has 3 relevant passages."); q = qs[2]["mdpr"]
        for r in range(1, 11): on = r in q["ranks"]; k.box(135 + (r - 1) * 167, 150, 150, 90, str(r), PURPLE if on else "#CBD5E1", on, 36)
        k.t(960, 285, "The relevant passages are at ranks 2, 4 and 7", 30, PURPLE, True); k.new()
        k.t(150, 385, "Our list", 34, INK, True, "start")
        for i, r in enumerate(q["ranks"]): k.t(610 + i * 330, 385, f"1 ÷ log2({r + 1}) = {1 / math.log2(r + 1):.3f}", 32)
        k.t(1770, 385, "sum 1.395", 36, OR, True, "end"); k.new(); k.t(150, 475, "Best possible", 34, INK, True, "start")
        for i, r in enumerate((1, 2, 3)): k.t(610 + i * 330, 475, f"1 ÷ log2({r + 1}) = {1 / math.log2(r + 1):.3f}", 32)
        k.t(1770, 475, "sum 2.131", 36, OR, True, "end"); k.new(); k.box(510, 545, 900, 100, f"nDCG@10 = 1.395 ÷ 2.131 = {q['ndcg']:.3f}", PURPLE, True, 42); k.new()
        k.t(600, 745, "Recall@100 = 3 of 3 = 1.000", 34, INK, True); k.t(1320, 745, "MRR@10 = 1 ÷ 2 = 0.500", 34, INK, True); return k
    def scores():
        k = Card("Step 5: nDCG@10 for all 10 questions", "Real scores of the study. A darker colour means a better score.")
        for i in range(10): k.t(395 + i * 125, 170, f"Q{i + 1}", 32, "#2563EB", True)
        k.t(1690, 170, "Mean", 32, OR, True); k.new()
        for r, m in enumerate(M):
            y = 200 + r * 150; k.t(300, y + 72, N[m], 38, C[m], True, "end")
            for i, q in enumerate(qs):
                v = q[m]["ndcg"]; k.r(338 + i * 125, y, 115, 120, "#fff", "#CBD5E1", 1.5, 6); k.S.append(f'<rect x="{338 + i * 125}" y="{y}" width="115" height="120" rx="6" fill="{C[m]}" fill-opacity="{.08 + .92 * v:.2f}"/>'); k.t(395 + i * 125, y + 71, f"{v:.2f}", 34, "#fff" if v > .5 else INK, True)
            k.t(1690, y + 74, f3(mean[m]["ndcg"]), 44, OR, True); k.new()
        k.t(960, 735, "mDPR has the highest mean here. Is that clear, or is it luck?", 38, INK, True); return k
    def wil():
        k = Card("Step 6: Wilcoxon signed-rank test", "BM25 against mDPR. The rank here is the rank of a difference, not of a passage."); rows = [("Difference", 230), ("Rank of the size", 350), ("With its sign", 470)]
        for i in range(10): k.t(495 + i * 140, 165, f"Q{i + 1}", 32, "#2563EB", True)
        for r, (t, y) in enumerate(rows):
            k.t(395, y + 52, t, 30, INK, True, "end")
            for i, (d, rk) in enumerate(zip(w["diff"], w["ranks"])):
                c = "#9CA3AF" if not d else (PURPLE if d > 0 else TEAL); t2 = (f"{d:+.2f}" if d else "0") if r == 0 else ("–" if not rk else (f"{rk:g}" if r == 1 else ("+" if d > 0 else "−") + f"{rk:g}"))
                k.r(430 + i * 140, y, 130, 84, c if r == 2 and d else "#fff", c, 2, 6); k.t(495 + i * 140, y + 55, t2, 33, "#fff" if r == 2 and d else c, True)
            k.new()
        k.box(300, 620, 600, 100, f"Plus ranks: {w['plus']:g} (mDPR better)", PURPLE, True, 34); k.box(1020, 620, 600, 100, f"Minus ranks: {w['minus']:g} (BM25 better)", TEAL, True, 34); return k
    def luck():
        k = Card("Step 6: could it be luck?", "The study uses the same test on all 411 questions."); k.t(960, 175, "7 differences, and each could be plus or minus:  2 × 2 × 2 × 2 × 2 × 2 × 2 = 128 patterns", 34, INK, True); k.new()
        for i in range(128): on = i < w["as_extreme"]; k.r(400 + (i % 32) * 35, 215 + (i // 32) * 42, 29, 34, "#F59E0B" if on else "#E5E7EB", rx=4)
        k.t(960, 425, f"{w['as_extreme']} patterns are at least as one-sided as ours", 32, OR, True); k.new(); k.box(560, 470, 800, 100, f"p = {w['as_extreme']} ÷ 128 = {w['p']:.2f}", "#B45309", True, 46); k.new()
        k.box(180, 640, 740, 110, "10 questions: not clear", G, True, 38); k.box(1000, 640, 740, 110, "411 questions: p below 0.001", "#059669", True, 38); return k
    def cost():
        k = Card("Step 7: energy for the 10 questions", "Calculated: mean of the 10 real runs of each method × 10 questions.")
        for i, m in enumerate(M):
            y = 180 + i * 150; k.t(330, y + 62, N[m], 38, C[m], True, "end"); k.r(370, y, em[m] / em["hybrid"] * 950, 96, C[m], rx=6); k.t(385 + em[m] / em["hybrid"] * 950, y + 62, f"{em[m] * 10:.1f} J" + (f"   ({em[m] / em['bm25']:.1f} times)" if i else ""), 36, INK, True, "start"); k.new()
        k.box(330, 680, 1260, 100, f"BM25 to mDPR: {R['trade'][0]['extra_j']:.3f} J more per question, nDCG@10 +{R['trade'][0]['gain']:.3f}", OR, z=36); return k
    def feat():
        k = Card("Step 8: the router reads the question", "Question Q1. The word rarity comes from the full index."); F = R["router"][0]["features"]; k.box(110, 350, 430, 110, R["samples"][0]["question"], "#2563EB", z=33, f=BN); k.new()
        k.arrow([(545, 405), (625, 405)], PURPLE)
        for c, (t, col, L) in enumerate((("7 from the text", "#2563EB", [("characters", "n_chars"), ("words", "n_words"), ("mean word length", "avg_word_len"), ("digits", "n_digits"), ("Latin letters", "n_latin"), ("signs", "n_punct"), ("Bengali letters", "n_bengali")]), ("5 from word rarity", OR, [("mean", "idf_mean"), ("highest", "idf_max"), ("lowest", "idf_min"), ("spread", "idf_std"), ("sum", "idf_sum")]))):
            x = 650 + c * 600; k.r(x, 140, 560, 570, "#fff", col); k.t(x + 280, 195, t, 34, col, True)
            for i, (n, key) in enumerate(L): k.t(x + 45, 262 + i * 66, n, 31, INK, False, "start"); k.t(x + 515, 262 + i * 66, f"{F[key]:g}" if c == 0 else f"{F[key]:.2f}", 33, col, True, "end")
            k.new()
        return k
    def pick():
        k = Card("Step 8: the choices of the real router", "Naive Bayes of the study. A tick means it picked the best method."); rt = R["router"]
        for i in range(10): k.t(445 + i * 143, 170, f"Q{i + 1}", 32, "#2563EB", True)
        for r, (t, key) in enumerate((("Best method", "label"), ("Router's choice", "choice"))):
            y = 200 + r * 130; k.t(360, y + 60, t, 30, INK, True, "end")
            for i, x in enumerate(rt): k.box(378 + i * 143, y, 134, 92, N[x[key]], C[x[key]], True, 28)
            k.new()
        for i, x in enumerate(rt):
            if x["label"] == x["choice"]: x0 = 425 + i * 143; k.S.append(f'<path d="M{x0} 455 l14 16 l26 -34" fill="none" stroke="#059669" stroke-width="8" stroke-linecap="round"/>')
        k.new(); k.box(180, 540, 740, 100, f"Estimated: {R['router_total']['est_j']:.3f} J against {em['mdpr']:.3f} J", PURPLE, z=34); k.t(550, 685, "looks like a saving", 30, G); k.new()
        k.box(1000, 540, 740, 100, f"Measured: {em['router_nb']:.3f} J against {em['mdpr']:.3f} J", "#B91C1C", True, 34); k.t(1370, 685, "no saving, with all 411 questions", 30, G); return k
    def final():
        k = Card("All together", "nDCG@10: quality of the first ten. Recall@100: share of relevant passages found in the first 100."); st = {"bm25": ("0.508", "0.909"), "mdpr": ("0.686", "0.948"), "hybrid": ("0.686", "0.994")}
        head(k, 160, [(700 + i * 420, N[m], C[m]) for i, m in enumerate(M)])
        for r, (t, v) in enumerate((("nDCG@10, 10 samples", [f3(mean[m]["ndcg"]) for m in M]), ("nDCG@10, study", [st[m][0] for m in M]), ("Recall@100, study", [st[m][1] for m in M]), ("Energy per question", [f"{em[m]:.3f} J" for m in M]))):
            y = 190 + r * 115; k.r(80, y, 1760, 98, "#F1F5F9" if r == 0 else "#ECFDF5", rx=8); k.t(110, y + 62, t, 32, INK, True, "start"); [k.t(700 + i * 420, y + 64, x, 40, G if r == 0 else INK, True) for i, x in enumerate(v)]; k.new()
        k.t(960, 760, "10 samples show how it works. 411 questions show what is true.", 40, OR, True); return k
    return 8, [
     (0, "The whole method with 10 samples", "A small example, to understand every step", "This video walks through our whole method with only ten samples. We use ten real Bengali questions, and ten real passages. This is only for understanding. The real results of the study come from 411 questions.", title, []),
     (1, "The data", "Each question has one passage with the answer", "Step one is the data. Here are the ten questions. For example, question one asks for the scientific name of rice. Question six asks for the birthplace of the poet Jibanananda Das. Each question has one passage that people marked as a good answer. We picked these questions by hand, to show different cases.", data, []),
     (2, "The word index", "For every word: which passages contain it, and how often", "Step two builds two indexes. The first is the word index, for BM25. The text analyzer cuts the passages into words, and shortens them. Then it lists the passages for each word. The word for rice is only in passage one, eight times. The word for scientific is in three passages. And the word for name is in five.", windex, []),
     (2, "The vector index", "One passage becomes 768 numbers", "The second index is for mDPR. The model reads passage one, about rice, and turns it into 768 numbers. Here you see the first six. All ten passages give a table with ten rows and 768 columns.", vindex, []),
     (3, "BM25: rare words", "A rare word is worth more", "Step three is the search. We take question one, about rice. BM25 first asks how rare each word is. Rice is in one passage, so it gets a high value, almost two. Scientific is in three passages, and gets 1.1. Name is in five passages, and gets only 0.7. The rarest word counts most.", idfc, []),
     (3, "BM25: the score", "Add one part for each word of the question", "Now BM25 scores each passage. For each word, it multiplies the rarity by a number that grows with the word count. Then it adds the parts. Passage one, about rice, gets 2.717. Passage eight, about a bird, also has the words scientific and name, but not rice. It gets only 1.388. So passage one is first.", bm, []),
     (3, "mDPR: the score", "Multiply the two lists of numbers, then add", "mDPR does not look at words. The question also becomes 768 numbers. We multiply each number of the question with the same number of the passage. Then we add all the products. The total for passage one is 67.4, the highest of the ten. A higher total means that the meaning is closer.", md, []),
     (3, "Why the methods differ", "Same meaning, different words", "With ten passages, the search is easy, and all methods find the answer. But look at question six in the full collection. The question asks for the birthplace. The passage says that he was born in Barishal. The words are different. BM25 puts this passage at rank 45. mDPR understands the meaning, and puts it at rank one.", mis, []),
     (4, "The hybrid", "Only the ranks are used, not the scores", "Step four joins the two lists. For each list, a passage gets one divided by sixty plus its rank. Passage one is first in both lists, so it stays first. Now look at passages ten and seven. BM25 prefers passage seven. But mDPR ranks passage ten much higher. After adding, passage ten wins.", rrf, []),
     (5, "Quality of one list", "Early ranks give more points", "Step five measures quality. From here on, we use the full collection of the study. Question three has three good passages, and mDPR found them at ranks two, four and seven. Each one gives points, and early ranks give more points. The sum is 1.395. A perfect list would get 2.131. We divide the two numbers, and get an nDCG at ten of 0.655.", ndcg, []),
     (5, "Quality of all 10 questions", "Every method has strong and weak questions", "We do this for all ten questions and all three methods. BM25 has a mean of 0.561. mDPR has 0.755. And the hybrid has 0.728. Question ten is hard for everybody, and gets zero. mDPR looks best here. But is that clear, or is it only luck?", scores, []),
     (6, "The Wilcoxon test", "Rank the differences, then give the sign back", "Step six is the Wilcoxon signed-rank test. First, we take the difference between mDPR and BM25 for each question. Three questions have no difference, so we leave them out. Then we rank the differences by size. The smallest gets rank one. Then each rank gets its sign back. Plus means that mDPR was better. The plus ranks add up to 21, and the minus ranks to 7.", wil, []),
     (6, "Could it be luck?", "With 10 questions, we cannot say", "If it were only luck, each sign could be plus or minus. For seven differences, that gives 128 patterns. 36 of them are at least as one-sided as ours. So the p value is 36 divided by 128. That is 0.28, and it is much too high. With ten questions, we cannot say that mDPR is better. With all 411 questions, the difference is clear.", luck, []),
     (7, "Energy: one real run", "Net energy = measured energy − idle energy", "Step seven is the energy. One search is too short to measure alone. So we measure all 411 questions together. This is one real run of mDPR. The processor used about 750 joules. We subtract about 52 joules, which the laptop uses when it does nothing. Then we divide by 411. That is 1.7 joules for each question.", card_energy, []),
     (7, "Energy for our 10 questions", "Better quality costs more energy", "For our ten questions, BM25 would need about 3 joules. mDPR would need about 17, and the hybrid about 23. So mDPR gives better results here, but it needs 5.9 times the energy of BM25. This is the trade-off that we study.", cost, []),
     (8, "Router: the features", "12 numbers describe each question", "Step eight is the query router. Can a small model pick the best method before the search? First, it describes the question with twelve numbers. Seven come from the text, such as the number of words. Five show how rare the words are.", feat, []),
     (8, "Router: learning and testing", "The model is always tested on questions it has not seen", "The model learns from some questions, and is tested on the others. With five parts, our ten questions would give eight for learning, and two for testing. In the study, all 411 questions are split in the same way, and this is repeated five times.", card_folds, []),
     (8, "Router: the choices", "An estimate must be checked by measuring", "Here are the choices of the real router for our ten questions. It picked the best method for four of them. Its choices look like a small saving of energy. But in the real measurement, with all 411 questions, the router used 1.716 joules, and mDPR used 1.705. So there was no saving.", pick, []),
     (8, "All together", "BM25: lowest energy. mDPR: good top results. Hybrid: finds the most", "Now everything comes together. The ten samples show how each step works. But only the full study shows what is true. There, BM25 uses the least energy. mDPR gives much better first results. The hybrid finds the most good passages in the first hundred, but it also uses the most energy. The best choice depends on what you need. Thank you for watching.", final, [])]
# ---------------------------------------------------------------- fourth video: the whole research as a presentation (all numbers are from the paper)
def steps_research(n):
    G, OR, GR, RED, BL = "#6B7280", "#B45309", "#059669", "#B91C1C", "#2563EB"; C = [TEAL, PURPLE, INDIGO]; N = ["BM25", "mDPR", "Hybrid"]
    def points(t, rows, note="", c=NAVY, z=34):              # numbered lines, one brick each: (short title, line)
        def f():
            k = Card(t, note); h = min(130, 660 // len(rows))
            for i, (a, b) in enumerate(rows):
                y = 130 + i * h; k.r(120, y, 1680, h - 16, "#F8FAFC", "#CBD5E1", 2, 10); k.dot(185, y + (h - 16) / 2, 30, c); k.t(185, y + (h - 16) / 2 + 11, str(i + 1), 32, "#fff", True)
                k.t(245, y + (h - 16) / 2 + 11, a, z, c, True, "start"); k.t(690, y + (h - 16) / 2 + 11, b, z - 3, a="start"); k.new()
            return k
        return f
    def bars(t, note, rows, unit="", foot="", dec=3, top=None):   # rows: (name, value, label, colour)
        def f():
            k = Card(t, note); m = top or max(r[1] for r in rows); h = min(150, 520 // len(rows))
            for i, (a, v, l, c) in enumerate(rows):
                y = 150 + i * h; k.t(480, y + h * .42 + 8, a, 34, c, True, "end"); k.r(510, y, max(4, v / m * 850), h * .72, c, rx=5); k.t(530 + max(4, v / m * 850), y + h * .42 + 8, l, 33, INK, True, "start"); k.new()
            if foot: k.t(960, 750, foot, 36, OR, True)
            return k
        return f
    def table(t, note, head, rows, xs, hot=(), foot=""):
        def f():
            k = Card(t, note); h = min(104, 540 // len(rows))
            for x, a in zip(xs, head): k.t(x, 145, a, 30, G, True)
            for i, r in enumerate(rows):
                y = 170 + i * h; k.r(80, y, 1760, h - 12, "#FEF3C7" if i in hot else "#F8FAFC", rx=8)
                for j, (x, a) in enumerate(zip(xs, r)): k.t(x if j else 110, y + h / 2 + 5, a, 32, INK, j == 0 or i in hot, "middle" if j else "start")
                k.new()
            if foot: k.t(960, 775, foot, 36, OR, True)
            return k
        return f
    def title():
        k = Card("", ""); k.S = []; k.t(960, 200, "Energy-Effectiveness Trade-offs", 66, NAVY, True); k.t(960, 280, "in Bengali Information Retrieval", 66, NAVY, True); k.t(960, 350, "A controlled evaluation of sparse, dense and hybrid retrieval", 34, G); k.new()
        for i in range(3): k.box(360 + i * 410, 430, 380, 100, N[i], C[i], True, 36)
        k.new(); k.t(960, 660, "Jasmin Sultana Shimu", 40, INK, True); k.t(960, 715, "Department of Computer Science and Engineering", 30, G); k.t(960, 760, "United International University, Dhaka", 30, G); return k
    def what():
        k = Card("What is information retrieval?", "")
        k.box(100, 330, 400, 130, "A question", BL, True, 38); k.new(); k.arrow([(510, 395), (640, 395)]); k.box(655, 330, 460, 130, "Search system", NAVY, True, 38); k.t(885, 520, "looks through many passages", 28, G); k.new(); k.arrow([(1125, 395), (1255, 395)])
        for i, w in enumerate((520, 450, 380, 310)): k.r(1275, 280 + i * 65, w, 50, [GR, "#6EE7B7", "#A7F3D0", "#D1FAE5"][i], rx=8); k.t(1295, 316 + i * 65, f"{i + 1}.", 30, INK, True, "start")
        k.t(1535, 590, "best passages first", 32, GR, True); return k
    def cost():
        k = Card("Better search needs more work", "")
        for i, (a, b, c) in enumerate((("Read every passage", "with a neural model", PURPLE), ("Store a large index", "768 numbers per passage", PURPLE), ("Search twice", "for the hybrid", INDIGO))): k.box(110 + i * 580, 190, 540, 120, a, c, True, 38); k.t(380 + i * 580, 360, b, 30, G); k.new()
        k.arrow([(960, 400), (960, 490)], INK); k.box(560, 505, 800, 120, "More work = more energy", OR, True, 46); k.new(); k.t(960, 730, "But how much more, and is it worth it?", 42, NAVY, True); return k
    def problem():
        k = Card("The problem", "Among the 12 studies reviewed in the paper.")
        k.t(960, 175, "A developer wants Bengali search on a small computer", 36, INK, True); k.new()
        k.r(180, 240, 740, 330, "#ECFDF5", GR); k.t(550, 310, "Which method ranks better?", 38, GR, True); k.t(550, 400, "Known", 60, GR, True); k.t(550, 480, "MIRACL reports quality", 30, G); k.new()
        k.r(1000, 240, 740, 330, "#FEF2F2", RED); k.t(1370, 310, "How much energy does it cost?", 38, RED, True); k.t(1370, 400, "Not known", 60, RED, True); k.t(1370, 480, "not measured in the reviewed studies", 30, G); k.new()
        k.t(960, 690, "Is better quality worth the extra energy?", 46, OR, True); return k
    def gap():
        k = Card("The research gap", "Examples from the related work.")
        for x, t in ((1130, "Quality"), (1370, "Energy"), (1610, "Bengali")): k.t(x, 160, t, 34, NAVY, True)
        for i, (t, v) in enumerate((("MIRACL benchmark (Zhang et al.)", (1, 0, 1)), ("Bangla search engine (Das et al.)", (1, 0, 1)), ("Green IR (Scells et al.)", (1, 1, 0)), ("Energy saving in RAG (Guo et al.)", (1, 1, 0)), ("This study", (1, 1, 1)))):
            y = 190 + i * 105; k.r(150, y, 1620, 90, "#FEF3C7" if i == 4 else "#F8FAFC", rx=8); k.t(190, y + 57, t, 34, INK, i == 4, "start")
            for x, o in zip((1130, 1370, 1610), v):
                if o: k.S.append(f'<path d="M{x - 20} {y + 45} l14 16 l28 -36" fill="none" stroke="{GR}" stroke-width="8" stroke-linecap="round"/>')
                else: k.t(x, y + 58, "–", 40, "#9CA3AF", True)
            k.new()
        return k
    def fix():
        k = Card("A problem we found and repaired", "Only the repeated runs are reported.")
        k.r(110, 160, 800, 340, "#FEF2F2", RED); k.t(510, 220, "First session: not fair", 38, RED, True); k.t(510, 310, "mDPR: 12 threads", 38); k.t(510, 380, "Hybrid and router: 6 threads", 38); k.t(510, 455, "the router looked better than it was", 28, G); k.new()
        k.arrow([(920, 330), (1000, 330)]); k.r(1010, 160, 800, 340, "#ECFDF5", GR); k.t(1410, 220, "Repeated: fair", 38, GR, True); k.t(1410, 310, "6 threads for every method", 38); k.t(1410, 380, "All 40 runs measured again", 38); k.new()
        k.box(410, 600, 1100, 110, "Timing test before the repeat: 3.6% apart", GR, z=38); return k
    def ci(t, vals, lo, hi, labels, foot, note):
        def f():
            k = Card(t, note); X = lambda v: 420 + (v - lo) / (hi - lo) * 1200; step = .05; v = lo
            while v <= hi + 1e-9: k.r(X(v), 165, 1.5, 440, "#E5E7EB", rx=0); k.t(X(v), 645, f"{v:.2f}", 27, G); v += step
            k.new()
            for i, (m, a, b) in enumerate(vals): y = 230 + i * 145; k.t(370, y + 12, N[i], 38, C[i], True, "end"); k.r(X(a), y - 4, X(b) - X(a), 8, C[i], rx=4); k.r(X(a) - 3, y - 20, 6, 40, C[i], rx=2); k.r(X(b) - 3, y - 20, 6, 40, C[i], rx=2); k.dot(X(m), y, 20, C[i], "#fff", 3); k.t(X(m), y - 36, f"{m:.3f}", 36, C[i], True); k.new()
            k.t(960, 750, foot, 36, OR, True); return k
        return f
    def pval():
        k = Card("How do we know it is not luck?", "Tests: Wilcoxon for quality, Mann–Whitney for energy and time. Holm correction for three pairs.")
        k.t(960, 160, "The p value: how often would luck alone give a difference this big?", 36, INK, True); k.new()
        k.box(180, 240, 740, 120, "p below 0.05", GR, True, 44); k.t(550, 420, "luck is a poor explanation", 34, INK); k.t(550, 470, "we say: a clear difference", 34, GR, True); k.new()
        k.box(1000, 240, 740, 120, "p above 0.05", G, True, 44); k.t(1370, 420, "it could be luck", 34, INK); k.t(1370, 470, "we say: no clear difference", 34, G, True); k.new()
        k.box(360, 590, 1200, 110, "“No clear difference” does not mean “equal”", OR, z=40); return k
    def scatter():
        k = Card("Quality against energy", "nDCG@10 and net energy per question, means of the study."); X = lambda e: 330 + e / 2.5 * 1300; Y = lambda q: 660 - (q - .45) / .3 * 480
        k.r(330, 170, 4, 490, INK, rx=0); k.r(330, 658, 1330, 4, INK, rx=0); k.t(1000, 750, "Energy per question (J)", 32, G, True); k.t(330, 145, "nDCG@10", 32, G, True)
        for e in (0, .5, 1, 1.5, 2, 2.5): k.t(X(e), 700, f"{e:g}", 27, G)
        for q in (.5, .6, .7): k.r(330, Y(q), 1330, 1.5, "#E5E7EB", rx=0); k.t(305, Y(q) + 9, f"{q:.1f}", 27, G, a="end")
        k.new()
        for i, (e, q, dy) in enumerate(((.291, .508, -45), (1.705, .686, -45), (2.286, .686, -45))): k.dot(X(e), Y(q), 26, C[i], "#fff", 3); k.t(X(e), Y(q) + dy, N[i], 36, C[i], True); k.t(X(e), Y(q) + 65, f"{e:.3f} J", 29, INK, True); k.new()
        k.S.append(f'<path d="M{X(.291) + 40} {Y(.508) - 14} L{X(1.705) - 45} {Y(.686) + 16}" stroke="{GR}" stroke-width="5" fill="none" marker-end="url(#m059669)"/>'); k.t(X(1.0) - 150, Y(.62) - 20, "large gain", 32, GR, True); k.new()
        k.S.append(f'<path d="M{X(1.705) + 40} {Y(.686)} L{X(2.286) - 40} {Y(.686)}" stroke="{RED}" stroke-width="5" fill="none" marker-end="url(#mB91C1C)"/>'); k.t(X(2.0), Y(.686) - 95, "no clear gain", 32, RED, True); return k
    def time_energy():
        k = Card("Time does not show the whole cost", "mDPR compared with BM25.")
        k.t(480, 265, "Time", 40, INK, True, "end"); k.r(520, 200, 480, 110, "#94A3B8", rx=6); k.t(1025, 268, "3.0 times", 42, INK, True, "start"); k.new()
        k.t(480, 435, "Energy", 40, INK, True, "end"); k.r(520, 370, 944, 110, "#F59E0B", rx=6); k.t(1490, 438, "5.9 times", 42, INK, True, "start"); k.new()
        k.box(320, 590, 1280, 110, "Why? mDPR also draws more power: 22.0 W against 12.0 W", OR, z=38); return k
    def router():
        k = Card("RQ5: the query router", "Naive Bayes, selected from seven models. Mann–Whitney test, p = 0.43.")
        k.r(110, 160, 800, 330, "#F5F3FF", PURPLE); k.t(510, 230, "Estimated from its choices", 36, PURPLE, True); k.t(510, 350, "4.4% saving", 66, PURPLE, True); k.t(510, 440, "nDCG@10 stays at 0.686", 32, G); k.new()
        k.arrow([(920, 325), (1000, 325)]); k.r(1010, 160, 800, 330, "#FEF2F2", RED); k.t(1410, 230, "Measured with 10 real runs", 36, RED, True); k.t(1410, 350, "No saving", 66, RED, True); k.t(1410, 440, "1.716 J against 1.705 J", 32, G); k.new()
        k.box(260, 590, 1400, 110, "It sent 88% of the questions to mDPR and only 7% to BM25", OR, z=38); return k
    def choose():
        k = Card("RQ4: which method should you use?", "No single method is best for every need.")
        for i, (a, b, c) in enumerate((("Lowest energy", "0.291 J per question", "small computers"), ("Good top results", "nDCG@10: 0.686", "first ten matter most"), ("Find the most", "Recall@100: 0.994", "a later step reads 100"))):
            x = 110 + i * 580; k.r(x, 170, 540, 480, "#F8FAFC", C[i], 4); k.box(x, 170, 540, 110, N[i], C[i], True, 46); k.t(x + 270, 375, a, 42, INK, True); k.t(x + 270, 470, b, 34, C[i], True); k.t(x + 270, 560, c, 32, G); k.new()
        return k
    def compare():
        k = Card("Comparison with earlier work", "nDCG@10 on Bengali MIRACL. Published values are from the MIRACL paper.")
        k.t(480, 160, "Published, without fine-tuning", 34, G, True); k.t(1440, 160, "This study, fine-tuned mDPR", 34, NAVY, True); k.new()
        for s, vs in enumerate(((.508, .443, .654), (.508, .686, .686))):
            for i, v in enumerate(vs): h = v * 520; x = 170 + s * 960 + i * 220; k.r(x, 620 - h, 180, h, C[i], rx=6); k.t(x + 90, 600 - h, f"{v:.3f}", 36, INK, True); k.t(x + 90, 665, N[i], 32, C[i], True)
            k.new()
        k.t(960, 765, "With the tuned model, adding BM25 gave no clear gain in nDCG@10", 36, OR, True); return k
    def thanks():
        k = Card("", ""); k.S = []; k.t(960, 230, "Is better quality worth the extra energy?", 54, OR, True); k.new()
        k.box(260, 330, 1400, 110, "First ten results: large gain with mDPR, no clear extra gain with the hybrid", PURPLE, z=34); k.box(260, 470, 1400, 110, "To find nearly everything: the hybrid can be worth it", INDIGO, z=34); k.new(); k.t(960, 730, "Thank you for watching", 60, NAVY, True); return k
    ten = steps_ten(None)[1]; pipe = steps_pipeline(n)[1]
    def renamed(f, old, new):                                # the same slide with another title
        def g():
            k = f(); assert old in k.S[0]; k.S[0] = k.S[0].replace(old, new); return k
        return g
    mis = renamed(ten[7][4], "Step 3: why the methods differ (question Q6)", "The weakness of matching words"); nd = renamed(ten[9][4], "Step 5: how good is one list?", "How to read nDCG@10")
    method = [(3, *s[1:]) for s in pipe[1:18]]; method[0] = (*method[0][:3], "Part three is the method. It has seven steps, and we will build the picture step by step. " + method[0][3], *method[0][4:])
    whole = (3, "The whole method", "Data, indexes, search, measurement, evaluation, router and findings", "Step seven brings everything together in the findings. This is the whole method in one picture. The data are used once to build two indexes. Each question goes to three search methods. We measure the energy and the quality. The router learns from these results. And together they answer our research questions.", (0, 0, 1200, 1150), pipe[18][5])
    return 8, [
     (0, "The whole research", "Energy and quality in Bengali search", "Welcome. This video presents our whole research, from the problem to the conclusion. The topic is energy and quality in Bengali search. We will go through eight parts: the problem, the gap and our questions, the method, how we built it, the results, what they mean, the limits, and the conclusion with future work.", title, []),
     (1, "Background", "A search system returns the passages that best answer a question", "Part one is the problem. Let us start with the basics. Information retrieval means finding the right texts for a question. A person asks a question. The search system looks through many passages. Then it returns a list, with the best passages first. A search engine works like this.", what, []),
     (1, "Background: search by words", "Simple and fast, but it depends on shared words", "For many years, the standard way has been to match words. The best known method is BM25. It is simple and fast, and it needs no neural model. But it has a weakness. Look at this real question from our data. It asks for the birthplace of a poet. The passage says that he was born in Barishal. The words are different, so BM25 puts the right passage only at rank 45. A neural model compares the meaning, and finds it at rank one.", mis, []),
     (1, "Motivation", "Neural search does more work for each question", "So why not always use a neural model? Because it does more work. The model must read every passage. It must store a large index. And a hybrid system even runs two searches for each question. More work needs more energy. But how much more? And is it worth it?", cost, []),
     (1, "The problem", "For Bengali, the quality was known, but not the energy", "This matters for Bengali. Bengali still has few datasets and tools, compared with English. And a search system may have to run on a small computer. A developer can read which method gives better results. But none of the studies we reviewed measured how much energy it costs. So the developer cannot decide if better quality is worth the extra energy.", problem, []),
     (2, "The research gap", "No reviewed study measured both quality and energy for Bengali search", "Part two is the gap. We reviewed twelve studies. The Bengali studies report quality, but no energy. The energy studies report energy, but not for Bengali. None of the reviewed studies measures both for Bengali search. Our study does.", gap, []),
     (2, "Research questions", "Five questions guide the study", "Our goal is to find out if more computing improves Bengali search enough to justify its energy. We ask five questions. One: how good is each method? Two: how much energy does each method use? Three: is the hybrid worth its extra energy? Four: which method has the best balance? And five: can a small model choose a method for each question, and save energy?", points("Five research questions", [("Quality", "How well do the three methods work on Bengali?"), ("Energy", "How much energy for indexing and for questions?"), ("Hybrid", "Is it good enough to justify its extra energy?"), ("Balance", "Which method balances quality and energy best?"), ("Router", "Can a small model choose, and save energy?")]), []),
     (2, "Contributions", "Existing methods, brought together in one controlled test", "We did not invent a new search method. What is new is one controlled test for Bengali. First, we compare three methods on the same data and the same laptop, with quality and energy. Second, we report the energy for building and for searching separately. Third, we show what each gain in quality costs, with statistical tests. And fourth, we test seven query routers, and measure the selected one.", points("Four contributions", [("Fair comparison", "Three methods, same data, same laptop"), ("Separate energy", "Building the index, and answering questions"), ("Cost of quality", "Extra energy for each gain, with tests"), ("Query router", "Seven models compared, the best one measured")], c=TEAL), []),
     *method, whole,
     (4, "Implementation", "Everything was measured on one laptop", "Part four is how we built it. Everything was measured on one laptop, with a six core processor and 16 gigabytes of memory. Linux perf reads the energy. Pyserini runs BM25. PyTorch runs the neural model. FAISS searches the vectors. And scikit-learn gives us the seven router models. The charger was always connected, and other programs were closed.", points("Tools", [("Laptop", "AMD Ryzen 5 7430U, 16 GB memory, Ubuntu 24.04"), ("Linux perf", "reads the energy of the processor"), ("Pyserini", "runs BM25 with a Bengali analyzer"), ("PyTorch", "runs the mDPR model"), ("FAISS", "searches in the vectors"), ("scikit-learn", "seven router models")]), []),
     (4, "A problem we repaired", "Unequal threads made mDPR look more costly than it is", "During the work, we found a problem. In a first session, mDPR searched with twelve threads, but the hybrid and the router used only six. This was not fair. We noticed it, because the router seemed to save more energy than its choices could explain. So we set six threads for every method, and measured all forty runs again. Only the new runs are reported.", fix, []),
     (4, "Speed and size", "BM25 is the fastest and the smallest", "Here is how the methods run. BM25 answers a question in about 28 milliseconds. mDPR needs 83, and the hybrid 115. Even the slowest method needs less than 0.12 seconds. mDPR also draws more power. And its index is about three times as large as the index of BM25. The hybrid needs both indexes.", table("Runtime performance", "Mean of 10 runs per method.", ["", *N], [["Time per question", "27.9 ms", "83.4 ms", "114.6 ms"], ["Questions per second", "35.8", "12.0", "8.7"], ["Processor power", "12.0 W", "22.0 W", "21.5 W"], ["Index size", "291 MB", "916 MB", "1,207 MB"]], (300, 860, 1230, 1600)), []),
     (5, "How to read the quality score", "Good passages near the top give more points", "Part five is the results. First, how do we read the main score, nDCG at ten? Here is a real example. A question has three good passages. The method found them at ranks two, four and seven. Early ranks give more points. The sum is 1.395. A perfect list would get 2.131. So the score is 0.655. One is perfect, and zero means that no good passage is in the first ten.", nd, []),
     (5, "RQ1: the first ten results", "mDPR and hybrid are clearly better than BM25", "Question one: how good are the methods? BM25 gets 0.508. mDPR and the hybrid both get 0.686. The lines show the 95 percent intervals. The interval of BM25 is far away from the other two. So both neural methods rank Bengali passages clearly better. But mDPR and the hybrid are almost the same.", ci("nDCG@10: quality of the first ten", [(.508, .474, .542), (.686, .655, .717), (.686, .657, .716)], .45, .75, "", "Both neural methods beat BM25 (p below 0.001)", "Lines show 95% confidence intervals. 411 questions."), []),
     (5, "RQ1: the first hundred results", "The hybrid finds almost all good passages", "The second main measure is recall at 100. It shows how many of the good passages are found in the first hundred. BM25 finds 91 percent. mDPR finds 95 percent. And the hybrid finds 99 percent. Here the hybrid is clearly better than mDPR. It found more good passages for 36 questions, and fewer for none.", ci("Recall@100: how many good passages are found", [(.909, .885, .933), (.948, .929, .966), (.994, .988, 1.0)], .85, 1.0, "", "The hybrid is clearly better than mDPR (p below 0.001)", "Lines show 95% confidence intervals. 411 questions."), []),
     (5, "Clear, or only luck?", "A small p value means that luck is a poor explanation", "How do we know that a difference is not luck? We use statistical tests. The p value tells us how often luck alone would give a difference this big. If p is below 0.05, luck is a poor explanation, and we say that the difference is clear. If it is above, it could be luck. For mDPR and the hybrid in the first ten, p is 0.43. So there is no clear difference. But this does not prove that they are equal.", pval, []),
     (5, "RQ2: energy per question", "mDPR uses 5.9 times, and the hybrid 7.9 times, the energy of BM25", "Question two: how much energy? BM25 uses 0.291 joules for each question. mDPR uses 1.705 joules, which is 5.9 times as much. The hybrid uses 2.286 joules, which is 7.9 times as much. It uses 34 percent more than mDPR.", bars("Net energy per question", "Mean of 10 runs per method. The idle energy is already subtracted.", [("BM25", .291, "0.291 J", TEAL), ("mDPR", 1.705, "1.705 J  (5.9 times)", PURPLE), ("Hybrid", 2.286, "2.286 J  (7.9 times)", INDIGO)], foot="All pairs differ clearly (p below 0.001)"), []),
     (5, "RQ2: energy to build", "Encoding all passages once is the largest cost", "Building the indexes is done only once, but the costs are very different. The BM25 index needs 271 joules. For mDPR, the model must first encode all passages. On the laptop, this would need an estimated 567 thousand joules, and about eight hours. That is about as much energy as 332 thousand mDPR questions.", table("One-time cost of building", "The encoding values are estimated from 5,000 random passages. The energy of the Kaggle GPU is not included.", ["", "Energy", "Time"], [["BM25 index", "270.8 J", "23.2 seconds"], ["Encoding for mDPR (estimated)", "567,000 J", "8.0 hours"], ["FAISS index", "10.6 J", "3.3 seconds"]], (300, 1050, 1540), hot=(1,), foot="Encoding = the energy of about 332,000 mDPR questions"), []),
     (5, "RQ3 and RQ4: the trade-off", "The first step up brings a large gain, the second no clear gain in the first ten", "Questions three and four are about the trade-off. In this picture, higher is better, and further right costs more energy. From BM25 to mDPR, the quality rises a lot, and the energy rises too. From mDPR to the hybrid, the energy rises again, but the quality of the first ten stays the same. So for the first ten results, we have no evidence that the hybrid is worth its extra energy.", scatter, []),
     (5, "RQ5: the router", "The estimate promised a saving, the measurement did not confirm it", "Question five is the router. Can a small model save energy by choosing a method for each question? From its choices, we estimated a saving of 4.4 percent. But when we measured it, there was no saving. It kept the quality of mDPR. But it sent 88 percent of the questions to mDPR, so little could be saved. And each of these questions took about three milliseconds longer in the router program. This used up the gain.", router, []),
     (6, "What it means: time and energy", "If we measured only time, part of the cost would stay hidden", "Part six is what the results mean. The first lesson is about time. mDPR takes 3 times as long as BM25. But it uses 5.9 times the energy, because it also draws more power. So a study that measures only time would hide a part of the cost.", time_energy, []),
     (6, "What it means: large numbers of questions", "Small for one laptop, but the gap grows with use", "Is this a lot of energy? For one question, no. We calculated it for one million questions. BM25 would use about 0.08 kilowatt hours. mDPR would use 0.47, and the hybrid 0.64. These amounts are small for one laptop. But the gap grows when many people use the system.", bars("Energy for one million questions", "Calculated from the measured values. Processor only.", [("BM25", .08, "0.08 kWh", TEAL), ("mDPR", .47, "0.47 kWh", PURPLE), ("Hybrid", .64, "0.64 kWh", INDIGO)]), []),
     (6, "What it means: earlier work", "Fine-tuning on Bengali may change the role of BM25", "How does this fit with earlier work? In the MIRACL paper, mDPR was not tuned for Bengali. There, mDPR alone was weaker than BM25, and joining both helped a lot. We used a version that was tuned on Bengali. It is strong alone, and adding BM25 does not clearly improve the first ten. But it still helps to find more passages in the first hundred. This suggests that tuning matters, but we did not run the untuned model ourselves.", compare, []),
     (6, "What it means: which method to choose", "The choice depends on the need", "So which method should you use? It depends on the need. BM25 is for a system that must use as little energy as possible. mDPR is for a system where the first ten results matter most. And the hybrid is for a system that must find nearly all good passages, for example when a later step reads the first hundred.", choose, []),
     (7, "Limitations", "What this study cannot show", "Part seven is the limits. Every study has them. We used one dataset with 411 questions, which is few for training a router. We measured only the processor, not the whole laptop, and we did not check the readings with a power meter. The energy of encoding is an estimate. And we tested one neural model, one way of joining, and one laptop. Other systems may give different numbers.", points("Limitations", [("Data", "One dataset with 411 questions"), ("Energy", "Processor only, no check with a power meter"), ("Estimates", "Encoding energy comes from 5,000 passages"), ("Models", "One dense model and one way of joining"), ("Hardware", "One laptop")], c=OR), []),
     (8, "Conclusion", "Better quality has a price, and the price can now be read", "Part eight is the conclusion. We added energy figures to a Bengali comparison that had only quality scores. Both neural methods are clearly better than BM25, but they use 5.9 and 7.9 times its energy. The hybrid finds more passages in the first hundred, but it is not clearly better in the order of the first ten. The router saved no energy. And we learned two lessons: time alone hides a part of the cost, and an estimated saving should be checked by measuring.", points("Conclusion", [("Quality", "mDPR and hybrid clearly beat BM25"), ("Price", "5.9 and 7.9 times the energy of BM25"), ("Hybrid", "Finds more in 100, order of ten not clearly better"), ("Router", "Keeps the quality of mDPR, saves no energy"), ("Lesson", "Measure energy. Time and estimates are not enough")], c=GR), []),
     (8, "Future work", "Better checks, more systems, better routers", "What can come next? Future work can check the readings with a power meter. It can repeat the test on other computers, and on other Bengali datasets. It can test more neural models, and smaller vectors, which need less storage. And it can train the router with more questions.", points("Future work", [("Power meter", "Check the energy readings from outside"), ("More systems", "Other computers and other Bengali datasets"), ("More models", "Test other dense models"), ("Smaller vectors", "Less to store and to compare"), ("Better routers", "Train with more questions")], c=INDIGO), []),
     (8, "Final answer", "It depends on what you need", "So, is better quality worth the extra energy? For the first ten results, mDPR gives a large gain for its energy, but the hybrid adds no clear gain. If you must find nearly everything, the hybrid can be worth it. And if energy matters most, BM25 is still a good choice. Thank you for watching.", thanks, [])]
W2 = 1240
SAY = [("nDCG at ten", "N D C G at ten"), ("mDPR", "M D P R"), ("BM25", "B M twenty-five"), ("RRF", "R R F"), ("FAISS", "face"), ("MIRACL", "miracle"), ("GPU", "G P U"), (" k ", " K ")]

# ---------------------------------------------------------------- pictures
def chrome(args): return subprocess.run(["google-chrome", "--headless", "--disable-gpu", "--no-first-run", "--hide-scrollbars", *args], check=True, capture_output=True, text=True).stdout
def markers(S):
    cs = set(re.findall(r"url\(#[am]([0-9A-F]{6})\)", " ".join(S)))
    return "".join(f'<marker id="m{c}" markerUnits="userSpaceOnUse" markerWidth="22" markerHeight="20" refX="16" refY="9" orient="auto"><path d="M0 0 L18 9 L0 18 z" fill="#{c}"/></marker>' for c in cs)
def svg(S, W, H, defs, ids=False):
    body = "".join(f'<g id="e{i}">{s}</g>' for i, s in enumerate(S)) if ids else "\n".join(S)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Liberation Sans, Arial, sans-serif"><defs>{defs}</defs><rect width="{W}" height="{H}" fill="#fff"/>{body}</svg>'
def boxes(S, W, H, defs):
    p = f"{WORK}/measure{os.getpid()}.html"
    js = "const o=[];document.querySelectorAll('g[id^=e]').forEach(g=>{const r=g.getBoundingClientRect();o.push([r.left,r.top,r.right,r.bottom])});document.body.innerHTML='<pre>'+JSON.stringify(o)+'</pre>'"
    open(p, "w", encoding="utf-8").write(f'<meta charset="utf-8"><style>body{{margin:0}}</style><body>{svg(S, W, H, defs, True)}<script>{js}</script>')
    out = chrome([f"--user-data-dir={WORK}/u_m{os.getpid()}", "--dump-dom", "file://" + p]); return json.loads(html.unescape(re.search(r"<pre>(.*?)</pre>", out, re.S)[1]))
def bricks(S, B, idx, most=8):
    """Split the pieces of one step into bricks: a piece that lies inside the first piece of the open brick joins it."""
    out = []; total = max((B[i][2] - B[i][0]) * (B[i][3] - B[i][1]) for i in idx)
    for i in idx:
        a = B[i]; big = (a[2] - a[0]) * (a[3] - a[1]) > .3 * total
        if out:
            f = B[out[-1][0]]; first_big = (f[2] - f[0]) * (f[3] - f[1]) > .3 * total
            inside = f[0] - 3 <= a[0] and f[1] - 3 <= a[1] and f[2] + 3 >= a[2] and f[3] + 3 >= a[3]
            if inside and not (first_big and len(out[-1]) >= 4) and not big: out[-1].append(i); continue
        out.append([i])
    while len(out) > most:
        k = min(range(len(out) - 1), key=lambda j: len(out[j]) + len(out[j + 1])); out[k] += out.pop(k + 1)
    return out
def shot(job):
    path, S, W, H, defs, sc, n = job
    p = path[:-4] + ".html"; open(p, "w", encoding="utf-8").write(f'<meta charset="utf-8"><style>body{{margin:0}}svg{{display:block}}</style>{svg(S, W, H, defs)}')
    chrome([f"--user-data-dir={WORK}/u{n % 5}_{os.getpid()}_{n}", f"--force-device-scale-factor={sc}", f"--window-size={W},{H + 200}", f"--screenshot={path}", "file://" + p])
    im = Image.open(path).convert("RGB").crop((0, 0, W * sc, H * sc)); im.save(path, compress_level=1); subprocess.run(["rm", "-rf", f"{WORK}/u{n % 5}_{os.getpid()}_{n}"]); os.remove(p)
def flows(S, idx):
    out = []
    for i in idx:
        m = re.match(r'<path d="(M[^"]+)"', S[i])
        if m and "marker-end" in S[i]:
            v = [float(x) for x in re.findall(r"-?\d+\.?\d*", m[1])]; out.append((list(zip(v[::2], v[1::2])), re.search(r'stroke="(#\w+)"', S[i])[1]))
    return out

def plan():
    n = dict(S=[], W=VW, H=MID, defs="") if NAME == "ten_samples" else load("17_method_diagram_pipeline.py" if NAME in ("pipeline", "research") else "15_method_diagram.py"); S = n["S"]; W, H = n["W"], n["H"]
    total, steps = dict(pipeline=steps_pipeline, architecture=steps_architecture, ten_samples=steps_ten, research=steps_research)[NAME](n)
    B = boxes(S, W, H, n["defs"]) if S else []; owner = {}
    for i, b in enumerate(B):
        best = None
        for k, st in enumerate(steps):
            for r in st[5]:
                if r[0] <= b[0] + 1 and r[1] <= b[1] + 1 and r[2] >= b[2] - 1 and r[3] >= b[3] - 1:
                    a = (r[2] - r[0]) * (r[3] - r[1])
                    if best is None or a < best[0]: best = (a, k)
        owner[i] = best[1] if best else None
    lost = [(i, [round(x) for x in B[i]], S[i][:90]) for i in owner if owner[i] is None]
    if lost: print("PIECES WITHOUT A STEP:", *lost, sep="\n  ")
    jobs, segs, shown, last = [], [], set(), None
    for k, (num, title, key, say, cam, _) in enumerate(steps):
        seg = {"k": k, "num": num, "total": total, "title": title, "key": key, "say": say}
        if callable(cam):
            C = cam().S; groups, cur = [], []
            for s in C + ["|"]:
                if s == "|":
                    if cur: groups.append(cur); cur = []
                else: cur.append(s)
            flat = [s for g in groups for s in g]; d = markers(flat); states, fl, acc = [], [], []
            for j, g in enumerate(groups):
                acc = acc + g; p = f"{WORK}/s{k:02d}_{j}.png"; jobs.append((p, acc, VW, MID, d, 1, len(jobs))); states.append(p); fl.append(flows(g, range(len(g))))
            seg.update(card=True, W=VW, H=MID, sc=1, cam=(0, 0, VW, MID), before=None, states=states, flows=fl)
        else:
            idx = [i for i in owner if owner[i] == k]; states, fl = [], []
            for j, g in enumerate(bricks(S, B, idx) if idx else []):
                shown |= set(g); p = f"{WORK}/s{k:02d}_{j}.png"; jobs.append((p, [S[i] for i in sorted(shown)], W, H, n["defs"], SCALE, len(jobs))); states.append(p); fl.append(flows(S, g))
            if not idx: fl = [flows(S, range(len(S)))]; states = [last]
            seg.update(card=False, W=W, H=H, sc=SCALE, cam=cam, before=last, states=states, flows=fl); last = states[-1]
        segs.append(seg)
    print(NAME, len(segs), "steps,", len(jobs), "pictures; pieces shown", len(shown), "of", len(S)); return segs, jobs

# ---------------------------------------------------------------- voice
def voice(segs):
    todo = []
    for s in segs:
        t = s["say"]
        for a, b in SAY: t = t.replace(a, b)
        todo.append((t, f"{WORK}/v{s['k']:02d}.wav"))
    json.dump(todo, open(f"{WORK}/voice.json", "w"))
    subprocess.run([os.environ["PIPER_PY"], "-W", "ignore", "-c", "import json,sys,wave\nfrom piper import PiperVoice,SynthesisConfig\nv=PiperVoice.load(sys.argv[1])\n"
        "for t,p in json.load(open(sys.argv[2])):\n w=wave.open(p,'wb'); v.synthesize_wav(t,w,syn_config=SynthesisConfig(length_scale=1.12)); w.close()", os.environ["PIPER_VOICE"], f"{WORK}/voice.json"], check=True)

# ---------------------------------------------------------------- film
FT = "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf"
font = lru_cache(None)(lambda z, b=True: ImageFont.truetype(FT % ("Bold" if b else "Regular"), z))
picture = lru_cache(2)(lambda p: Image.open(p).convert("RGB"))
ease = lambda t: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, t)))
def fit(c):                                              # camera with the shape of the picture area
    w, h = c[2] - c[0], c[3] - c[1]; k = VW / MID
    if w / h < k: d = (h * k - w) / 2; return (c[0] - d, c[1], c[2] + d, c[3])
    d = (w / k - h) / 2; return (c[0], c[1] - d, c[2], c[3] + d)
def view(p, cam, sc):
    im = picture(p); out = Image.new("RGB", (VW, MID), "#fff"); z = VW / (cam[2] - cam[0])
    a = [max(0, cam[0]), max(0, cam[1]), min(im.width / sc, cam[2]), min(im.height / sc, cam[3])]
    x, y, x2, y2 = (round((a[0] - cam[0]) * z), round((a[1] - cam[1]) * z), round((a[2] - cam[0]) * z), round((a[3] - cam[1]) * z))
    if x2 > x and y2 > y: out.paste(im.resize((x2 - x, y2 - y), Image.LANCZOS if z < sc * .6 else Image.BICUBIC, box=[v * sc for v in a], reducing_gap=2), (x, y))
    return out
def frame_base(s):
    f = Image.new("RGB", (VW, VH), "#fff"); d = ImageDraw.Draw(f)
    d.rectangle((0, 0, VW, TOP), fill=NAVY); d.text((40, TOP / 2), s["title"], font=font(40), fill="#fff", anchor="lm")
    for i in range(s["total"]):
        x = VW - 40 - (s["total"] - i) * 62; on = i + 1 <= s["num"]
        d.rounded_rectangle((x, 24, x + 52, 60), 8, fill=AMBER if i + 1 == s["num"] else ("#64748B" if on else "#26376B")); d.text((x + 26, 42), str(i + 1), font=font(22), fill="#fff", anchor="mm")
    d.rectangle((0, TOP + MID, VW, VH), fill="#F1F5F9"); d.rectangle((0, TOP + MID, VW, TOP + MID + 4), fill=AMBER)
    z = 38
    while font(z).getlength(s["key"]) > VW - 100: z -= 1
    d.text((VW / 2, TOP + MID + 57), s["key"], font=font(z), fill=INK, anchor="mm"); return f
def along(p, t):
    d = [math.dist(a, b) for a, b in zip(p, p[1:])]; t *= sum(d)
    for a, b, l in zip(p, p[1:], d):
        if t <= l and l: return a[0] + (b[0] - a[0]) * t / l, a[1] + (b[1] - a[1]) * t / l
        t -= l
    return p[-1]
def film(job):
    s, dur, camfrom, first, last_seg = job; n = round(dur * FPS); base = frame_base(s); to = fit(s["cam"]); frm = fit(camfrom) if camfrom else to
    st, m = s["states"], len(s["states"]); start = .5 if s["card"] else 1.3
    end = max(start, min(dur * .72, start + 2.6 * (m - 1))); at = [start + (end - start) * j / max(1, m - 1) for j in range(m)]
    if s["card"]:                                        # title at once, first brick after 0.8 s, the others spread over the voice
        gap = min(4, max(0, dur * .72 - .8) / max(1, m - 2)); at = [0] + [.8 + gap * j for j in range(m - 1)]
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-threads", "2", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", f"{WORK}/f{s['k']:02d}.mp4"], stdin=subprocess.PIPE)
    memo = (None, None); white = Image.new("RGB", (VW, MID), "#fff")
    for i in range(n):
        t = i / FPS; e = ease(t / 1.2); cam = tuple(a + (b - a) * e for a, b in zip(frm, to))
        j = max([q for q in range(m) if at[q] <= t], default=-1); cur = st[j] if j >= 0 else s["before"]; a = ease((t - at[j]) / .45) if j >= 0 else 1
        key = (cur, cam, a)
        if memo[0] != key:
            mid = view(cur, cam, s["sc"]) if cur else white.copy()
            if a < 1:
                prev = st[j - 1] if j > 0 else s["before"]; mid = Image.blend(view(prev, cam, s["sc"]) if prev else white, mid, a)
            memo = (key, mid)
        mid = memo[1]; z = VW / (cam[2] - cam[0]); live = [(q, f) for q in range(m) if at[q] + .4 <= t for f in s["flows"][min(q, len(s["flows"]) - 1)]]
        if live:
            mid = mid.copy(); big = 2; r = max(7, min(12, 5.5 * z))
            for q, (p, c) in live:
                x, y = along(p, ((t - at[q]) / 1.7) % 1); x, y = (x - cam[0]) * z, (y - cam[1]) * z
                if -20 < x < VW + 20 and -20 < y < MID + 20:
                    b = Image.new("L", (64, 64), 0); ImageDraw.Draw(b).ellipse((32 - r * 2, 32 - r * 2, 32 + r * 2, 32 + r * 2), fill=255); b = b.resize((32, 32), Image.LANCZOS)
                    k2 = Image.new("L", (64, 64), 0); g = r * 2 - 5; ImageDraw.Draw(k2).ellipse((32 - g, 32 - g, 32 + g, 32 + g), fill=255); k2 = k2.resize((32, 32), Image.LANCZOS); o = (round(x) - 16, round(y) - 16)
                    mid.paste("#fff", (*o, o[0] + 32, o[1] + 32), b); mid.paste("#F59E0B", (*o, o[0] + 32, o[1] + 32), k2)
        f = base.copy(); f.paste(mid, (0, TOP))
        dim = min(1, (t + .04) / .5) if first else 1
        if last_seg: dim = min(dim, max(0, (n - 1 - i) / (FPS * .8)))
        if dim < 1: f = Image.blend(Image.new("RGB", f.size, "#fff"), f, dim)
        ff.stdin.write(f.tobytes())
    ff.stdin.close()
    if ff.wait(): raise RuntimeError(f"ffmpeg failed at step {s['k']}")
    return n

def stamp(t): ms = round(t * 1000); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
def main():
    segs, jobs = plan(); json.dump(segs, open(f"{WORK}/plan.json", "w"))
    if STAGE in ("voice", "all"): voice(segs)
    if STAGE == "cards": jobs = [j for j in jobs if j[2] == VW]
    if STAGE in ("pictures", "cards", "all"):
        with ThreadPoolExecutor(5) as ex: list(ex.map(shot, jobs))
    if STAGE not in ("film", "all"): return
    durs, sound, subs, t0, rate = [], [], [], 0, 22050
    for s in segs:
        with wave.open(f"{WORK}/v{s['k']:02d}.wav") as w: rate = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16)
        lead = LEAD if s["card"] or s["k"] == 0 else LEAD + .3; n = math.ceil((lead + len(a) / rate + TAIL + (1.2 if s is segs[-1] else 0)) * FPS); d = n / FPS; durs.append(d)
        buf = np.zeros(round(d * rate), np.int16); o = round(lead * rate); buf[o:o + len(a)] = a; sound.append(buf)
        parts = re.split(r"(?<=[.?!:]) (?=[A-Z])", s["say"]); q = t0 + lead; total = sum(len(p) + 8 for p in parts)
        for p in parts: l = len(a) / rate * (len(p) + 8) / total; subs.append((q, q + l, p)); q += l
        t0 += d
    cams, prev = [], None
    for s in segs: cams.append(prev); prev = prev if s["card"] else s["cam"]
    with ProcessPoolExecutor(4) as ex: list(ex.map(film, [(s, d, None if s["card"] else c, s is segs[0], s is segs[-1]) for s, d, c in zip(segs, durs, cams)]))
    with wave.open(f"{WORK}/sound.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(np.concatenate(sound).tobytes())
    out = os.path.join(ROOT, "videos"); os.makedirs(out, exist_ok=True); base = f"{out}/research_presentation" if NAME == "research" else f"{out}/methodology_{NAME}"
    open(base + ".srt", "w", encoding="utf-8").write("\n".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{p}\n" for i, (a, b, p) in enumerate(subs, 1)))
    open(f"{WORK}/list.txt", "w").write("".join(f"file 'f{s['k']:02d}.mp4'\n" for s in segs))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{WORK}/list.txt", "-i", f"{WORK}/sound.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-17:TP=-1.5", "-ar", "44100", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", base + ".mp4"], check=True)
    print("made", base + ".mp4", f"{t0 / 60:.1f} min")
if __name__ == "__main__": main()
