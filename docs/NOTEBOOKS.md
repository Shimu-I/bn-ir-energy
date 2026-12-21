# Notebook log

Every notebook used in this project is kept in `notebooks/`. The clean version has no output.
After a real run, the downloaded copy **with outputs** is saved next to it as `..._runN.ipynb`,
so the result can be read later without running anything again.

Rules
- Kaggle is only for work that needs a GPU. Energy is never measured on Kaggle.
- One row per run. Never delete an old run; add a new row.
- Small result files from a run (like the encode log) go to `results/`.

| Notebook | Step | Where | Purpose | Run | Date | Time | Result | Files |
|---|---|---|---|---|---|---|---|---|
| `step3_kaggle_encode.ipynb` | 3 | Kaggle GPU | Encode all 297,265 Bengali passages with mDPR (cls, pair) | not run yet | | | | |
| `step3_kaggle_encode_run1.ipynb` (executed copy of the row above) | 3 | Kaggle, Tesla T4 | Same as above | Run 1, all checks passed | Started 2026-12-21 20:42 (Kaggle clock) | 816 s (13.6 min) | 297,265 vectors, 768 numbers each, all ids unique, no bad values; zip 0.85 GB | `notebooks/step3_kaggle_encode_run1.ipynb`, `results/step3_encode_log.json` |
