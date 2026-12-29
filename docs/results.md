# Results (Steps 7 to 9 and 11 to 13)

Made by `python scripts/10_analyze.py`. Every number comes from the equal-thread runs (29 December 2026, evening) and `results/summary.csv`, `tests.csv`,
`tradeoff.csv` and `build_energy.csv`. The extra measures and the router tests come from `results/extra/` and `results/ml_equal_threads/`. These are working notes, not text for the paper.

## Main table

| | BM25 | mDPR | Hybrid |
|---|---|---|---|
| nDCG@10 (95% CI) | 0.508 (0.474 to 0.542) | 0.686 (0.655 to 0.717) | 0.686 (0.657 to 0.716) |
| Recall@100 (95% CI) | 0.909 (0.885 to 0.933) | 0.948 (0.929 to 0.966) | 0.994 (0.988 to 1.000) |
| MRR@10, supplement (95% CI) | 0.536 (0.496 to 0.576) | 0.708 (0.672 to 0.745) | 0.698 (0.661 to 0.734) |
| Net energy per query, J: mean (SD) | 0.291 (0.002) | 1.705 (0.007) | 2.286 (0.017) |
| Net energy per query, J: median | 0.290 | 1.707 | 2.283 |
| Latency per query, ms: mean (SD) | 27.9 (0.1) | 83.4 (0.4) | 114.6 (0.8) |
| Median and 95th percentile latency, ms | 27.8 and 30.1 | 82.3 and 91.8 | 113.7 and 124.0 |
| Peak memory, MiB | 1,373 | 2,310 | 2,646 |
| One-time build energy, kJ | 0.27 | 567 (mostly estimated) | 567 (mostly estimated) |
| Index size, MB | 291 | 916 | 1,207 |

Quality: 411 dev queries. Query energy and latency: 10 runs per method. Build: 5 runs per stage.

![Quality against energy](../results/figures/quality_energy.png)

## Tests (Holm-corrected p)

| Pair | nDCG@10 | Recall@100 | MRR@10 | Energy |
|---|---|---|---|---|
| BM25 and mDPR | mDPR better, p < 0.001 | mDPR better, p = 0.009 | mDPR better, p < 0.001 | mDPR uses more, p < 0.001 |
| BM25 and hybrid | hybrid better, p < 0.001 | hybrid better, p < 0.001 | hybrid better, p < 0.001 | hybrid uses more, p < 0.001 |
| mDPR and hybrid | no clear difference, p = 0.43 | hybrid better, p < 0.001 | no clear difference, p = 0.61 | hybrid uses more, p < 0.001 |

Quality: Wilcoxon signed-rank. Energy: Mann-Whitney.

## Incremental cost (Eq. 3)

| Step up | Extra J per query | nDCG@10 gain | J per 1.0 nDCG | J per 0.01 nDCG |
|---|---|---|---|---|
| BM25 to mDPR | 1.415 | 0.1781 | 7.9 | 0.08 |
| BM25 to hybrid | 1.995 | 0.1786 | 11.2 | 0.11 |
| mDPR to hybrid | 0.581 | 0.0005 | 1,174, **not reliable** | 11.7, **not reliable** |

The last row divides by a gain that is not different from zero (95% CI -0.030 to 0.031). Report the
extra energy and the test, not this ratio as a finding.

## Answers to the research questions

- **RQ1, quality.** mDPR and hybrid are clearly better than BM25. They are equal at the top of the ranking. The hybrid finds more of the relevant passages in the first 100.
- **RQ2, energy.** Per query, mDPR uses 5.9 times and hybrid 7.9 times the energy of BM25. Building is almost free for BM25 (271 J). For mDPR the encoding dominates (estimated 567 kJ).
- **RQ3, is hybrid worth it?** For the top 10: no evidence that it is. It uses 34% more energy than mDPR for no clear gain. For Recall@100: it gains 0.046 for that 34%, and no query got worse than with mDPR. That matters when a later step reads the first 100 passages.
- **RQ4, best balance.** It depends on the need. BM25 for the lowest energy. mDPR for good top-10 results. Hybrid when finding all relevant passages matters.
- **Dominated methods.** By the proposal's rule (more energy without better quality), none on the two main measures. The hybrid passes on nDCG@10 only by 0.0005, which is not significant. On the supplementary MRR@10 it is dominated by mDPR.

- **RQ5, query router.** It keeps the quality of mDPR (nDCG@10 0.686) but saves no energy: 1.716 J (SD 0.020) against 1.705 J, p = 0.43. Its choices alone should save about 4.5%, but each mDPR query took about 3 ms longer inside the router program.

## Extra quality measures (Step 13)

Mean and 95% interval on the 411 development queries. These support the main measures; the list was fixed before the results were seen.

| Measure | BM25 | mDPR | Hybrid |
|---|---|---|---|
| MAP | 0.436 (0.402 to 0.469) | 0.614 (0.581 to 0.647) | 0.609 (0.577 to 0.641) |
| Precision@10 | 0.131 (0.120 to 0.142) | 0.163 (0.152 to 0.174) | 0.173 (0.162 to 0.185) |
| Recall@10 | 0.654 (0.615 to 0.692) | 0.816 (0.785 to 0.847) | 0.845 (0.817 to 0.873) |
| Recall@1000 | 0.976 (0.964 to 0.988) | 0.983 (0.972 to 0.994) | 0.999 (0.996 to 1.000) |
| nDCG@100 | 0.576 (0.547 to 0.606) | 0.725 (0.697 to 0.752) | 0.731 (0.706 to 0.756) |

