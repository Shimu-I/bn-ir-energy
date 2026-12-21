# Patch log

Every patch has a serial number in its file name (`NN-name.patch`). Apply them in order.
Delete each patch file right after applying it. Never commit a patch file.

| No. | File | What it does | Goes into push |
|---|---|---|---|
| 01 | `bn-ir-energy-day1.patch` | Repo start: README, scripts 00 and 01, folders | P1 |
| 02 | `docs-tools.patch` | `docs/tools.md` (tool list) | P1 |
| 03 | `encode-faiss.patch` | Encoder check, Kaggle encoding script, FAISS builder | P2 |
| 04 | `fix-encoder-check.patch` | Fix for the relevance-label error | P2 |
| 05 | `plan-docs.patch` | PLAN, PROGRESS and REVIEW documents | P3 |
| 06 | `spec-checklist.patch` | Submitted proposal in `paper/`, checklist, compliance review | P4 |
| 07 | `kaggle-notebook.patch` | Kaggle notebook for Step 3, notebook log | P5 |
| 08 | `08-data-links.patch` | Data sources and links in `docs/tools.md` | P5 |
| 09 | `09-literature-docs.patch` | Literature review as .md, `references.bib`, `SOURCES.md` | P5 |
| 10 | `10-step3-local-script.patch` | `scripts/step3_local.sh`, `scripts/progress.sh`, this patch log | P5 |

P1 to P4 are on GitHub. P5 is the Step 3 push: it waits for the Kaggle results.
