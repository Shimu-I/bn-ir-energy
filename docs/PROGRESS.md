# Progress log

Last updated: 29 December 2026. Specification: `paper/proposal_submitted.pdf`.

## Score board
- Updates pushed so far: **27** commits on GitHub (counted on 29 December 2026)
- Steps finished: Steps 1 to 9 and 11 to 13. All experiments are done
- Steps in progress: the paper (Steps 10, 14, 15 and 16). It is written in Word and in Springer LaTeX (16 pages). The author's review and rewording are left
- Reasons for every decision: `DECISIONS.md`. Every script with its time and date: `SCRIPTS.md`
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
| 7 | Full energy runs | Done, repeated with equal threads |
| 8 | Build-stage energy | Done |
| 9 | Analysis | Done, see `results.md` |
| 10 | Paper and repo | Paper written; the author's review is left |
| 11 | Seven ML models as query routers | Done, naive Bayes chosen |
| 12 | Energy of the chosen router | Done: it saves no energy |
| 13 | Extra evaluation measures | Done |
| 14 | Results of Steps 11 to 13 in the paper | Done |
| 15 | Final wording by the author | To do |
| 16 | Springer LaTeX and final check | LaTeX done; the final check comes after Step 15 |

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
| 9 | 22 Dec | f809890 | - | Push log counted by commits |
| 10 | 22 Dec | 4a591b6 | 3 | The real Kaggle run and its log |
| 11 | 22 Dec | 2e13b52 | 4 | mDPR search, evaluation script and scores |
| 12 | 29 Dec | 24e1c69 | 6 | Energy scripts and the pilot |
| 13 | 29 Dec | 8942628 | 5 | Hybrid scores |
| 14 | 29 Dec | 9d8f077 | 7 | Script for the full energy runs |
| 15 | 29 Dec | 538253a | 11 | First router test with three models |
| 16 | 29 Dec | d20091d | 11 | Live router and its pilot run |
| 17 | 29 Dec | f5cab30 | 7 | First full energy runs (replaced later) |
| 18 | 29 Dec | cc6f047 | - | Plan updated |
| 19 | 29 Dec | b4a3a90 | 8 | Energy of building the indexes |
| 20 | 29 Dec | 86fae59 | - | Wording of notes and messages |
| 21 | 29 Dec | f232202 | 9 | Statistics, tables and graph |
| 22 | 29 Dec | f106e46 | 10 | Literature table in LaTeX; power mode and charger notes |
| 23 | 29 Dec | 4e6bde2 | 11, 13 | Seven models and the extra measures |
| 24 | 29 Dec | 2632fe7 | 12 | File guide and the router energy scripts |
| 25 | 29 Dec | b1e4e7b | 12 | Raw files of the first router energy runs (not used) |
| 26 | 29 Dec | 139b2b0 | 7, 12 | Repeat with equal threads and all corrected results |
| 27 | 29 Dec | c052bf9 | - | LaTeX folder ignored by Git |

Note on pushes 6 and 7: their commit messages mention an executed run and an encode log.
The Kaggle run had not happened yet at that time. History is not rewritten
(that caused trouble before). The real run and its results came in push 10.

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
| Query router (Steps 11 and 12) | Naive Bayes chosen. Estimated saving 4.4%, measured saving none (1.716 J against 1.705 J, p = 0.43) | `results/router_energy.csv` |
| Index sizes (Step 8) | BM25 291 MB, mDPR 916 MB, hybrid 1,207 MB | same file |

## Notes by step
Problems and checks of each step are in `REVIEW.md`. Times and dates are in `SCRIPTS.md`.
