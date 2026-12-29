# Machine learning protocol: query router with seven models

Written on 29 December 2026, before `scripts/11_ml_models.py` was run.

**Honest note:** an earlier, smaller router test (`scripts/09_router.py`, three models, one 5-fold split) had
already been run on the same 411 queries, and its scores were known when this plan was written. So this is an
exploratory study, not a fully blind one. The old files are kept and not overwritten.

## Question
Can a small model choose BM25, mDPR or hybrid for each query, so that energy falls without a real loss in quality,
compared with always using mDPR?

## Why these seven models
One model from each main family, so that the comparison tests different ways of learning, not seven versions of one idea.
All must work with few examples (411), and predict in far less time than one search.

| Model | Family | Why it is included |
|---|---|---|
| Logistic regression | Linear | Simple reference; if it wins, nothing more complex is needed |
| Gaussian naive Bayes | Probabilistic | Very few parameters, suits small data |
| k-nearest neighbours | Instance-based | No assumption about the shape of the boundary |
| SVM (RBF kernel) | Kernel | Non-linear, strong on small data |
| Random forest | Bagged trees | Handles mixed features and interactions; best in the earlier test |
| Gradient boosting | Boosted trees | Usually strong on tabular data |
| Small neural network (MLP) | Neural | Tests whether a learned representation helps |

Not included: a single decision tree (the forest covers it), and large neural models or mDPR query vectors as features
(the encoder would use much of the energy we want to save).

## Data, features and label
- 411 development queries. The 1,631 training queries are not used, because mDPR has learned from them.
- Features are known before any search. Text: 7 (length, word count, digits, Latin letters and so on). Index: 5
  (mean, maximum, minimum, spread and sum of word rarity in the BM25 index).
- Label: the method with the best nDCG@10. On a tie, the method that uses less energy.

## Training and tuning
- Nested cross-validation: 5 outer folds (stratified), repeated 5 times with different splits. Every score comes from a
  model that never saw the query.
- Tuning uses 3 inner folds of the training part only. Scaling is fitted inside the folds too.
- Tuning goal: mean nDCG@10 minus 0.01 for each joule per query. BM25 to mDPR gains about 0.096 nDCG per joule, so 0.01 is a
  strict price: quality comes first.
- Safe default: a query goes to mDPR unless the model prefers another method by a margin t (0, 0.1, 0.2 or 0.3, tuned).

## Evaluation
1. **As a classifier:** accuracy, balanced accuracy and macro F1, against always choosing the most common label.
2. **As a search system:** nDCG@10, Recall@100, MRR@10 and energy per query. The energy is **estimated** from the measured
   mean of each method (0.297, 2.150 and 2.347 J), without the router's own cost.
   (Later correction: the equal-thread runs gave 0.291, 1.705 and 2.286 J. The test was repeated with them; see below.)
3. **Against fair references:** always BM25, always mDPR, always hybrid, the perfect choice, and a **random mix with the same
   shares**. Beating the random mix shows that the model learned something.
4. **Statistics:** paired bootstrap over queries (10,000 samples) for 95% confidence intervals; Wilcoxon signed-rank with
   Holm correction over the seven models.
5. **Stability:** spread of nDCG@10 over the 5 repeats.
6. **Cost of the model:** prediction time per query.
7. **Features:** the same test with text features only.
8. **Leakage test:** the same test with shuffled labels must not beat the random mix.

## Decision rule
- A router is **acceptable** if the lower end of the 95% interval of (router minus always mDPR) in nDCG@10 is above -0.02.
  Results for -0.01 and -0.03 are also reported.
- Among acceptable routers, the one with the lowest estimated energy is chosen.
- If none is acceptable, or none beats its random mix, we report that routing did not work.

## Added after the runs (29 December 2026, evening)
- The first energy runs did not use the same thread count for every method (`REVIEW.md`, Step 7). The same script was run again
  with the corrected energy: `results/ml_equal_threads/`. The rule, features and folds did not change.
- Naive Bayes is still chosen, with an estimated saving of 4.4%. The neural network has almost the same estimate, but it does not beat its random mix.
- **Measured result:** the naive Bayes router uses 1.716 J per query, always mDPR uses 1.705 J (p = 0.43). The estimated saving was not
  found in the measurement. The measured router is the one tuned before the correction; 99.7% of its choices are the same.