Which method is better (Wilcoxon, Holm-corrected). In brackets: queries where the first method won, tied, lost.

| Measure | BM25 and mDPR | BM25 and hybrid | mDPR and hybrid |
|---|---|---|---|
| MAP | mDPR, p < 0.001 (118, 50, 243) | Hybrid, p < 0.001 (51, 68, 292) | Not clear, p = 0.53 (139, 97, 175) |
| Precision@10 | mDPR, p < 0.001 (56, 205, 150) | Hybrid, p < 0.001 (15, 250, 146) | Hybrid, p = 0.010 (42, 296, 73) |
| Recall@10 | mDPR, p < 0.001 (56, 205, 150) | Hybrid, p < 0.001 (15, 250, 146) | Not clear, p = 0.11 (42, 296, 73) |
| Recall@1000 | Not clear, p = 0.42 (11, 383, 17) | Hybrid, p = 0.001 (0, 395, 16) | Hybrid, p = 0.016 (1, 399, 11) |
| nDCG@100 | mDPR, p < 0.001 (119, 51, 241) | Hybrid, p < 0.001 (52, 68, 291) | Not clear, p = 0.19 (139, 97, 175) |

## Energy-delay product (Step 13)

Energy multiplied by time, per query. It is low only when a method is both cheap and fast.

| Method | J x s: mean (SD) | Compared with BM25 |
|---|---|---|
| BM25 | 0.0081 (0.0001) | 1.0 times |
| mDPR | 0.1422 (0.0013) | 17.5 times |
| Hybrid | 0.2619 (0.0038) | 32.3 times |

## Other values of k in RRF (Step 13)

Only a check. The study keeps k = 60, because choosing k on the test queries would be unfair.

| k | Hybrid nDCG@10 | Against mDPR | Hybrid Recall@100 | Against mDPR |
|---|---|---|---|---|
| 10 | 0.714 | not clear, p = 0.18 | 0.992 | hybrid better, p < 0.001 |
| 30 | 0.704 | not clear, p = 0.52 | 0.992 | hybrid better, p < 0.001 |
| 60 | 0.686 | not clear, p = 1.00 | 0.994 | hybrid better, p < 0.001 |
| 100 | 0.678 | not clear, p = 1.00 | 0.994 | hybrid better, p < 0.001 |
| 200 | 0.670 | not clear, p = 1.00 | 0.990 | hybrid better, p < 0.001 |

## Seven models as query routers (Step 11)

The energy is **estimated** here, without the router's own cost. "Mix gain" is the nDCG@10 gain over a random mix with the same share of each method.

| Option | nDCG@10 | Estimated J per query | Estimated saving against mDPR | Share BM25 / mDPR / hybrid | Mix gain (95% interval) | Accepted (limit 0.02) |
|---|---|---|---|---|---|---|
| Always BM25 | 0.508 | 0.291 | 83.0% | 100% / 0% / 0% | - | - |
| Always mDPR | 0.686 | 1.705 | 0.0% | 0% / 100% / 0% | - | - |
| Always hybrid | 0.686 | 2.286 | -34.0% | 0% / 0% / 100% | - | - |
| Perfect choice (upper limit) | 0.821 | 1.437 | 15.7% | 29% / 45% / 26% | - | - |
| Logistic regression | 0.684 | 1.682 | 1.4% | 2% / 96% / 1% | 0.002 (-0.003 to 0.007) | Yes |
| Naive Bayes | 0.686 | 1.631 | 4.4% | 7% / 89% / 4% | 0.013 (0.002 to 0.023) | Yes |
| k-nearest neighbours | 0.681 | 1.672 | 2.0% | 2% / 97% / 0% | 0.000 (-0.005 to 0.005) | Yes |
| SVM (RBF) | 0.686 | 1.705 | 0.0% | 0% / 100% / 0% | 0.000 (-0.000 to 0.000) | Yes |
| Random forest | 0.686 | 1.698 | 0.4% | 1% / 99% / 0% | 0.001 (-0.000 to 0.003) | Yes |
| Gradient boosting | 0.684 | 1.677 | 1.7% | 3% / 95% / 2% | 0.003 (-0.001 to 0.007) | Yes |
| Neural network (MLP) | 0.680 | 1.629 | 4.4% | 7% / 89% / 4% | 0.007 (-0.001 to 0.016) | Yes |

- Naive Bayes is the only model that beats its random mix, so it was chosen.
- With only the 7 text features, naive Bayes is again the only one that beats its random mix (nDCG@10 0.688, estimated saving 2.8%).
- With shuffled labels, no model beats its random mix, so there is no sign of leakage.
- When the energy was measured, the chosen router saved nothing (RQ5 above).

### First router test (history)

Three models, one split of the queries, energy from the pilot. It is replaced by the test above.

| Option | nDCG@10 | Estimated J per query |
|---|---|---|
| Always mDPR | 0.686 | 2.05 |
| Random choice | 0.626 | 1.54 |
| Logistic regression | 0.671 | 1.80 |
| Random forest | 0.674 | 1.79 |
| Gradient boosting | 0.655 | 1.71 |

## Limits
- One laptop, processor package energy only, not checked against a power meter. Training energy is not included.
- The 10 runs repeat the same queries on the same laptop. The energy tests show the difference is stable here, not that it holds on other computers.
- A p value above 0.05 does not prove two methods are equal.
- Per-query means here can differ from `scores.csv` by 0.0001, because trec_eval prints four decimals per query.
- Wi-Fi was on (see `REVIEW.md`, Step 7).
