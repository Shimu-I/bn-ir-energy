# Progress log

Last updated: 29 December 2026. Specification: `paper/proposal_submitted.pdf`.

## Score board
- Updates pushed so far: **16** commits on GitHub, all under `shimu-i`
- Steps finished: **9 of 10** (Steps 1 to 9)
- Steps left in the original plan: **1** (Step 10). The faculty suggestions come after that
- Patch serials: see `PATCHES.md`

Count your own pushes at any time:
```
git fetch origin
git rev-list --count origin/main         # all commits on GitHub
git shortlog -sn origin/main             # commits per author name
```
If an author name is not yours, fix it once (new commits only):
```
git config user.name "Your Name"
git config user.email "the email on your GitHub account"
git log --format='%h %an <%ae> %s' -5     # check
```
GitHub counts a commit as yours only if its email is on your GitHub account.

## Step status
| Step | Name | Status |
|---|---|---|
| 1 | Setup and BM25 baseline | Done |
| 2 | Encoder check | Done |
| 3 | Kaggle encoding and FAISS index | Done |
| 4 | mDPR search | Done |
| 5 | Hybrid RRF | Done |
| 6 | Energy pilot | Done |
| 7 | Full energy runs | Done for BM25, mDPR and hybrid |
| 8 | Build-stage energy | Done |
| 9 | Analysis | Done, see `results.md` |
| 10 | Paper and repo | Not started |

## Push log
| Push | Date | Commit | Step | What went in |
|---|---|---|---|---|
| 1 | 21 Dec | 8b992fb | 1 | Setup, model check, BM25 baseline, tools list |
| 2 | 21 Dec | ba3b549 | 2 | Encoder check, Kaggle encoding script, FAISS builder |
| 3 | 21 Dec | a920040 | 2 | Fix for the relevance-label error |
| 4 | 21 Dec | 1c1d39d | - | Plan, progress log and review documents (a forced update replaced an old twin of the first commit) |
| 5 | 21 Dec | 8ed7b8a | - | Submitted proposal in `paper/`, checklist in the plan, compliance review |
| 6 | 21-22 Dec | 5947f4b | 3 | Kaggle notebook (clean copy) and notebook log |
| 7 | 21-22 Dec | 6a838d5 | 3 | Data source links in `tools.md` |
| 8 | 22 Dec | f7f520e | - | Literature review as text, source map, patch log, helper scripts |

Note on pushes 6 and 7: their commit messages mention an executed run and an encode log.
The Kaggle run has not happened yet, so those files do not exist. History is not rewritten
(that caused trouble before). The real run and its results will come in their own commit.

## Results so far
| Item | Result | Reference |
|---|---|---|
| BM25 nDCG@10 | 0.5079 | MIRACL paper 0.508 |
| BM25 Recall@100 | 0.9088 | MIRACL paper 0.909 |
| Encoder choice | cls pooling, pair format | 20-query test: MRR@10 0.975 |
| mDPR checkpoint | exists, BertModel, 768 dimensions, 711 MB | |
| BM25 MRR@10 (Step 4) | 0.5362 | no published value to compare |
| mDPR fine-tuned, nDCG@10 (Step 4) | 0.6860 | zero-shot mDPR 0.443, BM25 0.508 (MIRACL paper) |
| mDPR fine-tuned, Recall@100 (Step 4) | 0.9477 | zero-shot 0.819, BM25 0.909 |
| mDPR fine-tuned, MRR@10 (Step 4) | 0.7081 | |
| One uncontrolled CPU pass over 411 queries (not energy) | mDPR: encode queries 9.9 s + search 0.9 s; BM25: 17.7 s | single runs, only a first look |
| FAISS index (Step 3) | 297,265 x 768 vectors; `indexes/mdpr_flat.faiss` 871 MB (0.91 GB in decimal units), ids file 2.6 MB | laptop only, not on GitHub |
| Kaggle encoding (Step 3) | 297,265 vectors in 816 s (13.6 min) on a Tesla T4, about 364 passages per second; all checks passed; zip 0.85 GB | `results/step3_encode_log.json` |
| Hybrid RRF (Step 5) | nDCG@10 0.6865, Recall@100 0.9942, MRR@10 0.6976 | `results/scores.csv` |
| Net package energy per query (Steps 7 and 12, equal threads), mean of 10 runs | BM25 0.291 J, mDPR 1.705 J, hybrid 2.286 J, router 1.716 J | `results/perf/equal_threads_runs.csv` |
| First energy runs, **replaced** (threads not equal) | BM25 0.297 J, mDPR 2.150 J, hybrid 2.347 J | `results/perf/runs.csv`, tag `final` |
| Latency per query (equal threads), mean of 10 runs | BM25 27.9 ms, mDPR 83.4 ms, hybrid 114.6 ms, router 84.0 ms | `results/perf/equal_threads_runs.csv` |
| Build energy (Step 8), mean of 5 runs | BM25 index 270.8 J, FAISS index 10.6 J, mDPR encoding 567 kJ (estimated from 5,000 passages) | `results/build_energy.csv` |
| Index sizes (Step 8) | BM25 291 MB, mDPR 916 MB, hybrid 1,207 MB | same file |

## Notes by step
(Short notes after each step: times, sizes, problems.)
