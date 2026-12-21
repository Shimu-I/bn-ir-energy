# Where everything comes from

For every data set, tool, method and number in this project: where it comes from, and which
paper supports it. Reference numbers [n] are the numbers in the submitted proposal
(`paper/proposal_submitted.pdf`). Full details of each paper: `LITERATURE.md`. BibTeX: `references.bib`.

## Reference numbers
| [n] | Paper | Spreadsheet # |
|---|---|---|
| [1] | Cao et al. 2020, accurate and reliable energy measurement of NLP models | 2 |
| [2] | Das et al. 2022, Anwesha, Bangla search | 8 |
| [3] | Deng et al. 2026, language-energy divide | S5 |
| [4] | Guo et al. 2026, energy-saving techniques in RAG | 6 |
| [5] | Kim et al. 2026, QuDAR | 7 |
| [6] | Litschko et al. 2022, cross-lingual retrieval with multilingual encoders | 4 |
| [7] | Liu et al. 2025, XRAG | S1 |
| [8] | Liu et al. 2022, dimension reduction with a conditional autoencoder | 3 |
| [9] | Park and Lee 2025, language preference of multilingual RAG | S2 |
| [10] | Ranaldi et al. 2026, multilingual RAG for knowledge-intensive QA | S3 |
| [11] | Scells et al. 2022, green information retrieval | 1 |
| [12] | Zhang et al. 2023, MIRACL | 5 |

## Data
| Item | Used for | Comes from | Reference |
|---|---|---|---|
| Bengali passages (297,265 from 63,762 articles) | What every method searches | Hugging Face `miracl/miracl-corpus`, folder `miracl-corpus-v1.0-bn` (one file, 59.7 MB) | [12] |
| 411 dev queries, 4,206 judgments; 1,631 training queries | Test set; training queries only for script and timing tests | Hugging Face `miracl/miracl`; Pyserini copy `miracl-v1.0-bn-dev` | [12] |
| Published Bengali scores: BM25 0.508 / 0.909, zero-shot mDPR 0.443 / 0.819, zero-shot hybrid 0.654 / 0.932 (nDCG@10 / Recall@100) | Check that our BM25 is right; graphs in the paper | MIRACL paper | [12] |
| MIRACL project page | Where the data is announced | https://github.com/project-miracl/miracl | [12] |

## Models and tools
| Item | Used for | Comes from | Reference |
|---|---|---|---|
| mDPR checkpoint `castorini/mdpr-tied-pft-msmarco-ft-miracl-bn` | Dense pipeline | Hugging Face (no model card). We checked pooling ourselves (Step 2). | mDPR as a baseline: [12]. Gains from fine-tuning: [6]. No paper for this exact checkpoint in the spreadsheet |
| BM25 with Pyserini | Sparse pipeline | https://github.com/castorini/pyserini | No paper in the spreadsheet |
| FAISS flat index | Exact search over the vectors | `faiss-cpu` package | No paper in the spreadsheet |
| Reciprocal Rank Fusion | Hybrid pipeline | Used as a simple variant in QuDAR | [5] for the use. The original RRF paper is not in the spreadsheet |
| Linux `perf` | Energy counters | Linux tool, our own test on the laptop (idle 47.35 J, load 210.22 J) | No paper in the spreadsheet |
| CodeCarbon | The tool we replaced with `perf` | Used by Scells et al. | [11] |
| Kaggle GPU | Only to make the vectors; energy never measured there | Kaggle free tier | none |

## Methods and ideas
| Idea | Comes from | Reference |
|---|---|---|
| Judge retrieval by energy and emissions, not only quality; offline cost (once) versus online cost (every query); stage-wise measurement; energy formulas | Scells et al. | [11] |
| Software energy estimates can be wrong (2% to 47%); repeat measurements, keep conditions constant, use cool-downs, report variation; our laptop numbers are not checked against a power meter | Cao et al. | [1] |
| Controlled experiment with warm-up, cool-down, repeated trials and statistical tests; latency is not a reliable stand-in for energy | Guo et al. | [4] |
| Smaller dense vectors cut index size and latency (768 to 128 dimensions: 26.0 to 4.3 GB, 17.152 to 3.942 ms); energy not measured there | Liu et al. | [8] |
| Mixing sparse and dense results can beat either one | Kim et al.; MIRACL hybrid | [5], [12] |
| Off-the-shelf multilingual encoders are not always better than older methods; fine-tuning helps | Litschko et al. | [6] |
| Bangla search work reports effectiveness only | Das et al. | [2] |
| Multilingual RAG results; energy depends on the query language (Bengali 2.2 times English for generation) | [7], [9], [10]; [3] | [3], [7], [9], [10] |
| nDCG@10 and Recall@100 as the main quality metrics | MIRACL; MRR@10 also used in [8] | [12], [8] |

## No reference in the spreadsheet
If you want these cited in the paper, send me the BibTeX and I will add it. I will not invent entries.
- Linux `perf`, Pyserini, FAISS, the original BM25 and RRF papers
- The original DPR paper and the paper for the exact Bengali mDPR checkpoint
- Mann-Whitney, Wilcoxon and Holm tests (standard statistics)

## Our own numbers
Everything we measure ourselves comes from files in `results/` and the tables in `PROGRESS.md`. Nothing is copied from a paper unless this file says so.
