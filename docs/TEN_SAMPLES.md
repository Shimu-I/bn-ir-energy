# The whole method with 10 samples

Last update: 29 December 2026. **This page is only for understanding.** The results of the study come from all 411 queries and 297,265 passages, not from these 10.

- Hard words are explained in [TERMS.md](TERMS.md). The same walk is in the video `videos/methodology_ten_samples.mp4` (only on the laptop).
- All numbers are calculated by `scripts/19_ten_samples.py` and saved in `results/extra/ten_samples.json`.

## How to read this page

The 10 questions and 10 passages are **real** MIRACL data. We walk through the method in two parts:

| Steps | What we use | Why |
|---|---|---|
| 1 to 4: data, indexes, search, joining | Only these 10 passages | Small enough to calculate by hand |
| 5 to 8: quality, statistics, energy, router | The real scores that the same 10 questions got in the study, among all 297,265 passages | With only 10 passages the search is too easy: all three methods put the right passage first for all 10 questions |

The 10 questions were **picked by hand** to show different cases: a win for each method, a tie, and a failure. They are not a fair picture of all 411.

## Step 1. The data

Each question has one passage that people marked as relevant.

|  | Bengali question | In English | Its passage | About | Passage length* |
|---|---|---|---|---|---|
| **Q1** | ধানের বৈজ্ঞানিক নাম কী ? | What is the scientific name of rice? | P1 | Rice | 86 |
| **Q2** | লগারিদমের স্রষ্টা কে ? | Who is the creator of the logarithm? | P2 | Logarithm: John Napier | 147 |
| **Q3** | বস্তুবিজ্ঞানে পৃষ্ঠটানকে কী বলা হয় ? | In materials science, what is surface tension called? | P3 | Surface tension (very short) | 9 |
| **Q4** | বংশগতির জনক কে ? | Who is the father of heredity (genetics)? | P4 | Gregor Mendel | 35 |
| **Q5** | সর্বপ্রাচীন গ্রিক পুরাণের নাম কী ? | What is the name of the oldest Greek mythology? | P5 | Greek mythology: Homer | 109 |
| **Q6** | জীবনানন্দ দাশের জন্মস্থান কোথায় ? | Where was Jibanananda Das born? | P6 | Jibanananda Das (poet) | 91 |
| **Q7** | হুগলী নদীর দৈর্ঘ্য কত ? | How long is the Hooghly river? | P7 | Hooghly river | 76 |
| **Q8** | ভুবন চিলের বৈজ্ঞানিক নাম কী ? | What is the scientific name of the black kite? | P8 | Black kite (bird) | 57 |
| **Q9** | ভারতের তামিলনাড়ু রাজ্যের রাজধানী কোথায় ? | Where is the capital of the Indian state Tamil Nadu? | P9 | Tamil Nadu | 56 |
| **Q10** | কেনিয়ার মুদ্রার নাম কী ? | What is the name of the currency of Kenya? | P10 | Kenya: facts | 72 |

*Length in terms, after the text analyzer. Mean length: 73.8.

Some questions have more than one relevant passage in the full dataset (Q3 has three). Here we use the one that stands highest in the hybrid list.

## Step 2. Build the two indexes (done once)

### 2a. The word index for BM25

The Bengali analyzer cuts each passage into words, removes very common words like কী, and shortens the rest. Then the inverted index lists, for each term, the passages that contain it. The 10 passages give 504 different terms. Three of them:

| Term | Passages (number of times) | df: how many passages |
|---|---|---|
| ধান | P1 (8) | 1 |
| বৈজ্ঞানিক | P1 (1), P2 (1), P8 (2) | 3 |
| নাম | P1 (1), P5 (2), P7 (4), P8 (4), P10 (3) | 5 |

### 2b. The vector index for mDPR

The mDPR model reads each passage and gives 768 numbers. The first six numbers of P1 (rice) are:

`0.08, -0.38, 0.46, -0.10, 0.43, -0.08, ...`

10 passages give a table of 10 × 768 numbers. FAISS stores it. The hybrid needs no index of its own.

## Step 3. Search

### 3a. BM25 with question Q1: ধানের বৈজ্ঞানিক নাম কী ?

After the analyzer, three terms are left: **ধান**, **বৈজ্ঞানিক**, **নাম** (rice, scientific, name).

