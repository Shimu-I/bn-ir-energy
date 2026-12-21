# Patch log

Every patch has a serial number in its file name (`NN-name.patch`). Apply them in order.
Delete each patch file right after applying it. Never commit a patch file.

| No. | File | What it does | Pushed in commit |
|---|---|---|---|
| 01 | `bn-ir-energy-day1.patch` | Repo start: README, scripts 00 and 01, folders | 8b992fb |
| 02 | `docs-tools.patch` | `docs/tools.md` (tool list) | 8b992fb |
| 03 | `encode-faiss.patch` | Encoder check, Kaggle encoding script, FAISS builder | ba3b549 |
| 04 | `fix-encoder-check.patch` | Fix for the relevance-label error | a920040 |
| 05 | `plan-docs.patch` | PLAN, PROGRESS and REVIEW documents | 1c1d39d |
| 06 | `spec-checklist.patch` | Submitted proposal in `paper/`, checklist, compliance review | 8ed7b8a |
| 07 | `kaggle-notebook.patch` | Kaggle notebook for Step 3, notebook log | 5947f4b |
| 08 | `08-data-links.patch` | Data sources and links in `docs/tools.md` | 6a838d5 |
| 09 | `09-literature-docs.patch` | Literature review as .md, `references.bib`, `SOURCES.md` | f7f520e |
| 10 | `10-step3-local-script.patch` | `scripts/step3_local.sh`, `scripts/progress.sh`, this patch log | f7f520e |
| 11 | `11-push-log-fix.patch` | Push log by commit, plan counts pushes by commit | next push |
| 12 | `12-kaggle-run1.patch` | Executed Kaggle notebook, encode log, notebook log, review of the run, progress script fix | next push |
| 13 | `13-step4-mdpr-search.patch` | `05_mdpr_search.py`, `evaluate.sh`, Step 3 marked done | next push |
| 14 | `14-step4-results.patch` | Step 4 scores in `results/scores.csv`, progress and review | next push |
| 15 | `15-step5-hybrid-rrf.patch` | `06_hybrid_rrf.py` (RRF, k = 60, top 1,000) | next push |
