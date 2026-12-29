# Terms: the hard words of the paper in simple English

Last update: 29 December 2026. Each word has two parts: **what it means**, and **how this study uses it**.
To see the same words in a worked example with real numbers, read [TEN_SAMPLES.md](TEN_SAMPLES.md).

| Part | Words about |
|---|---|
| [A](#a-basic-search-words) | Basic search words |
| [B](#b-bm25-and-word-search) | BM25 and word search |
| [C](#c-mdpr-and-search-by-meaning) | mDPR and search by meaning |
| [D](#d-the-hybrid) | The hybrid |
| [E](#e-quality-measures) | Quality measures |
| [F](#f-energy-and-speed) | Energy and speed |
| [G](#g-statistics) | Statistics |
| [H](#h-query-router-and-machine-learning) | Query router and machine learning |
| [I](#i-research-words) | Research words |
| [J](#j-names-in-the-related-work) | Names in the related work |
| [K](#k-tools-and-software) | Tools and software |

## A. Basic search words

| Word | What it means | In this study |
|---|---|---|
| **Information retrieval (IR)** | Finding the right texts for a question in a large collection. A search engine does this. | The whole study is about IR in Bengali. |
| **Retrieval** | The search itself: getting passages back for a question. | Three retrieval methods are compared. |
| **Query** | The question that a person types. | 411 Bengali queries give all final results. |
| **Passage** | A short piece of text, about one paragraph. | 297,265 passages from 63,762 Bengali Wikipedia articles. |
| **Relevant** | The passage helps to answer the query. | People decided this, not a program. |
| **Relevance judgment** | A note made by a person: this passage is relevant to this query, or it is not. | 4,206 judgments. They are the answer key. |
| **Rank** | The position in a sorted list. Rank 1 is the first place. | A good method puts relevant passages at rank 1, 2, 3. |
| **Ranked list** | All results sorted from best to worst. | Each method returns 1,000 passages for each query. |
| **Top 10, "@10"** | Only the first 10 results are counted. | nDCG@10 looks at ranks 1 to 10. |
| **Index** | A prepared structure that makes search fast, like the index at the back of a book. | BM25 and mDPR each need their own index. |
| **Offline / online** | Offline: done once, before anyone searches. Online: done again for every query. | Building an index is offline. Answering a query is online. |
| **Baseline** | A known, simple method that others are compared with. | BM25 is the baseline. |
| **Benchmark** | A public dataset with an answer key, so that everybody can compare methods fairly. | MIRACL. |
| **Development set / training set** | Training data teach a model. Development data are kept to test it. | 411 development queries for results. The 1,631 training queries only tested scripts and timing, because mDPR had already learned from them. |
| **Low-resource language** | A language with few datasets and tools compared with English. | Bengali. |
| **Re-ranker** | A second, slower step that sorts the first results again. | Not used here. It could use the first 100 passages of the hybrid. |

## B. BM25 and word search

| Word | What it means | In this study |
|---|---|---|
| **Sparse retrieval** | Search by matching words. "Sparse" means mostly empty: each passage has only a few of all possible words. | BM25 is the sparse method. |
| **BM25** | A formula that scores a passage by the query words in it. More matches and rarer words give a higher score. Long passages get a small penalty. | The method with the lowest energy: 0.291 J per query. |
| **Inverted index** | A list that goes from each word to the passages that contain it. | BM25 searches in it. |
| **Text analyzer** | It cuts text into words, removes very common words, and shortens words to a base form. | The Bengali analyzer turns জীবনানন্দ into জিবনানন্দ and removes কী. |
| **Term** | A word after the analyzer has cleaned it. | BM25 compares terms, not the original words. |
| **Term frequency (tf)** | How many times a term is in one passage. | More is better, but the 10th time adds much less than the first. |
| **Document frequency (df)** | How many passages contain the term. | A low number means a rare word. |
| **IDF (inverse document frequency)** | A number for how rare a word is. Rare word: high IDF. | Used inside BM25, and also for 5 router features. |
| **tf-idf** | An older score: term frequency times IDF. | Used in an earlier Bangla study, not here. |
| **Vocabulary mismatch** | The question and the passage say the same thing with different words. | BM25 can miss such passages. mDPR often finds them. |

## C. mDPR and search by meaning

| Word | What it means | In this study |
|---|---|---|
| **Dense retrieval** | Search by comparing meaning, written as lists of numbers. "Dense" means that every number in the list is used. | mDPR is the dense method. |
| **DPR** | Dense Passage Retrieval, a neural search method. | The base idea of mDPR. |
| **mDPR** | Multilingual DPR. "m" means that it works for many languages. | We use a public version that was already fine-tuned on Bengali. |
| **Neural model / neural network** | A program that learned from many examples. It has many small calculating units. | mDPR is one. A small one is also among the seven router models. |
| **Encode, encoder** | To turn text into a vector. The encoder is the model that does it. | Passages are encoded once. Each query is encoded when it arrives. |
| **Vector** | A list of numbers. | Each passage and each query becomes 768 numbers. |
| **768-dimensional** | The list has 768 numbers. | Fixed by the design of the model. |
| **Similarity score (inner product)** | Multiply the two vectors number by number and add everything. A higher result means closer meaning. | FAISS sorts passages by this score. |
| **FAISS** | A free tool for fast search in vectors. | It stores and searches the passage vectors. |
| **Exact index** | Every passage is compared. Nothing is skipped. | We use an exact index, so no result is lost for speed. |
| **Fine-tuning** | Extra training of a finished model on one task or language. | Somebody else fine-tuned mDPR on Bengali MIRACL. We did not train it. |
| **Multilingual / cross-lingual** | Multilingual: works in many languages. Cross-lingual: the question is in one language and the text in another. | Our search is Bengali to Bengali. |

## D. The hybrid

| Word | What it means | In this study |
|---|---|---|
| **Hybrid retrieval** | Two kinds of search used together. | BM25 and mDPR run one after the other. |
| **Fusion** | Joining two result lists into one. | Done with RRF. |
| **Reciprocal Rank Fusion (RRF)** | Each list gives a passage `1 ÷ (60 + its rank)`. The parts are added. "Reciprocal" means "1 divided by". | It uses only ranks, because BM25 and mDPR scores are on different scales. |
| **k = 60** | The fixed number in RRF. It keeps rank 1 from being far too strong. | 60 was chosen before. Values from 10 to 200 were also tested. |
| **Sensitivity test** | Change one setting and see if the result changes. | Done for k. The main finding stayed the same. |

## E. Quality measures

All of them go from 0 (worst) to 1 (best).

| Word | What it means | In this study |
|---|---|---|
| **Retrieval effectiveness** | How good the search results are. The paper also says "quality". | One half of the comparison. The other half is energy. |
| **DCG** | Discounted cumulative gain. Each relevant passage gives points. The points get smaller further down the list: `1 ÷ log2(rank + 1)`. | The first half of nDCG. |
| **nDCG@10** | The DCG of our first 10 results, divided by the best DCG that is possible. "n" means normalized: always between 0 and 1. | Main measure. BM25 0.508, mDPR 0.686, hybrid 0.686. |
| **Recall@100** | The share of all relevant passages that are in the first 100 results. | Main measure. BM25 0.909, mDPR 0.948, hybrid 0.994. |
| **MRR@10** | Mean reciprocal rank. `1 ÷ rank` of the first relevant passage, then the mean over all queries. | Supporting measure: how early does the first good passage come? |
| **Precision@10** | The share of the first 10 results that are relevant. | Supporting measure. |
| **MAP** | Mean average precision. It looks at the precision each time a relevant passage appears, then takes the mean. | Supporting measure for the whole list. |
| **Supporting measure** | An extra measure that checks if the main result still holds. | Six of them. |

## F. Energy and speed

| Word | What it means | In this study |
|---|---|---|
| **Joule (J)** | The unit of energy. 1 joule is 1 watt for 1 second. | Energy per query is in joules. |
| **Watt (W), power** | How fast energy is used. Energy = power × time. | mDPR drew 22.0 W, BM25 12.0 W. |
| **kJ, kWh** | 1 kJ = 1,000 J. 1 kWh = 3,600,000 J, the unit on an electricity bill. | Encoding all passages: about 567 kJ (estimated). |
| **Idle power** | The power the computer uses when it does nothing. | Read for 30 seconds before each run: 1.53 to 1.61 W. |
| **Net energy** | Total energy minus idle energy. Only the work of the search remains. | The main energy number of the paper. |
| **Processor package** | The processor chip with everything inside it. | Only this is measured, not the screen, memory or disk. |
| **Energy counter** | A part of the processor that counts used energy. | Read with Linux `perf`. |
| **Warm-up** | A first pass that is not counted, because the first queries are often slower. | One pass of the queries before each run. |
| **Cool-down** | A pause, so that heat from the work before does not change the next reading. | 60 seconds. |
| **Pass** | All 411 queries once. | A run uses whole passes and lasts at least 30 seconds. |
| **Run / repetition** | One complete measurement. | 10 runs for each method, 5 for each build stage. |
| **Random order** | The runs are mixed, so that no method always gets the cool or the warm laptop. | Used for all 40 query runs. |
| **Thread** | One line of work in the processor. More threads work at the same time. | 6 for every method. A first session was unfair (12 against 6) and was replaced. |
| **Latency** | Waiting time for one query. | BM25 27.9 ms, mDPR 83.4 ms, hybrid 114.6 ms. |
| **95th percentile latency** | 95 of 100 queries are faster than this. It shows the slow cases. | Reported for each method. |
| **Peak memory (MiB)** | The most memory used at one moment. | BM25 1,373, mDPR 2,310, hybrid 2,646 MiB. |
| **Energy-delay product (EDP)** | Energy × time. It is low only when a method is cheap **and** fast. | BM25 0.008, mDPR 0.142, hybrid 0.262 J·s. |
| **Trade-off** | You get more of one thing, but you pay with another. | Better quality costs more energy. |
| **Incremental cost** | Extra energy ÷ extra quality. | BM25 to mDPR: 0.08 J for each 0.01 of nDCG@10. |
| **Dominated method** | It uses more energy and is not better. There is no reason to choose it. | On the two main measures, no method is dominated. |
| **Green IR** | Research that counts the energy of search, not only its quality. | The research area of this study. |
| **kgCO2e** | Kilograms of CO2 emissions, a measure for the climate. | Used by Scells et al. We report joules instead. |

## G. Statistics

| Word | What it means | In this study |
|---|---|---|
| **Mean / median** | Mean: the average. Median: the middle value of the sorted list. | Both are given for energy. |
| **Standard deviation (SD)** | How far the values are spread around the mean. Small SD: the runs agree. | At most 1.2% of the mean for the energy runs. |
| **95% confidence interval** | A range that shows how exact a mean is. If we repeated the study many times, about 95 of 100 such ranges would contain the true value. | nDCG@10 of mDPR: 0.686 (0.655 to 0.717). |
| **Statistical test** | A check: is the difference real, or could it be luck? | Used for each pair of methods. |
| **p value** | How often luck alone would give a difference at least this big, if there were no real difference. Small p: luck is a poor explanation. | Below 0.05 we say "clear" or "significant". |
| **Statistically significant** | The p value is below the limit. It does **not** mean "large" or "important". | The limit is 0.05. |
| **No clear difference** | We did not find enough evidence. It does **not** prove that two methods are equal. | mDPR and hybrid on nDCG@10: p = 0.43. |
| **Paired data** | The same query gets a score from both methods, so we compare query by query. | Quality scores are paired. |
| **Wilcoxon signed-rank test** | See below. | For quality. |
| **Mann–Whitney test** | See below. | For energy and latency. |
| **Holm correction** | See below. | For the three pairs of methods. |

### Wilcoxon signed-rank test, step by step

It compares two methods on the **same** queries.

1. For each query, take the difference of the two scores.
2. Leave out the queries with no difference.
3. **Rank** the differences by size, without looking at plus or minus. The smallest gets rank 1. Equal sizes share the mean rank.
4. Give each rank its **sign** back: plus if method B was better, minus if method A was better. This is why it is called "signed-rank".
5. Add the plus ranks and add the minus ranks. If the two sums are very different, one method is clearly better.

- **Attention:** the word "rank" here is the rank of a *difference*. It is not the rank of a passage in a search list.
- **Why this test:** many queries have a score of exactly 0 or 1, so the differences do not form the bell shape that a t-test expects.
- **Example with numbers:** Step 6 in [TEN_SAMPLES.md](TEN_SAMPLES.md#step-6-could-it-be-luck).

### Mann–Whitney test

It compares two **separate** groups. Take one run of BM25 and one run of mDPR, and ask which used more energy. Do this for all pairs: 10 × 10 = 100. In our data, mDPR used more in 100 of 100 pairs, so the difference is clear.

- **Why not Wilcoxon here:** run 3 of BM25 has nothing to do with run 3 of mDPR. The runs are not pairs.

### Holm correction

When you make many tests, one may look significant only by luck. Holm makes the tests stricter. Sort the p values. With three tests, the smallest is multiplied by 3, the next by 2, the last by 1. A corrected value may never be smaller than the one before it.

## H. Query router and machine learning

| Word | What it means | In this study |
|---|---|---|
| **Query router** | A small model that reads the query and picks one search method. | It picks BM25, mDPR or the hybrid. It is not a fourth search method. |
| **Machine learning (ML)** | The program learns a rule from examples. Nobody writes the rule by hand. | Seven ML models were compared. |
| **Classifier** | A model that puts each example in one of a few groups. | Three groups: BM25, mDPR, hybrid. |
| **Feature** | One number that describes the query. | 12: seven from the text, five about word rarity. |
| **Label** | The correct answer that is used for learning. | The method with the best nDCG@10. Ties go to the method with less energy. |
| **Naive Bayes** | It asks which group usually has numbers like these. "Naive" because it treats each feature as independent. | The selected router. |
| **Logistic regression** | Gives each feature a weight and adds them. | Compared. |
| **k-nearest neighbours** | Looks at the most similar old queries and copies their answer. | Compared. |
| **Support vector machine (SVM)** | Draws the widest border between the groups. | Compared. It always chose mDPR. |
| **Random forest** | Many decision trees vote. | Compared. |
| **Gradient boosting** | Trees one after another. Each repairs errors of the ones before. | Compared. |
| **Neural network (MLP)** | A small network with one hidden layer. | Compared. |
| **Cross-validation** | Split the data in parts. Learn from some parts, test on the other, then change. | Five parts ("folds"), repeated 5 times. |
| **Fold** | One of the parts. | About 82 queries. |
| **Nested** | The settings of the model are also chosen inside the learning part only. The test part stays unseen. | This keeps the test honest. |
| **Data leakage** | The model sees the answers of the test by mistake. The score looks too good. | Checked by shuffling the labels. No sign was found. |
| **Label shuffling** | Mix the correct answers at random. A model should then learn nothing useful. | No model beat its random mix. |
| **Random mix** | Use the methods in the same shares as the router, but choose by chance. | A useful router must beat it. |
| **Mix gain** | How much the router is better than the random mix. | 0.013 for Naive Bayes. The evidence is weak. |
| **Loss limit 0.02** | How much quality a router may lose at most. | Compared with always using mDPR. |
| **Exploratory** | A first look, not a final proof. | The router part, because we had seen an earlier test on the same queries. |
| **Estimated / measured saving** | Estimated: calculated from the choices. Measured: read from the energy counter. | Estimated 4.4%. Measured: no saving (1.716 J against 1.705 J, p = 0.43). |

## I. Research words

| Word | What it means | In this study |
|---|---|---|
| **Research question (RQ)** | The question that the study must answer. | RQ1 to RQ5. |
| **Research gap** | What earlier studies did not do. | None of the reviewed studies measured both energy and quality for Bengali search. |
| **Controlled experiment** | Only one thing changes. Everything else stays the same. | Only the search method changes. |
| **Evaluation protocol** | The fixed rules for measuring and comparing. | Table 2 of the paper. |
| **Validation** | A check that the system works correctly. | Our BM25 reached the published score, 0.508. |
| **Reproducible** | Another person can repeat the work and get the same. | The scripts and raw readings are saved. |
| **Limitation** | What the study cannot show. | One dataset, one laptop, processor energy only. |

## J. Names in the related work

| Word | What it means |
|---|---|
| **MIRACL** | The public search dataset in 18 languages that we use. |
| **MS MARCO, BEIR, CLEF 2003** | Other public search datasets. |
| **SQuAD, MKQA, MLQA, XOR-TyDi QA, CRAG, Belebele** | Public question-and-answer datasets. |
| **RAG** | Retrieval-augmented generation: search first, then a language model writes an answer. We do not generate answers. |
| **XRAG** | A test set for RAG with several languages. |
| **QuDAR** | A hybrid that chooses the weight of each method for every query. |
| **monoBERT** | A neural re-ranker. Good, but it needs much energy. |
| **Autoencoder** | A network that makes vectors shorter. |
| **Token** | A word or a piece of a word, as a language model reads it. |
| **Power meter** | A device that measures electricity from outside. We did not use one. |

## K. Tools and software

| Word | What it is | What we used it for |
|---|---|---|
| **perf** | A Linux tool that reads the counters of the processor. | All energy readings. |
| **Pyserini** | A free search toolkit. | BM25 and the ready-made Bengali index. |
| **PyTorch, Transformers** | Free tools to run neural models. | mDPR. |
| **scikit-learn** | A free machine learning toolkit. | The seven router models. |
| **Kaggle, GPU** | Kaggle is a website that lends computers. A GPU is a chip that is fast for neural models. | Making the passage vectors: 13.6 minutes there, about 8 hours (estimated) on the laptop. |