**First: how rare is each term?** (N = 10 passages)

`IDF = ln(1 + (N − df + 0.5) ÷ (df + 0.5))`

| Term | df | Calculation | IDF |
|---|---|---|---|
| ধান | 1 | ln(1 + 9.5 ÷ 1.5) | 1.992 |
| বৈজ্ঞানিক | 3 | ln(1 + 7.5 ÷ 3.5) | 1.145 |
| নাম | 5 | ln(1 + 5.5 ÷ 5.5) | 0.693 |

ধান is in one passage only, so it is the most valuable word.

**Second: score each passage.** For each term:

`part = IDF × tf ÷ (tf + 0.9 × (0.6 + 0.4 × length ÷ mean length))`

tf is how often the term is in the passage. The numbers 0.9 and 0.4 are the standard BM25 settings of Pyserini.

**P1** has length 86, so the part after the plus sign is 0.9 × (0.6 + 0.4 × 86 ÷ 73.8) = 0.960.

| Term | tf | Calculation | Part |
|---|---|---|---|
| ধান | 8 | 1.992 × 8 ÷ (8 + 0.960) | 1.779 |
| বৈজ্ঞানিক | 1 | 1.145 × 1 ÷ (1 + 0.960) | 0.584 |
| নাম | 1 | 0.693 × 1 ÷ (1 + 0.960) | 0.354 |
| **Total** |  |  | **2.717** |

**P8** has length 57, so the part after the plus sign is 0.9 × (0.6 + 0.4 × 57 ÷ 73.8) = 0.818.

| Term | tf | Calculation | Part |
|---|---|---|---|
| ধান | 0 | not in the passage | 0.000 |
| বৈজ্ঞানিক | 2 | 1.145 × 2 ÷ (2 + 0.818) | 0.813 |
| নাম | 4 | 0.693 × 4 ÷ (4 + 0.818) | 0.575 |
| **Total** |  |  | **1.388** |

**Third: sort.** BM25 list for Q1: P1 (2.717), P8 (1.388), P7 (0.565), P10 (0.534), P2 (0.507), P5 (0.451). The other four passages share no term with the question, so they are not in the list.

### 3b. mDPR with the same question

The model turns Q1 into 768 numbers too. The first six are `0.33, -0.48, 0.73, 0.01, -0.02, -0.22, ...`

The score multiplies the two lists number by number and adds everything:

`score = q1 × p1 + q2 × p2 + ... + q768 × p768`

- First six products of Q1 and P1: (0.33 × 0.08) + (-0.48 × -0.38) + (0.73 × 0.46) + (0.01 × -0.10) + (-0.02 × 0.43) + (-0.22 × -0.08) ≈ 0.55
- All 768 products: **67.38**

mDPR list for Q1: P1 (67.4), P8 (59.2), P10 (54.5), P4 (52.8), P2 (51.0), P7 (50.7), and so on. mDPR gives every passage a score, so all 10 are in the list. The black kite (P8) is second for both methods, because that passage also gives a scientific name.

### 3c. Why the methods differ: question Q6

Q6 asks: জীবনানন্দ দাশের **জন্মস্থান কোথায়** ? (birthplace, where). The right passage says that he was **born in** Barishal (বরিশাল শহরে জন্মগ্রহণ করেন). The words জন্মস্থান and কোথায় are not in it.

- **Among 10 passages**, the name of the poet is enough, and BM25 still finds P6.
- **Among 297,265 passages**, many texts contain his name. BM25 puts the right passage at rank **45**. mDPR compares meaning and puts it at rank **1**.

## Step 4. Join the lists: the hybrid

BM25 scores are around 0 to 5 here, and mDPR scores are around 40 to 78. Adding them would be unfair, so RRF uses only the ranks:

`RRF = 1 ÷ (60 + rank in BM25 list) + 1 ÷ (60 + rank in mDPR list)`

For Q1:

