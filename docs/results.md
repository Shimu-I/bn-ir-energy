# Results (Step 9)

Made by `python scripts/10_analyze.py`. Every number comes from the equal-thread runs (29 December 2026, evening) and `results/summary.csv`, `tests.csv`,
`tradeoff.csv` and `build_energy.csv`. These are working notes, not text for the paper.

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

## Limits
- One laptop, processor package energy only, not checked against a power meter. Training energy is not included.
- The 10 runs repeat the same queries on the same laptop. The energy tests show the difference is stable here, not that it holds on other computers.
- A p value above 0.05 does not prove two methods are equal.
- Per-query means here can differ from `scores.csv` by 0.0001, because trec_eval prints four decimals per query.
- Wi-Fi was on (see `REVIEW.md`, Step 7).
