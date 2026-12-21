# Progress log

Last updated: 21 December 2026. Specification: `paper/proposal_submitted.pdf`.

## Score board
- Planned pushes: **12**
- Confirmed on GitHub: **3** (P1, P2, P3)
- Waiting for your push: **1** (P4, the submitted proposal and checklist)
- Left after that: **8** (P5 to P12)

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
| 3 | Kaggle encoding and FAISS index | Next |
| 4 | mDPR search | Not started |
| 5 | Hybrid RRF | Not started |
| 6 | Energy pilot | Not started |
| 7 | Full energy runs | Not started |
| 8 | Build-stage energy | Not started |
| 9 | Analysis | Not started |
| 10 | Paper and repo | Not started |

## Push log
| Push | Date | Step | What went in | Status |
|---|---|---|---|---|
| P1 | 21 Dec | 1 | Setup, model check, BM25 baseline, tools list | On GitHub |
| P2 | 21 Dec | 2 | Encoder check, Kaggle encoding script, FAISS builder, fix | On GitHub |
| P3 | 21 Dec | - | Plan, progress log, review documents | On GitHub (commit 1c1d39d, after a forced update that replaced an old twin of the first commit) |
| P4 | 21 Dec | - | Submitted proposal PDF in `paper/`, checklist in the plan, compliance review | Waiting for your push |

## Results so far
| Item | Result | Reference |
|---|---|---|
| BM25 nDCG@10 | 0.5079 | MIRACL paper 0.508 |
| BM25 Recall@100 | 0.9088 | MIRACL paper 0.909 |
| Encoder choice | cls pooling, pair format | 20-query test: MRR@10 0.975 |
| mDPR checkpoint | exists, BertModel, 768 dimensions, 711 MB | |

## Notes by step
(Claude adds a short note here after each step: times, sizes, problems.)