| Hybrid rank | Passage | BM25 rank | mDPR rank | Calculation | RRF |
|---|---|---|---|---|---|
| 1 | P1 | 1 | 1 | 1/61 + 1/61 | 0.03279 |
| 2 | P8 | 2 | 2 | 1/62 + 1/62 | 0.03226 |
| 3 | P10 | 4 | 3 | 1/64 + 1/63 | 0.03150 |
| 4 | P7 | 3 | 6 | 1/63 + 1/66 | 0.03102 |
| 5 | P2 | 5 | 5 | 1/65 + 1/65 | 0.03077 |
| 6 | P5 | 6 | 9 | 1/66 + 1/69 | 0.02964 |
| 7 | P4 | not in list | 4 | 1/64 | 0.01562 |
| 8 | P3 | not in list | 7 | 1/67 | 0.01493 |
| 9 | P6 | not in list | 8 | 1/68 | 0.01471 |
| 10 | P9 | not in list | 10 | 1/70 | 0.01429 |

Look at P7 and P10. BM25 puts P7 before P10. mDPR puts P10 well before P7. Together, P10 wins.

**Result of Steps 1 to 4:** inside the 10 passages, all three methods put the right passage at rank 1 for all 10 questions. To see real differences, we now go to the full collection.

## Step 5. How good are the results?

From here on we use the study: the same 10 questions, searched in all 297,265 passages. The table shows at which ranks the relevant passages were found.

|  | Relevant passages | BM25 ranks | mDPR ranks | Hybrid ranks |
|---|---|---|---|---|
| Q1 | 1 | 2 | 1 | 1 |
| Q2 | 1 | 1 | 2 | 1 |
| Q3 | 3 | 1, 2, 7 | 2, 4, 7 | 1, 2, 4 |
| Q4 | 1 | 2 | 2 | 1 |
| Q5 | 1 | not in first 100 | 1 | 14 |
| Q6 | 1 | 45 | 1 | 8 |
| Q7 | 1 | 1 | 2 | 1 |
| Q8 | 1 | 1 | 1 | 1 |
| Q9 | 1 | 4 | 1 | 1 |
| Q10 | 1 | 80 | 85 | 38 |

### Example: Q3 with mDPR

Q3 has 3 relevant passages. mDPR found them at ranks **2, 4, 7**.

**nDCG@10.** Each relevant passage gives `1 ÷ log2(rank + 1)`:

- Our list: 1/log2(3) + 1/log2(5) + 1/log2(8) = 0.631 + 0.431 + 0.333 = 1.395
- Best possible list (ranks 1, 2, 3): 1 + 0.631 + 0.5 = 2.131
- nDCG@10 = 1.395 ÷ 2.131 = **0.655**

**The other measures for the same list:**

| Measure | Calculation | Value |
|---|---|---|
| Recall@100 | 3 of 3 relevant passages are in the first 100 | 1.000 |
| MRR@10 | 1 ÷ rank of the first relevant passage = 1 ÷ 2 | 0.500 |
| Precision@10 | 3 of the first 10 are relevant | 0.300 |
| Average precision (for MAP) | (1/2 + 2/4 + 3/7) ÷ 3 | 0.476 |

### All 10 questions

nDCG@10:

|  | BM25 | mDPR | Hybrid | Best (ties: less energy) |
|---|---|---|---|---|
| Q1 | 0.631 | 1.000 | 1.000 | mDPR |
| Q2 | 1.000 | 0.631 | 1.000 | BM25 |
| Q3 | 0.922 | 0.655 | 0.967 | Hybrid |
| Q4 | 0.631 | 0.631 | 1.000 | Hybrid |
| Q5 | 0.000 | 1.000 | 0.000 | mDPR |
| Q6 | 0.000 | 1.000 | 0.315 | mDPR |
| Q7 | 1.000 | 0.631 | 1.000 | BM25 |
| Q8 | 1.000 | 1.000 | 1.000 | BM25 |
| Q9 | 0.431 | 1.000 | 1.000 | mDPR |
| Q10 | 0.000 | 0.000 | 0.000 | BM25 |
| **Mean** | **0.561** | **0.755** | **0.728** |  |

Recall@100, mean: BM25 0.9, mDPR 1.0, hybrid 1.0. BM25 did not find Q5 in its first 100 results. Q10 is hard for everybody: its passage is found, but only far down the list.

## Step 6. Could it be luck?

mDPR has a higher mean than BM25. But is that clear, or luck? The **Wilcoxon signed-rank test** checks it.

|  | BM25 | mDPR | Difference | Size without sign | Rank of the size | Signed rank |
|---|---|---|---|---|---|---|
| Q1 | 0.631 | 1.000 | +0.369 | 0.369 | 3 | +3 |
| Q2 | 1.000 | 0.631 | -0.369 | 0.369 | 3 | −3 |
| Q3 | 0.922 | 0.655 | -0.267 | 0.267 | 1 | −1 |
| Q4 | 0.631 | 0.631 | 0 | left out |  |  |
| Q5 | 0.000 | 1.000 | +1.000 | 1.000 | 6.5 | +6.5 |
| Q6 | 0.000 | 1.000 | +1.000 | 1.000 | 6.5 | +6.5 |
| Q7 | 1.000 | 0.631 | -0.369 | 0.369 | 3 | −3 |
| Q8 | 1.000 | 1.000 | 0 | left out |  |  |
| Q9 | 0.431 | 1.000 | +0.569 | 0.569 | 5 | +5 |
| Q10 | 0.000 | 0.000 | 0 | left out |  |  |

1. Three questions have no difference, so 7 are left.
2. The sizes are ranked from small to large. The smallest (0.267) gets rank 1. Three sizes are equal (0.369). They would take ranks 2, 3 and 4, so each gets the mean, 3.
3. Sum of the plus ranks (mDPR better): **21**. Sum of the minus ranks (BM25 better): **7**.
4. If it were only luck, each sign could be plus or minus with equal chance. That gives 2 × 2 × 2 × 2 × 2 × 2 × 2 = 128 sign patterns. 36 of them are at least as one-sided as ours.
5. p = 36 ÷ 128 = **0.28**.

0.28 is far above 0.05. **With only 10 questions we cannot say that mDPR is better.** This is why the study uses 411 questions. There, the same test gives p < 0.001.

**Holm correction.** We compare three pairs, so the p values are made stricter:

| Pair | p | Multiplied by | After Holm | Clear (below 0.05)? |
|---|---|---|---|---|
| BM25 and Hybrid | 0.0625 | 3 | 0.1875 | No |
| BM25 and mDPR | 0.2812 | 2 | 0.5625 | No |
| mDPR and Hybrid | 1.0000 | 1 | 1.0000 | No |

## Step 7. How much energy did it cost?

### 7a. Net energy per query

Energy cannot be read for a single question, because one search is too short. The study runs all 411 questions together. This is one real run of mDPR:

| Step | Calculation | Result |
|---|---|---|
| Idle power | 45.78 J ÷ 30.002 s | 1.526 W |
| Idle energy in the run | 1.5259 W × 34.07 s | 51.99 J |
| Net energy | 749.64 J − 51.99 J | 697.65 J |
| Net energy per query | 697.65 J ÷ 411 | **1.697 J** |

Each method has 10 such runs. The means, and what our 10 questions would cost (**calculated**, not measured):

|  | Mean of 10 runs | 10 questions | Compared with BM25 |
|---|---|---|---|
| BM25 | 0.291 J | 2.9 J | 1.0 times |
| mDPR | 1.705 J | 17.1 J | 5.9 times |
| Hybrid | 2.286 J | 22.9 J | 7.9 times |

### 7b. Is the energy difference clear?

The runs of two methods are separate groups, so here the test is **Mann–Whitney**. The highest BM25 run used 0.295 J. The lowest mDPR run used 1.696 J. So mDPR used more in all 10 × 10 = 100 pairs. By luck, a result this one-sided happens with p = 0.00001. The difference is clear.

### 7c. Is the quality worth the energy?

`Extra energy per gain = (energy B − energy A) ÷ (nDCG B − nDCG A)`

| Step up | Extra energy per query | nDCG@10 gain in these 10 | Energy for each 0.01 |
|---|---|---|---|
| BM25 to mDPR | 1.415 J | +0.193 | 0.073 J |
| BM25 to Hybrid | 1.995 J | +0.167 | 0.120 J |
| mDPR to Hybrid | 0.581 J | -0.026 | no gain: dominated here |

In these 10 questions the hybrid costs more than mDPR and scores a little lower, so it is **dominated** here. In the full study it is not: there it is equal on nDCG@10 and clearly better on Recall@100. This shows again that 10 samples can mislead.

## Step 8. The query router

Could a small model pick the best method **before** the search?

### 8a. Features: describe the question with 12 numbers

For Q1:

| 7 from the text |  | 5 from word rarity (IDF) |  |
|---|---|---|---|
| characters | 24 | mean | 4.21 |
| words | 5 | highest | 5.89 |
| mean word length | 4 | lowest | 2.08 |
| digits | 0 | spread (SD) | 1.59 |
| Latin letters | 0 | sum | 12.63 |
| signs* | 9 |  |  |
| Bengali letters and signs | 19 |  |  |

*The program also counts Bengali vowel signs here, so this number is higher than the number of punctuation marks.

The word rarity comes from the full index of 297,265 passages, with a slightly simpler IDF formula than in BM25: `ln((N + 1) ÷ (df + 1))`.

### 8b. Labels: the right answers

The label is the method with the best nDCG@10 (last column of the table in Step 5). For a tie, the method with less energy wins. That is why Q8 (1.000 for all) and Q10 (0.000 for all) have the label BM25.

### 8c. Learn from some, test on the others

With 5 folds, 10 questions give 5 parts of 2. A model learns from 8 questions and is tested on the 2 it has not seen. Then the parts change.

Here is a **very small Naive Bayes** with only one feature, the mean word rarity. It learns from Q1 to Q8:

| Group | Share | Mean of the feature | Spread (SD) |
|---|---|---|---|
| BM25 | 3/8 = 0.375 | 6.21 | 1.32 |
| mDPR | 3/8 = 0.375 | 5.29 | 0.95 |
| Hybrid | 2/8 = 0.250 | 8.53 | 1.28 |

`score = share × height of the bell curve at this value`, then the highest score wins.

| Test question | Feature | BM25 chance | mDPR chance | Hybrid chance | Choice | Right answer |
|---|---|---|---|---|---|---|
| Q9 | 4.68 | 31% | 69% | under 1% | mDPR | mDPR ✓ |
| Q10 | 5.39 | 37% | 62% | 2% | mDPR | BM25 ✗ |

One right and one wrong. The real router uses all 12 features, all 411 questions, and chooses its settings inside the learning part (**nested** cross-validation).

### 8d. What the real router chose for our 10 questions

These are the choices of the study's Naive Bayes in its first test round:

|  | Best method | Router's choice | nDCG@10 of the choice |
|---|---|---|---|
| Q1 | mDPR | mDPR ✓ | 1.000 |
| Q2 | BM25 | Hybrid | 1.000 |
| Q3 | Hybrid | BM25 | 0.922 |
| Q4 | Hybrid | mDPR | 0.631 |
| Q5 | mDPR | mDPR ✓ | 1.000 |
| Q6 | mDPR | mDPR ✓ | 1.000 |
| Q7 | BM25 | mDPR | 0.631 |
| Q8 | BM25 | mDPR | 1.000 |
| Q9 | mDPR | mDPR ✓ | 1.000 |
| Q10 | BM25 | mDPR | 0.000 |
| **Mean** |  |  | **0.818** |

- Always using mDPR gives 0.755. The router gives 0.818. For Q2 and Q3 it did not pick the labelled method, but its choice was still better than mDPR.
- **Estimated energy:** (1 × 0.291 + 8 × 1.705 + 1 × 2.286) ÷ 10 = 1.622 J per query. That is 4.9% less than mDPR.
- **But:** in the real measurement of the study the saving disappeared: 1.716 J against 1.705 J (p = 0.43). An estimate must be checked by measuring.
- This group looks good for the router because we picked questions where it chose something different. Over all 411 questions it only **equals** mDPR (0.686).

## Step 9. All together

| | BM25 | mDPR | Hybrid |
|---|---|---|---|
| nDCG@10, these 10 questions | 0.561 | 0.755 | 0.728 |
| **nDCG@10, study (411)** | **0.508** | **0.686** | **0.686** |
| Recall@100, these 10 questions | 0.900 | 1.000 | 1.000 |
| **Recall@100, study (411)** | **0.909** | **0.948** | **0.994** |
| **Energy per query, study** | **0.291 J** | **1.705 J** | **2.286 J** |

The 10 samples show **how** the method works. Only the 411 questions show **what is true**:

- **BM25** uses the least energy.
- **mDPR** gives much better first results, for 5.9 times the energy.
- **The hybrid** finds the most relevant passages in the first 100, for 34% more energy than mDPR.
- **The router** keeps the quality of mDPR but saves no energy.
