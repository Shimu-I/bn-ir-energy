# Literature review (from the spreadsheet)

Source: `Green_literature_Review_with_bib_tex_files.xlsx` (3 sheets). This file is the Literature Review sheet
turned into text so it can be read and searched. Related files: `LITERATURE_GAPS.md` (Gap Analysis sheet),
`LITERATURE_FLOWS.md` (Methodology Flows sheet), `references.bib` (BibTeX, verbatim), `SOURCES.md` (where each data set, tool and method of this project comes from).

Left out on purpose: the verbatim abstract column (the repo is public). Read each abstract at the paper link, or in the spreadsheet on your laptop.
The year column of the supporting papers is marked "inferred" in the spreadsheet.

## Index

| # | Paper | Year and venue | Link | Proposal ref |
|---|---|---|---|---|
| 1 | Reduce, Reuse, Recycle: Green Information Retrieval Research | 2022 | https://dl.acm.org/doi/abs/10.1145/3477495.3531766 | [11] |
| 2 | Towards Accurate and Reliable Energy Measurement of NLP Models | 2020 (SustaiNLP Workshop, Online, 20 Nov 2020, pp. 141–148) | https://aclanthology.org/2020.sustainlp-1.19/ | [1] |
| 3 | Dimension Reduction for Efficient Dense Retrieval via Conditional Autoencoder | 2022 (EMNLP 2022, 7–11 Dec 2022, pp. 5692–5698) | https://aclanthology.org/2022.emnlp-main.384/ | [8] |
| 4 | On cross-lingual retrieval with multilingual text encoders | 2022 (published online 7 March 2022; extension of an ECIR 2021 paper) | https://dl.acm.org/doi/abs/10.1007/s10791-022-09406-x | [6] |
| 5 | MIRACL: A Multilingual Retrieval Dataset Covering 18 Diverse Languages | 2023 (TACL vol. 11; annotation April–September 2022; WSDM Cup 2023 referenced) | https://aclanthology.org/2023.tacl-1.63/ | [12] |
| 6 | On the Effectiveness of Proposed Techniques to Reduce Energy Consumption in RAG Systems: A Controlled Experiment | 2026 | https://dl.acm.org/doi/10.1145/3786581.3786932 | [4] |
| 7 | QuDAR: Query-Wise Dual-Perspective Adaptive Retrieval | 2026 (ACL 2026, 64th Annual Meeting, July 2–7, 2026, pp. 38662–38679) | https://aclanthology.org/2026.acl-long.1791/ | [5] |
| 8 | Revisiting Anwesha: Enhancing Personalised and Natural Search in Bangla | 2022 | https://aclanthology.org/2022.icon-main.24/ | [2] |
| S1 | XRAG: Cross-lingual Retrieval-Augmented Generation | 2025* (*not printed; inferred from 2025 citations, Claude 3.7 use and news dated Jun–Nov 2024; venue not stated) | https://aclanthology.org/2025.findings-emnlp.849/ | [7] |
| S2 | Investigating Language Preference of Multilingual RAG Systems | 2025* (*not printed; inferred from a 2025 ICLR reference and 2025 scholarship acknowledgement; venue not stated) | https://aclanthology.org/2025.findings-acl.295/ | [9] |
| S3 | Multilingual Retrieval-Augmented Generation for Knowledge-Intensive Question Answering Task | 2025* (*not printed; inferred from 2025 citations and 'access verified 10.09.2025'; venue not stated) | https://aclanthology.org/2026.findings-eacl.35/ | [10] |
| S5 | The Language–Energy Divide: Measuring Energy Costs of Multilingual LLM Inference | 2026* (*not printed; inferred from 2026 citations; venue not stated) | https://aclanthology.org/2026.emnlp-main.2113/ | [3] |

## 1. Reduce, Reuse, Recycle: Green Information Retrieval Research

- **Authors and venue:** (H. Scells, S. Zhuang, G. Zuccon; SIGIR '22, Madrid)
- **Year:** 2022
- **Link:** https://dl.acm.org/doi/abs/10.1145/3477495.3531766
- **Cited in the proposal as:** [11]

**Research objective**
- Perspective paper with four aims: (1) review Green literature in IR and related domains to find transferable techniques; (2) provide measures for power usage and emissions of IR research; (3) report power/emission impacts of current IR methods; (4) provide a 'reduce, reuse, recycle' framework to guide Green IR research.
- Argues that emissions from IR research and production deployment can be considerable.

**Methodology and experimental setup**
- Literature review of NLP/ML and IR green work.
- Adopts Strubell et al.'s formulas: p_t = Ω·t·(pc + pr + pg)/1000 (kWh); kgCO2e = θ·p_t; production estimate kgCO2e = θ·Δq·pq.
- Compares 'traditional' vs 'neural' IR, and offline costs (training, indexing, expansion) vs online costs (retrieval/re-ranking). Each pipeline stage is measured separately.
- Also estimates emissions of the search stage in production at different query volumes (x-axis up to 10M queries/hour).
- Run on institutional HPC cluster; PUE (Ω) = 1.89; θ = 765.9 (Queensland, January 2022; printed as kgCO2e/kWh in the paper, but its own Table 2 only works if it is g/kWh).
- Code and data released at github.com/ielab/green-ir.

**Models and datasets**
- Collection: MS MARCO v1 (passage); LambdaMART trained on Yahoo! C14B with a synthetic evaluation collection oversampled from the C14B test portion.
- BM25 (pyserini); LambdaMART (LightGBM).
- DPR (bert-base-uncased, BM25 hard negatives, 150K updates, FAISS).
- monoBERT (bert-large-uncased, re-ranks top-1,000 BM25 passages, two Tesla V100 GPUs, 70K updates).
- TILDEv2 and uniCOIL, each with TILDE or docTquery passage expansion (docTquery run on a 2,560-passage sample to estimate overall time).

**Energy measurement**
- CodeCarbon library records power (W) and running time (s); converted to kWh and kgCO2e via Equations 1–3.
- Table 1 lists other libraries: pyJoules, energyusage, Carbontracker, Experiment Impact Tracker, Cumulator (with CPU/DRAM/GPU/Network coverage).
- Alternative measures discussed: floating point operations (FPO) and Schwartz et al.'s Red AI cost; Life Cycle Assessment considered too resource-intensive.
- Not measured: network transfer cost; LambdaMART feature extraction cost.

**Main findings**
- BM25 and LambdaMART emissions are several orders of magnitude lower than neural methods (total 0.0017 and 0.0019 kgCO2e).
- Neural pipelines (total kgCO2e): DPR 5.96; monoBERT 52.65 (about 5–9x the DPR and TILDE/uniCOIL-with-TILDE pipelines, but less than the docTquery pipelines; its training, 44.38, is about 8–9x the training of other neural methods); TILDEv2 9.72 with TILDE expansion vs 138.41 with docTquery; uniCOIL 7.85 vs 136.54.
- docTquery expansion: 760.48 h, 169.06 kWh, 129.49 kgCO2e (about 70x running time of TILDE, over 100x emissions).
- Training is the most expensive step (excluding expansion).
- In production, uniCOIL run for a year would not match one Melbourne–Madrid flight; monoBERT would in about one hour. TILDEv2 is second best behind BM25 in production.
- More effectiveness costs more power, but gains in effectiveness flatten while emissions keep rising.
- Conclusion: IR currently produces relatively low emissions compared with related domains like NLP.

**Limitations and future work**
- Limitations: only one traditional model (BM25); older neural/word-embedding models not studied; passage retrieval and ad hoc search only; single collection (MS MARCO); costs of extensive model pre-training not included; production estimates are lower bounds (single machine, no caching or load balancing).
- Future work: caching in production; effective and power-efficient query expansion with pre-trained models; IR-specific pre-trained models; scaling end-to-end models (e.g., DSI) to large collections; distributed search; other IR tasks.

**Relevance to our research**
- Gives the emission formulas and the CodeCarbon-based measurement procedure for reporting kWh/kgCO2e, plus a table of measurement tools.
- Shows efficiency (latency) is not the same as power usage; GPU parallelism hides cumulative work.
- Notes that machine-translation work (Yusuf et al.) found some language pairs emit more to train, flagged as relevant to cross-lingual IR.
- Reduce/reuse/recycle framework (e.g., CPU-based inference, pre-indexed collections, reusing collections like MS MARCO).

**Summary**
A 2022 perspective paper on the carbon cost of search (information retrieval) research. The authors measured power use of classic and neural search methods on MS MARCO with CodeCarbon. BM25 and LambdaMART are tiny (about 0.002 kgCO2e in total), while neural methods use far more: monoBERT 52.65 kgCO2e, and document expansion with docTquery 129.49 kgCO2e. Training is the most expensive step. The paper offers formulas, a list of measurement tools and a 'reduce, reuse, recycle' framework.

---

## 2. Towards Accurate and Reliable Energy Measurement of NLP Models

- **Authors and venue:** (Q. Cao, A. Balasubramanian, N. Balasubramanian; Stony Brook University)
- **Year:** 2020 (SustaiNLP Workshop, Online, 20 Nov 2020, pp. 141–148)
- **Link:** https://aclanthology.org/2020.sustainlp-1.19/
- **Cited in the proposal as:** [1]

**Research objective**
- Show that existing software-based energy measurements are not accurate because they ignore hardware differences and how resource utilization affects energy.
- Quantify the error of software-based measurement against a hardware power meter, and show how inaccuracy can lead to wrong design choices.

**Methodology and experimental setup**
- Energy of inference for a question answering task; 1,000 random questions from SQuAD 1.1 dev; 10 runs per setting (mean and standard deviation reported).
- Batch sizes 1 and 2–16 (step 2); 1 GPU for main results, plus 2 GPUs on PC1 and 1 GPU on PC2 to test hardware sensitivity.
- PCs cooled down after each run; standby power checked before runs; no other applications running.
- End-to-end energy/latency, except §3.4 (prediction only).
- PyTorch 1.6 with HuggingFace Transformers.

**Models and datasets**
- Models: BERT-base, RoBERTa-base, MobileBERT, DistilBERT, fine-tuned for QA.
- Dataset: SQuAD v1.1 (EM/F1: BERT-base 80.8/88.2; RoBERTa-base 83.0/90.4; MobileBERT 82.6/90.0; DistilBERT 79.1/86.8).
- PC1: Intel i9-7900X, 32 GiB, 2× GTX 1080 Ti. PC2: Intel i7-6800K, 32 GiB, 2× GTX 1070.

**Energy measurement**
- Hardware (ground truth): WattsUp power meter powers the PC and records current and voltage every 1 second; e = Σ V_t · I_t.
- Software: experiment-impact-tracker (Henderson et al.), a linear model e_total = PUE · Σ(p_dram·e_dram + p_cpu·e_cpu + p_gpu·e_gpu).
- Error = |true energy − software energy| / true energy.

**Main findings**
- Software error ranges from 2% to 47%; in over 90% of runs error is at least 20%, and in a fifth of runs at least 30%. Average error: BERT-base 26%, RoBERTa-base 47%, MobileBERT 30%, DistilBERT 36% (the intro and conclusion state about 20% on average; the abstract gives no number). Paper inconsistency: the maximum error is given as 47%, which equals RoBERTa-base's average, so one of the two figures is likely wrong.
- Software standard deviations are about 2x those of the hardware meter.
- Error patterns differ with hardware setup; two GPUs on one machine caused more error.
- Design-choice impact: hardware shows RoBERTa-base uses 13% more energy than BERT-base (for 2.2% more correct answers); software estimates 25% and at batch sizes 6 and 8 shows RoBERTa using less energy than BERT. MobileBERT answers 3.5% more questions correctly with 13% more energy than DistilBERT, yet software suggests MobileBERT is more efficient at several batch sizes.
- Latency and energy interact non-trivially: at batch sizes below 10, energy savings exceed latency gains; at larger batches they are roughly proportional.

**Limitations and future work**
- Limitations: 1-second sampling is coarse for energy within a single inference; tail power and energy distortion also affect hardware meters; unclear how much energy CPU, GPU or memory each use.
- Future work: fine-grained energy measurement; fine-grained power estimation and profiling; more accurate estimation models that account for hardware variability and the non-linear utilization–energy relationship; calibrating software energy with hardware meters; variable (calibrated) PUE.

**Relevance to our research**
- Directly evaluates the kind of software-based, utilization-times-power estimation (Strubell et al., Henderson et al.) that Paper 1 builds on, and finds it can be inaccurate and unreliable.
- Recommends hardware power meters, possibly used to calibrate software energy values.
- Shows energy and latency can lead to different conclusions, so latency alone is not a reliable proxy.
- Covers NLP inference energy only, not retrieval.

**Summary**
This paper checks how accurate software energy tools are for NLP models, by comparing them with a real hardware power meter. The software estimates were wrong by 2% to 47% (26% to 47% on average per model), and in some cases they picked the wrong model as the more energy-efficient one. Latency was also not a reliable stand-in for energy. The authors suggest hardware meters, or calibrating software tools with them.

---

## 3. Dimension Reduction for Efficient Dense Retrieval via Conditional Autoencoder

- **Authors and venue:** (Z. Liu, H. Zhang, C. Xiong, Z. Liu, Y. Gu, X. Li; Northeastern Univ., Microsoft Research, Tsinghua Univ.)
- **Year:** 2022 (EMNLP 2022, 7–11 Dec 2022, pp. 5692–5698)
- **Link:** https://aclanthology.org/2022.emnlp-main.384/
- **Cited in the proposal as:** [8]

**Research objective**
- Reduce the embedding dimensions of dense retrievers, because high-dimensional embeddings lead to larger index storage and higher retrieval latency.
- Propose a Conditional Autoencoder (ConAE) that compresses embeddings, keeps the embedding distribution, and recovers ranking features, with comparable ranking performance to the teacher.

**Methodology and experimental setup**
- ConAE sits between query/document encoding and index building. Encoder: two linear layers compress K-dim (768) embeddings to L-dim (256, 128 or 64). KL-divergence loss makes compressed embeddings mimic the teacher's score distribution over top documents.
- Decoder: a linear layer maps back to K-dim; max-margin losses Lq and Ld align with original embeddings. Total loss L = L_KL + λLq + λLd (λ = 0.1); top-100 documents from teacher.
- Flat (exact) FAISS index; also HNSW approximate search. Adam optimizer; learning rate 2e-6 (ANCE) and 0.001 (others); 7 negatives for CE/ANCE, 1 for ConAE.
- Four experiments: overall performance, ablation (w/o Decoder, w/o KL), t-SNE visualization, HNSW retrieval.

**Models and datasets**
- Teacher: ANCE (768-d). Baselines: PCA, CE (Ma et al., 2021), and ANCE continued-training at lower dimensions.
- Datasets: MS MARCO passage (8,841,823 docs; 50,000 sampled dev queries; 6,980 test), NQ (21,015,323 docs), TREC DL (43 test queries), TREC-COVID (171,332 docs; 50 queries). MS MARCO-trained models also tested on TREC DL and TREC-COVID for generalization.
- Metrics: MRR@10, NDCG@10, Recall@1000 (MS MARCO); Top-20/Top-100 hit accuracy (NQ).

**Energy measurement**
- None. Efficiency is reported as retrieval latency (ms per query) and index size (GB), not energy.

**Main findings**
- ConAE-128 is comparable with the teacher on MS MARCO (MRR@10 0.3245 vs 0.3302), cutting latency from 17.152 ms to 3.942 ms per query and index size from 26.0 GB to 4.3 GB. Index sizes: 26.0, 8.5, 4.3, 2.2 GB for 768/256/128/64 dimensions.
- PCA performs much worse; ConAE-128 gives over 11% improvement over CE and does much better on TREC-COVID.
- ConAE-64 loses ranking features and drops in effectiveness.
- Ablation: ConAE w/o KL fits in-domain data better (MS MARCO, TREC DL); w/o Decoder generalizes better to TREC-COVID; the full model usually performs best.
- With HNSW, ConAE keeps its effectiveness; latency is under 1 ms at 128-d (0.978 ms) and 64-d (0.983 ms) but 1.478 ms at 256-d.
- Embedding-space analysis suggests teacher embeddings are redundant.

**Limitations and future work**
- Limitation: compresses fixed embeddings with only one linear layer, so effectiveness is limited by learnable parameters.
- Future work (stated as potential): jointly modeling the query/document encoder, dimension-reduction module and index building could give better retrieval performance.

**Relevance to our research**
- Retrieval-side efficiency technique: lower embedding dimension reduces index storage and latency while largely preserving effectiveness.
- Reports no energy measurement, so energy impact is untested here. Paper 6 reduces embedding size (1024 → 768 → 384) in a RAG system and measures 20.0% and 38.1% energy reduction.
- Uses English datasets only (MS MARCO, NQ, TREC DL, TREC-COVID).

**Summary**
The paper shrinks dense-retrieval embeddings with a Conditional Autoencoder (ConAE). Going from 768 to 128 dimensions keeps ranking almost the same on MS MARCO (MRR@10 0.3245 vs 0.3302) while latency falls from 17.152 to 3.942 ms per query and the index from 26.0 GB to 4.3 GB. It clearly beats PCA. It measures no energy, so the energy benefit is untested.

---

## 4. On cross-lingual retrieval with multilingual text encoders

- **Authors and venue:** (R. Litschko, I. Vulić, S. P. Ponzetto, G. Glavaš; Information Retrieval Journal 25:149–183)
- **Year:** 2022 (published online 7 March 2022; extension of an ECIR 2021 paper)
- **Link:** https://dl.acm.org/doi/abs/10.1007/s10791-022-09406-x
- **Cited in the proposal as:** [6]

**Research objective**
- Systematic empirical study of how suitable multilingual encoders (mBERT, XLM, and specialized sentence encoders) are for document- and sentence-level cross-lingual IR (CLIR).
- Part 1: unsupervised CLIR vs static cross-lingual word embeddings (CLWEs). Part 2: supervised re-ranking with zero-shot language and domain transfer, and in-domain contrastive fine-tuning.

**Methodology and experimental setup**
- Unsupervised: encoding variants SEMB, ISO, AOC (τ = 60 contexts) for mBERT/XLM; input lengths 64/128/256; baselines Proc-B (CLWE) and MT-IR (Google Translate + query likelihood with Dirichlet smoothing).
- Localized relevance matching: 128-token segments (stride 42) and sentence-level scoring, averaging the top-k scores (k = 1–4).
- Supervised: two pointwise mBERT re-rankers (MS MARCO; TREC 2004 Robust) re-rank top-100; contrastive fine-tuning (Multiple Negative Ranking Loss) of DISTIL-DmBERT with 10-fold cross-validation (800–900 positives per fold, batch 16).
- Also tests re-rankers on monolingual CLEF portions to examine 'monolingual overfitting'.

**Models and datasets**
- Models: mBERT, XLM; LASER, m-USE, LaBSE, DISTIL (XLM-R, USE, DistilmBERT variants); fastText CLWEs.
- Datasets: CLEF 2003 (EN, DE, IT, FI, RU; 9 language pairs; 60 queries per pair); Europarl for sentence-level retrieval (1K query sentences, 100K target sentences; no Russian); MS MARCO and TREC 2004 Robust for training re-rankers. Metric: MAP.

**Energy measurement**
- None. The paper does not measure energy.
- Computational cost is discussed only through retrieval-time slowdown: localized matching multiplies the items compared by about 4.05–4.76x (segments) and 14.12–23.25x (sentences) per language (Table 6).

**Main findings**
- mBERT/XLM without fine-tuning do not outperform the CLWE baseline (Proc-B avg MAP .216; MT-IR .335) in document-level CLIR.
- Specialized sentence encoders (trained on parallel data/similarity) clearly outperform in sentence-level CLIR and are best for document-level when combined with localized relevance matching.
- Best unsupervised score: DISTIL-DmBERT with sentence-level matching, k = 2 (31.4 MAP; base about 0.28). k = 2 or 3 works best.
- Pointwise re-rankers (MS MARCO, TREC Robust) rarely help; TREC-trained re-ranking lowered the best ranker by 7 MAP points; MS MARCO re-ranker helped only EN-DE and EN-IT.
- In-domain contrastive fine-tuning improves all language pairs (2.5 MAP points on average).
- Re-rankers do improve monolingual retrieval in target languages, indicating 'monolingual overfitting' of models trained on English.

**Limitations and future work**
- No dedicated limitations section. Stated constraints: encoders handle limited input length (128 word pieces), so longer-document encoders would help but exist only for English and a multilingual version would need massive corpora and compute; some encoders did not see Finnish in pretraining (results also given without FI); localized matching increases index size and retrieval latency.
- Paper's own inconsistencies: Table 8's Proc-B reference row differs from Table 2 (.223 vs .216, columns shifted); text claims DISTIL beats MT-IR by 9 MAP points on FI-RU/DE-RU but tables show about 4. Code and resources released at github.com/rlitschk/EncoderCLIR.

**Relevance to our research**
- Benchmark of multilingual/cross-lingual retrieval models and the effectiveness–cost trade-offs of localized matching (more embeddings to store and compare).
- Shows small in-domain fine-tuning beats large out-of-domain rankers for CLIR.
- Includes no energy measurement; Paper 1 flags cross-lingual IR as relevant to language-dependent training emissions (Yusuf et al.).

**Summary**
This study tests how well multilingual text encoders work for cross-lingual retrieval. At document level, plain mBERT and XLM do not beat the older word-embedding baseline (at sentence level they do), but specialised sentence encoders do, especially with sentence-level matching. A small amount of in-domain fine-tuning helps every language pair (about +2.5 MAP). Sentence-level matching costs more (about 4 to 23 times more items to compare). No energy is measured.

---

## 5. MIRACL: A Multilingual Retrieval Dataset Covering 18 Diverse Languages

- **Authors and venue:** (X. Zhang, N. Thakur, et al.; Univ. of Waterloo, Huawei Noah's Ark Lab; TACL vol. 11, pp. 1114–1131)
- **Year:** 2023 (TACL vol. 11; annotation April–September 2022; WSDM Cup 2023 referenced)
- **Link:** https://aclanthology.org/2023.tacl-1.63/
- **Cited in the proposal as:** [12]

**Research objective**
- Build a high-quality multilingual dataset for monolingual ad hoc retrieval (queries and corpus in the same language) across 18 languages, including low-resource ones, to spur research on information access for underserved populations.
- Provide baselines and initial explorations of cross-lingual transfer.

**Methodology and experimental setup**
- Built on Mr. TYDI. 31 native-speaker annotators (not crowd-sourced), about 10k hours (roughly five person-years), paid $18.50/hour.
- Phase I: annotators write queries from prompts (first 100 words of random Wikipedia articles). Phase II: binary relevance judgments of top-10 passages from an ensemble of BM25, mDPR and mColBERT (scores normalized to [0,1] and averaged), plus 'projected' passages from Mr. TYDI. Each pair labelled by one annotator.
- Quality control: daily automatic heuristic checks and manual review by separate native-speaker reviewers (over 80% agreement on relevance).
- Splits: train, dev, test-A (aligned with Mr. TYDI), test-B (new queries). WSDM Cup 2023 challenge used test-B.

**Models and datasets**
- Languages (18): ar, bn, en, fi, id, ja, ko, ru, sw, te, th, es, fa, fr, hi, zh, de, yo. Over 726k judgments for 78k queries over Wikipedia; 106,332,152 passages in total.
- Baselines (Pyserini): BM25, mDPR, mColBERT, Hybrid (BM25 + mDPR, α = 0.5), mContriever, in-language fine-tuned mDPR.
- Metrics: nDCG@10 and Recall@100.

**Energy measurement**
- None. The paper does not measure energy or compute cost.

**Main findings**
- mDPR does not substantially outperform BM25 on average (BM25 is much weaker in French and Chinese); the BM25–mDPR hybrid is the strongest zero-shot baseline and beats in-language fine-tuned mDPR on most languages, except those under-represented in mBERT pretraining (sw, te, th per the paper's table; note the paper's text and table differ on this list).
- Preliminary transfer study: languages in the same sub-family transfer best; same family but different sub-family shows no advantage over different families; transfer is asymmetric (bn-trained model reaches over 90% of 'self' score on hi and fa, but hi/fa-trained models reach under 80% on bn).
- Annotation quality: about 12% of queries had spelling/syntax or artificial wording but over 99% of those did not affect understanding.

**Limitations and future work**
- Future work: extend to more (especially low-resource) languages; add cross-lingual retrieval support, which requires additional cost and manual effort.
- Stated constraints: single annotator per query–passage pair; some queries may not be answerable from the corpus; cross-lingual transfer study is only preliminary; re-segmentation means some Mr. TYDI annotated passages no longer exist in MIRACL corpora.

**Relevance to our research**
- Evaluation and training resource for multilingual retrieval; includes Bengali (bn; 297,265 passages, 63,762 articles) and other low-resource languages (e.g., Telugu, Swahili, Thai, Yoruba).
- Provides reproducible baselines for dense, hybrid and late-interaction models.
- No energy or efficiency measurements, so energy cost on this dataset would be new to measure.

**Summary**
MIRACL is a retrieval dataset covering 18 languages, including Bengali and other low-resource languages. The baselines show mDPR is not much better than BM25 on average, and the BM25 + mDPR hybrid is the strongest zero-shot baseline. A first transfer study finds that languages from the same sub-family transfer best. The paper reports no energy or compute cost, so that is open to measure.

---

## 6. On the Effectiveness of Proposed Techniques to Reduce Energy Consumption in RAG Systems: A Controlled Experiment

- **Authors and venue:** (Z. Guo, C. Gao, J. Bogner; VU Amsterdam & Software Improvement Group; ICSE-SEIS '26)
- **Year:** 2026
- **Link:** https://dl.acm.org/doi/10.1145/3786581.3786932
- **Cited in the proposal as:** [4]

**Research objective**
- Evaluate how effective proposed techniques are at reducing energy consumption of RAG systems (RQ1) and how they affect accuracy and latency (RQ2).
- Fills a gap: little empirical evidence on energy-saving techniques for RAG; claims to be the first comprehensive empirical study of this kind.

**Methodology and experimental setup**
- Industry-informed controlled experiment with SIG's production-like ChatRAG system: 5 techniques, 9 configurations plus baseline (10 treatments), 10 trials each (100 trials, about 240 hours).
- Techniques: T1 higher pgvector similarity threshold (0.58 baseline; 0.68, 0.78, 0.88); T2 BM25S lightweight reranker; T3 smaller embeddings (1024 baseline; 768, 384); T4 vector indexing (HNSW, IVFFlat); T5 prefix caching via vLLM. Extra run combining T1-0.78 and T3-384.
- 100-query warm-up before each trial and 5-minute cool-down. Analysis: Shapiro-Wilk, t-tests (one-tailed for energy, two-tailed for performance), Holm-Bonferroni correction, Cohen's d.
- Hardware: university Experiment Lab machine with RTX 4090 (24 GB), Core i9-14900KF, 128 GB RAM.

**Models and datasets**
- Baseline: Spring backend, E5-large-v2 embeddings (1024-d), Llama 3.1 8B Instruct (frozen LLM), PostgreSQL 17 + pgvector. T3 uses e5-base-v2 and e5-small-v2.
- Dataset: CRAG (Section 3.4 states 2,706 questions; Section 4.3 refers to 2,606); chunks of 320 tokens giving 501,916 chunks.
- Accuracy judged by an LLM-as-Judge (DeepSeek-V2); baseline accuracy 23.75%, matching the published CRAG figure of 23.7% for Llama 3.1 8B.

**Energy measurement**
- Kepler (container/Pod-level power attribution on Kubernetes): Intel RAPL for CPU and DRAM, NVIDIA NVML for GPU; data stored in Prometheus. Energy reported in joules.
- vLLM serves the model on Kubernetes (Helm); LLMPerf (extended) sends requests and collects latency, accuracy and energy data.
- Authors note direct energy measurement is often infeasible on public clouds or via enterprise APIs, hence the on-premise lab.

**Main findings**
- 7 of 9 configurations significantly reduced energy; T1-0.68 and T5 (prefix caching) did not.
- Energy change: T1-0.78 −20.7%; T1-0.88 −51.0%; T2 −32.6%; T3-768 −20.0%; T3-384 −38.1%; T4 IVFFlat −59.8%; T4 HNSW −58.6%. Latency fell by 20.3% to 77%.
- Accuracy: T1-0.78 +1.7%; T3-384 +1.7%; T3-768 no significant change; T1-0.88 −71.3%; T2 −11.0%; IVFFlat −32.0%; HNSW −22.0%.
- Only T1-0.78 and T3-384 cut energy without hurting latency or accuracy; combined they cut energy by 46.7% with no significant accuracy change.
- Latency is not a reliable proxy for energy. Prefix cache hit rate was only about 1.1% (query TF-IDF similarity 0.0294).
- Controlling the amount of content passed to the LLM drives GPU energy savings.

**Limitations and future work**
- Note: abstract says 'over 200 hours' and 'up to 30%' while the body gives 240 hours and 32%. Threats: one dataset (long run time) and one system/on-premise hardware (24 GB VRAM), limiting generalization to cloud/distributed setups; 10 of 501,916 chunks failed embedding; residual background processes and thermal effects; LLM-judge errors possible; frozen LLM only.
- Future work: combinations of techniques; finding the 'golden threshold'; IVFFlat parameters such as probes; techniques that save energy without hurting accuracy. Artifacts publicly released.

**Relevance to our research**
- Most direct energy evidence for retrieval-side choices: similarity threshold, embedding size and indexing affect energy, latency and accuracy together.
- Its T3 (smaller embeddings) relates to Paper 3's dimension reduction; Paper 3 measured latency and index size but not energy.
- Uses hardware-counter measurement (Kepler: RAPL/NVML) rather than a physical meter or CodeCarbon (Papers 1 and 2).
- Uses a frozen LLM and English CRAG data; no multilingual evaluation.

**Summary**
A controlled experiment on a production-like RAG system (RTX 4090, 100 trials) that tests five energy-saving techniques in nine configurations. Seven of nine configurations cut energy significantly, by up to about 60% (IVFFlat indexing), but some hurt accuracy. Only two changes (similarity threshold 0.78 and 384-dimension embeddings) saved energy without losing accuracy or latency, and together they cut energy by 46.7%. Latency turned out to be a poor stand-in for energy.

---

## 7. QuDAR: Query-Wise Dual-Perspective Adaptive Retrieval

- **Authors and venue:** (J. Kim, S. Yoon, X.-B. Le, Y. Nam, D. Kim, H. Song, J.-G. Lee; KAIST, Seoul National Univ., Vietnam National Univ. Hanoi; ACL 2026)
- **Year:** 2026 (ACL 2026, 64th Annual Meeting, July 2–7, 2026, pp. 38662–38679)
- **Link:** https://aclanthology.org/2026.acl-long.1791/
- **Cited in the proposal as:** [5]

**Research objective**
- Show that hybrid retrieval in RAG should consider two perspectives together: retriever type (sparse vs. dense) and query format (original vs. LLM-expanded), because fixed weights ignore query- and corpus-specific variation.
- Propose QuDAR, a lightweight, training-free, retriever-agnostic framework that assigns query-specific weights across the four retrieval signals.
- Claims to be the first work to jointly consider both perspectives while adapting their contributions per query.

**Methodology and experimental setup**
- Analysis (Sec. 3): vary sparse-dense weight and original-expanded weight from 0 to 1 in steps of 0.1 (Recall@10); per-query oracle upper bounds (best ratio per query by nDCG@10); exhaustive search over α (sparse-dense), β1 and β2 (original-expanded for sparse and dense) to test interaction.
- Four ranked lists per query (OS, OD, ES, ED); final ranking = weighted sum of the lists, weights sum to 1.
- QuDAR-simple: Reciprocal Rank Fusion, or equal-weight score fusion. QuDAR-confidence: weight from top-1 minus top-2 score margin via temperature softmax. QuDAR-llm: gpt-4o-mini scores the top-1 passage of each list from 0 to 5 (order shuffled), then softmax.
- Baselines: four individual retrievers; retriever-type hybrids (static average, grid-searched upper bound, DAT); query-format hybrids (static average, upper bound); dual-perspective static average and upper bound.
- Metrics: Recall@10, nDCG@10, Precision@1. End-to-end QA on 500 sampled queries each from FiQA and HotpotQA, with Qwen2.5-7B for generation and an LLM-based metric.

**Models and datasets**
- Sparse: BM25 (main); SPLADE++ (appendix). Dense: Contriever (main); BGE-m3 (analysis and appendix); E5-base (appendix).
- Query expansion: LLaMA 3.1-8B generating self-contained passages (HyDE-style); PRF (Rocchio) in the appendix. Weighting LLM: gpt-4o-mini. Generation: Qwen2.5-7B.
- Datasets (BEIR): SciDocs (1,000 queries, 25K docs), FiQA (648 queries, 57K docs), Climate-FEVER (1,535 queries, 5.42M docs), HotpotQA (7,405 queries, 5.23M docs). The text says five datasets but names and tabulates four.
- Code: github.com/kaist-dmlab/QuDAR.

**Energy measurement**
- None. The paper does not measure energy.
- Cost reported only for the LLM-based weighting step (gpt-4o-mini, Table 4): 0.69–0.79 s/query, 636–1,271 tokens/query, about $9.5e-5 to $1.9e-4 per query.

**Main findings**
- Optimal sparse-dense ratio differs by dataset and shifts toward dense when Contriever is replaced by BGE-m3; expansion helps Climate-FEVER but hurts FiQA and HotpotQA alone, yet mixing original and expanded queries beats either alone on all four datasets.
- Per-query oracle (FiQA): dynamic weighting on one axis gives about 16–18% relative gain over the static upper bound; on both axes about 35%. The two axes interact (not additive).
- QuDAR-llm Recall@10 vs best individual retriever: FiQA 0.3639 vs 0.3135; SciDocs 0.1920 vs 0.1655; HotpotQA 0.6883 vs 0.6039. On Climate-FEVER it is 0.2583 vs 0.2598 (Expanded-Sparse), slightly lower, though nDCG@10 (0.2138 vs 0.2053) and Precision@1 (0.2085 vs 0.1720) are higher.
- Paper summary: 12–16% higher recall than the best individual retriever; up to 30% recall and 35% precision over the static dual-perspective average; about 28% over static retriever-type averaging and over 25% above DAT; mostly keeps over 90% of the grid-searched upper bound, and exceeds it on SciDocs.
- Generation (Table 3): QuDAR-llm 0.18 vs 0.14 (FiQA) and 0.44 vs 0.36 (HotpotQA) for the best individual retriever; the LLM-free variants also beat single-perspective baselines.

**Limitations and future work**
- Limitations: methods do not reach the per-query upper bound; tested retriever and expansion combinations do not exhaust the space; main results use BM25 + Contriever with one expansion LLM on four English BEIR datasets; QuDAR-llm needs an extra LLM call per query (authors note this may matter in real-time or large-scale settings).
- Appendix F: gains are not uniform. With SPLADE++ + Contriever, QuDAR falls below the best single-perspective method on FiQA, Climate-FEVER and HotpotQA (Recall@10); it also loses on FiQA with E5-base and on HotpotQA with PRF. Best when neither signal dominates.
- Future work: learned predictors or training-based adaptive weighting to close the gap to the upper bound; more retrieval architectures and expansion strategies.

**Relevance to our research**
- Retrieval-side technique for RAG: adaptive hybrid weighting trades extra computation (four retrievals, LLM expansion, optional LLM scoring) for 12–16% higher recall, but reports no energy, so its energy cost is untested.
- Related to Paper 6 (energy of RAG retrieval choices) and Paper 3 (efficiency of dense retrieval): a candidate technique whose effectiveness-per-joule could be measured with the tools in Papers 1, 2 and 6.
- Hybrid sparse-dense results echo Paper 5 (BM25-mDPR hybrid is the strongest zero-shot baseline in MIRACL), but QuDAR uses English data only.
- Reports latency and dollar cost, not energy; consistent with Paper 2 and Paper 6 showing latency is a poor proxy for energy.

**Summary**
QuDAR is a training-free method that mixes sparse (BM25) and dense (Contriever) retrieval, using both the original and the LLM-expanded query, with weights chosen separately for each query. On BEIR datasets it gets about 12 to 16% higher recall than the best single retriever, although not in every setting (for example Climate-FEVER recall is slightly lower). It adds extra work (four retrievals plus an optional LLM call) and reports no energy.

---

## 8. Revisiting Anwesha: Enhancing Personalised and Natural Search in Bangla

- **Authors and venue:** (A. Das, J. Acharya, B. Kundu, S. Chakraborti; IIT Madras & CDAC Kolkata; ICON 2022, pp. 183–193)
- **Year:** 2022
- **Link:** https://aclanthology.org/2022.icon-main.24/
- **Cited in the proposal as:** [2]

**Research objective**
- Improve Anwesha, a prototype semantic search engine for Bangla (a low-resource, highly agglutinative language), through four directions: (1) a larger gold-standard evaluation dataset; (2) named-entity (NE) and multiword-expression handling beyond uni-gram tokens; (3) implicit preference feedback from clickthrough inside an Explicit Semantic Analysis (ESA) setting; (4) re-ranking with contextual sentence embeddings (LaBSE).
- Claims to be the first effort delivering personalised Bangla results from diverse background-knowledge sources using user clickthrough.

**Methodology and experimental setup**
- Gold standard extension: 100 new queries over a new 1,000-document collection (642 West Bengal news articles from Ebela, Zee News and Anandabazar Patrika; 145 health articles from Vikaspedia; 213 travel-blog articles). Queries span four complexity levels (1 = exact match to 4 = general theme); at least five Bangla annotators gave graded relevance (1–3) to each query's top 10 documents; the mean is the final score.
- NE search: multiword NEs detected with IndicNER and indexed alongside uni-gram tokens; evaluated on 20 queries per complexity level from the earlier dataset and from the new one.
- Implicit feedback (6-step loop): user clicks promote or demote the query's top ESA concepts, results are re-displayed, repeated until no new interesting documents; documents at ranks 1–2 are assumed viewed. Tested on 40 queries; ESA built from 9,349 articles.
- BIRCH-style LaBSE re-ranking: top 150 tf-idf candidates; best 3 sentences per document by LaBSE; final score S_f = a·S_doc + (1−a)·Σ w_i·S_i. Weights not tuned (no training data): equal weight on tf-idf and sentence evidence; w_i = ESA cosine similarity of the sentence (compared with equal weights). Sentence embeddings are precomputed; only the query is embedded at runtime.
- Metrics: mean nDCG@10, MAP@10, mean Precision@10.

**Models and datasets**
- Retrieval methods: tf-idf, IndoWordNet query expansion, LSA, ESA (Wikipedia concepts), LaBSE re-ranker on tf-idf (uniform weights, or weighted by ESA scores).
- Models: IndicNER (AI4Bharat; 961,679 Bangla training instances) vs Sarker's BNLP NER (64,155 sentences), compared on Karim et al. 2019 and WikiANN (Pan et al. 2017); LaBSE (109 languages, 17B monolingual sentences + 6B translation pairs); IndicBERT discussed as an alternative.
- Data: Das et al. 2022 gold standard (94 queries, 1,182 documents: 182 Tagore works + 1,000 Prothom Alo articles from 2013); new gold standard (100 queries, 1,000 documents; about 433.5K tokens). ESA not applied to the 182 Tagore documents.
- Code and data: github.com/ArupDas15/Revisiting_Anwesha; Zenodo.

**Energy measurement**
- None. The paper does not measure energy, power or carbon.
- Efficiency appears only as a design argument: tf-idf/BM25 are preferred for low-resource languages because they are computationally less intensive and need no training; sentence embeddings are precomputed so only the query is embedded at runtime.
- No runtime, latency or hardware figures are reported (the UI screenshot shows per-query search times, but they are not analysed).

**Main findings**
- NE-based search (Table 3), tf-idf vs tf-idf + NE tokens: earlier dataset nDCG@10 0.741 → 0.842, MAP@10 0.453 → 0.519, P@10 0.62 → 0.66; new dataset nDCG@10 0.76 → 0.92, MAP@10 0.57 → 0.80, P@10 0.37 → 0.49.
- Implicit feedback: no useful change for complexity levels 1–2 (precise queries); level 3 needed about 1 iteration and level 4 at most 3; levels 3–4 improved on average (Figure 2).
- LaBSE re-ranking (Table 4), tf-idf → LaBSE on tf-idf → LaBSE weighted by ESA scores: Travel nDCG@10 0.811 → 0.908 → 0.952, MAP@10 0.69 → 0.82 → 0.889; Health nDCG@10 0.772 → 0.878 → 0.912, MAP@10 0.621 → 0.777 → 0.825. ESA-weighted sentence scores beat equal weights; ESA alone is only slightly above tf-idf.
- Qualitative: for the query 'seventh wonder south of the Yamuna', the re-ranker found Taj Mahal documents, while the bag-of-words engine Sandhan did not.

**Limitations and future work**
- Limitations: a and w_i not fine-tuned (no data), so equal weights and ESA scores are used as surrogates; ESA needs enough Wikipedia-style concepts (health and travel articles had to be added); implicit feedback rests on assumed click behaviour (top-2 results treated as viewed); sentence-level LaBSE loses document context; re-ranking cannot recover relevant documents missing from the tf-idf candidate pool for imprecise queries; only single-unit NEs handled; re-ranking tested on travel and health only; no significance tests reported; the older engines (Anwesan, Pipilika) were not accessible for comparison.
- Future work: other multiword types (conjunct verbs, noun-verb collocations, reduplication, idioms); more feedback signals (bookmarking, saving, viewing time); a recall-oriented first stage; a long-document language model; wider query range.

**Relevance to our research**
- Low direct relevance: a retrieval-quality paper with no energy measurement. Useful as background on low-resource and multilingual retrieval.
- Shows the two-stage pattern (cheap lexical tf-idf first stage, neural sentence re-ranker on 150 candidates with precomputed embeddings). The extra re-ranking cost is unmeasured, so its energy-per-quality trade-off is open, which could be tested with the tools in Papers 1, 2 and 6.
- Complements Paper 5 (multilingual retrieval benchmark) and Paper 7 (hybrid and adaptive retrieval, English only): this work covers Bangla with a small custom evaluation set.
- Its gains (re-ranker +0.1 nDCG@10) come from a small evaluation set; treat as indicative rather than strong evidence.

**Summary**
The paper improves Anwesha, a Bangla search engine, in four ways: a bigger test set (100 queries, 1,000 documents), named-entity search, implicit feedback from user clicks, and re-ranking with LaBSE sentence embeddings. Named-entity search raised nDCG@10 from 0.76 to 0.92 on the new dataset. LaBSE re-ranking weighted by ESA scores gave the best results (for example Travel nDCG@10 0.952 vs 0.811 for tf-idf). No energy is measured; it is useful only as background on Bangla retrieval.

---

## S1. XRAG: Cross-lingual Retrieval-Augmented Generation

- **Authors and venue:** (W. Liu, S. Trenous, L. F. R. Ribeiro, B. Byrne, F. Hieber; HITS / Amazon AGI)
- **Year:** 2025* (*not printed; inferred from 2025 citations, Claude 3.7 use and news dated Jun–Nov 2024; venue not stated)
- **Link:** https://aclanthology.org/2025.findings-emnlp.849/
- **Cited in the proposal as:** [7]

**Research objective**
- Build XRAG, a benchmark for how well LLMs generate answers in cross-lingual RAG, where the user's language differs from the language of the retrieved documents.
- Cover two cases: monolingual retrieval (English-only knowledge base) and multilingual retrieval (English + user language).
- Write questions that need external knowledge and cross-document reasoning, so LLMs cannot answer from memory.
- Find which cross-lingual RAG challenges matter most.

**Methodology and experimental setup**
- Source: News Crawl articles (1 Jun–30 Nov 2024, after LLM knowledge cutoffs) in English, German, Spanish, Chinese, Arabic; only articles over 1,200 tokens.
- Pipeline: (1) find related article pairs (entity graph; BGE-M3 + Milvus retriever; GPT-4o check), (2) GPT-4o writes summaries and Q&A of 4 types (aggregation, comparison, multi-hop, set), (3) professional human verification and translation, (4) add 6 hard distractors per question.
- Each instance: question, gold answer, 2 supporting articles, 6 distractors (monolingual = 8 English docs; multilingual = half English, half question language).
- Evaluation: 3 LLM judges (GPT-4o, Claude 3.5 Sonnet, Mistral-large) by majority vote; language detector marks answers in the wrong language as wrong; Cohen's kappa 0.71 vs 3 human raters on 1,500 answers.
- Experiments: no retrieval, oracle retrieval, monolingual vs English baseline, multilingual vs Google-Translate baseline, controlled swap of English question/support/distractors, small CoT test, human upper bound on 200 questions.

**Models and datasets**
- LLMs: GPT-4o, Claude 3.5 Sonnet, Mistral-Large-Instruct-2407, Command-R+, Nova Pro (Claude 3.7 only in the CoT test).
- Dataset: new XRAG benchmark. Monolingual: 1,000 examples per language (de, es, zh, ar) with English parallel versions. Multilingual: 300 per language.
- Corpus: about 1.7M English, 250k German, 600k Spanish, 180k Chinese, 460k Arabic articles.
- Retriever (for construction only): BGE-M3 + Milvus.

**Energy measurement**
- None. The paper does not measure energy, power, carbon or compute cost.
- Only costs mentioned are annotation money (about $8,000 for quality assurance and $12,000 for translation per language).
- Hardware and sampling details: Not stated.

**Main findings**
- Retrieval is needed: without it accuracy is at most 15.3% (GPT-4o 6.3%); with oracle supporting articles GPT-4o reaches 75.4%. Humans score 85%.
- Monolingual retrieval average accuracy: GPT-4o 55.50, Nova Pro 41.43, Claude 38.40, Command-R+ 37.30, Mistral 31.40; all below English baselines (GPT-4o 62.4).
- New issue found: models sometimes answer in English instead of the question language (response-language errors).
- Multilingual retrieval: GPT-4o 57.58, Nova Pro 48.08, Claude 44.00; all below English baselines. Translating supporting articles to English helps more (61.16) than translating the question (58.25), so the main problem is reasoning across languages, not generating non-English text.
- Chain-of-thought helps (Claude 3.7 47.7 to 63.8). Mixing English and native-language search results beats either alone (Appendix A).

**Limitations and future work**
- Only 4 non-English languages (budget).
- Multilingual retrieval limited to English + the question language.
- Only 5 LLMs tested (legal concerns).
- Questions written by GPT-4o, so evaluation may favour it.
- Future work: more languages, retrieval across more than 2 languages, more controlled analyses (e.g. number of distractors).

**Relevance to our research**
- Direction A: limited help. Focus is generation, not retrieval: no BM25, dense vs hybrid comparison, no Bengali, no MIRACL, no energy.
- Useful as motivation: mixed-language context is harder, and English + native-language retrieval beats either alone (a cross-lingual/hybrid angle).
- Direction B: no direct help.
- Cite as an example of effectiveness-only evaluation in multilingual RAG; energy is never reported, which is the gap your work fills.

**Summary**
XRAG is a new benchmark for cross-lingual RAG, built from recent news in five languages and tested on five LLMs. Without retrieval, accuracy is at most 15.3%; with the correct articles GPT-4o reaches 75.4%. All models score below their English results, and the main problem is reasoning across languages, not writing them. Models also sometimes answer in English instead of the question language. It looks only at generation quality, not energy.

---

## S2. Investigating Language Preference of Multilingual RAG Systems

- **Authors and venue:** (J. Park, H. Lee; Chung-Ang University)
- **Year:** 2025* (*not printed; inferred from a 2025 ICLR reference and 2025 scholarship acknowledgement; venue not stated)
- **Link:** https://aclanthology.org/2025.findings-acl.295/
- **Cited in the proposal as:** [9]

**Research objective**
- Study how language preference affects the whole multilingual RAG pipeline: RQ1 which languages the retriever prefers, RQ2 which languages the generator prefers and how this relates to performance, RQ3 how to reduce the preference.
- Introduce MLRS (MultiLingualRankShift), a metric of retriever language preference: how much document ranks improve after non-query-language passages are translated into the query language.
- Propose DKM-RAG, which combines translated passages with passages rewritten using the LLM's own knowledge.

**Methodology and experimental setup**
- MLRS: retrieve from multilingual datastores, translate non-query-language documents into the query language, re-rank and compute normalised rank gains.
- Retriever tests: 8 languages (en, ko, zh, fr, ja, it, pt, es) in monolingual and cross-lingual pairs, grouped as high/mid/low resource; extra languages in Appendix E.
- Generator preference: same top-5 documents, answers in 8 languages, compared pairwise with LaBSE embeddings.
- Performance: character 3-gram recall with all-language passages, single-language passages and DKM-RAG (query languages en, ko, zh).
- DKM-RAG: bge-m3 retrieves top-50 and keeps top-5; translate them (P_translated); rewrite with an LLM (P_refined); give both to the generator. Ablation removes either part.

**Models and datasets**
- Retriever / re-rankers: BGE-m3, paraphrase-multilingual-MiniLM-L12-v2, paraphrase-multilingual-mpnet-base-v2.
- Generators: aya-expanse-8b, Qwen2.5-7B-Instruct, Phi-4 14B, Llama-3.1-8B-Instruct; GPT-4o-mini for the preference analysis and a translation check.
- Translation: NLLB-200-distilled-600M. Similarity: LaBSE.
- Dataset: MKQA (Natural Questions translated to 25 languages), subset of 2,827 examples. Datastore: Wikipedia in English (KILT) and native-language editions (13 languages). Baseline: Bergen.

**Energy measurement**
- None. No energy, power or carbon measurement.
- Limitations section only says MLRS 'adds latency and computational cost' (translation + re-ranking), with no numbers.
- Hardware reported: AMD EPYC 7313 CPU with 4× NVIDIA RTX 4090 GPUs.

**Main findings**
- Retrievers prefer queries and documents in the same language, and English is the most preferred target language (e.g. bge-m3, English query, monolingual MLRS about 56 vs 33–37 cross-lingual).
- The document language's resource level matters much more than the query language's (High > Mid > Low).
- Generators prefer Latin-script languages and only modestly prefer the query language.
- Strong preference does not always mean better output: for non-English queries, passages in the query language work best (Korean with aya: 49.66 vs 40.60 with all-language passages).
- DKM-RAG gives the best scores (e.g. aya-expanse-8b: 82.60 en, 44.57 zh, 55.01 ko); removing either component lowers scores.

**Limitations and future work**
- Results depend on translation quality; errors add noise.
- MLRS needs translation and re-ranking, adding latency and compute for large corpora.
- DKM-RAG is simple; future work: trainable fusion or dynamic weighting. It fails when the retriever returns an irrelevant document and the LLM lacks the knowledge.
- Only Wikipedia-based data and selected languages; future work on low-resource and domain-specific retrieval.

**Relevance to our research**
- Direction A: weak to moderate. Shows dense-retriever behaviour depends on language and resource level (a reference point for Bengali, a low-resource language).
- No Bengali, MIRACL, BM25 or hybrid; no energy; GPU setup, not CPU.
- Notes extra translation/re-ranking cost but gives no figures: supports the case for measuring energy.
- Direction B: not relevant (no compression, no FiQA).

**Summary**
This paper studies which languages retrievers and generators prefer in multilingual RAG. Retrievers prefer documents in the same language as the query, and English is the most preferred; the document's resource level matters more than the query's. The authors introduce the MLRS metric and DKM-RAG, which combines translated passages with passages rewritten by the LLM, and DKM-RAG scores best. The extra translation and re-ranking cost is mentioned but never measured.

---

## S3. Multilingual Retrieval-Augmented Generation for Knowledge-Intensive Question Answering Task

- **Authors and venue:** (L. Ranaldi, B. Haddow, A. Birch; University of Edinburgh)
- **Year:** 2025* (*not printed; inferred from 2025 citations and 'access verified 10.09.2025'; venue not stated)
- **Link:** https://aclanthology.org/2026.findings-eacl.35/
- **Cited in the proposal as:** [10]

**Research objective**
- Study how RAG works beyond English, when the query is non-English and retrieved documents may be in many languages.
- Three questions: effect of multilingual retrieval on accuracy and consistency (RQ1), its benefits and limits (RQ2), and which methods improve it (RQ3).
- Propose CrossRAG: retrieve in many languages, translate retrieved documents into English, answer in the query language.

**Methodology and experimental setup**
- Pipelines compared with a no-RAG baseline: monoRAG (query language only), tRAG (translate query to English, retrieve English), MultiRAG (all languages), CrossRAG (MultiRAG + translate documents to English).
- Retrieve 50 candidates, re-rank to top-5; greedy decoding, fixed prompt template.
- Translation: Google Translate by default; GPT-4o and 'Translation-following' (Llama-3-8b fine-tuned on 18k translation examples, about 14 GPU hours) tested as alternatives.
- Metrics: flexible exact-match accuracy, SQuAD-style and character 3-gram recall, answer-language correctness (OpenLID).
- Ablations: English + query language only vs all languages, Cohere vs BGE-m3 retriever, document order, translating to a close language instead of English.

**Models and datasets**
- LLMs: GPT-4o, Llama-3-8B-Instruct, Command-R 35B.
- Datasets: MKQA (12 languages), MLQA (7–8 languages), XOR-TyDi QA (7–8 languages, including Bengali and Telugu).
- Corpus: Cohere Wikipedia 2023-11 dump in 15 languages, embedded with Cohere Embed V3 (e.g. English 41,488k docs, Bengali 767k, Telugu 124k).

**Energy measurement**
- None. No energy, power or carbon measurement.
- Only compute detail: 4× RTX A6000 48GB, about 14 GPU hours for the fine-tuning variant. Inference hardware: Not stated.
- Claims of 'improved efficiency' and 'no substantial additional computational effort' are not backed by measurements.

**Main findings**
- monoRAG beats no-RAG by +8.9 (GPT-4o), +7.9 (Llama-3-8b), +8.2 (Command-R).
- MultiRAG beats monoRAG by +5.4, +7.1, +5.7; gain is larger for low-resource languages (+6.6 to +8.4) than high-resource (+3.6 to +4.4).
- CrossRAG beats MultiRAG on average by +3.5 (GPT-4o), +2.2 (Command-R), +2.9 (Llama-3-8b).
- tRAG is weakest because query translation errors cause bad retrieval.
- CrossRAG gives higher answer-language correctness (98.3 vs 92.1 average on MKQA) and is robust to document order; Cohere and BGE-m3 retrieval differ little.

**Limitations and future work**
- Only three QA tasks and limited languages (benchmark limits, closed-model cost).
- Future work: other closed-source LLMs, other knowledge bases (e.g. DBpedia), cross-language fact alignment.
- Models are very sensitive to prompt changes.
- Translation-following needs extra tuning cost.

**Relevance to our research**
- Direction A: weak to moderate. Useful evaluation design with high/low-resource splits and Bengali data (XOR-TyDi, 767k Bengali Wikipedia docs).
- Dense retrieval only (Cohere): no BM25, hybrid, MIRACL or energy. Cites MIRACL only as related work.
- Its extra steps (translating documents, fine-tuning) are never costed: motivates an energy-vs-effectiveness study.
- Direction B: no help (no PCA, compression, FiQA).

**Summary**
CrossRAG retrieves documents in many languages, translates them into English, and answers in the query language. Multilingual retrieval beats single-language retrieval by about +5.4 to +7.1 points, with larger gains for low-resource languages, and CrossRAG adds another +2.2 to +3.5. It uses Bengali data (XOR-TyDi). The extra steps (translation, fine-tuning) are not costed.

---

## S5. The Language–Energy Divide: Measuring Energy Costs of Multilingual LLM Inference

- **Authors and venue:** (N. Deng, A. Shen, Y. Feng, J. Nwatu, J.-W. Chung, M. Chowdhury, Y. Chen, R. Mihalcea; Univ. of Michigan, Aberdeen, Cambridge)
- **Year:** 2026* (*not printed; inferred from 2026 citations; venue not stated)
- **Link:** https://aclanthology.org/2026.emnlp-main.2113/
- **Cited in the proposal as:** [3]

**Research objective**
- Ask whether the language of a query systematically changes the energy cost of LLM inference, and by how much.
- Use hardware-level energy numbers instead of token-count proxies.
- Argue that energy should be a first-class evaluation axis, and suggest ways to reduce the multilingual energy gap.

**Methodology and experimental setup**
- ML.Energy benchmark framework; models served with vLLM in a Singularity container on an HPC cluster under identical conditions for every language.
- Per-token energy is taken over a 'steady-state' window with a saturated batch, so English is not penalised for start-up overhead.
- Main run: Qwen3-8B, 1 L40S GPU, batch 256, zero-shot chain-of-thought, 900 Belebele questions in each of 122 languages.
- Robustness: 5 models, 2 GPUs, batch sizes 16–512, and extra tasks (GSM8K, LM-Arena) on an 8-language subset.
- Prompts translated with NLLB-200 and quality-checked by back-translation (BERTScore ≥ 0.85, COMET ≥ 0.75). Resource level from the NLLB taxonomy (56 high, 66 low).

**Models and datasets**
- Models: Qwen3-8B, 14B, 32B, gemma-3-27B, Llama-3.1-8B-Instruct.
- Datasets: Belebele (122 languages, 900 questions each), GSM8K (816 requests), LM-Arena (798 requests); the last two machine-translated.
- 8-language subset: English, Chinese, Russian, French (high); Southern Pashto, Tigrinya, Shan, Tibetan (low).
- No closed-source models.

**Energy measurement**
- Zeus library (ML.ENERGY) reading NVIDIA GPU hardware counters (NVML), reported accurate within 5%.
- Hardware: NVIDIA L40S (48 GB) and RTX 6000 Pro Blackwell (96 GB). GPU energy only; CPU/DRAM not measured. Sampling rate: Not stated.
- CodeCarbon is cited in related work but not used.
- Metrics: J per output token (steady state), J per response, total J.

**Main findings**
- Per-token energy varies up to 8.3× across languages (Qwen3-8B); total energy for the same requests varies up to 179× (English 17.6 kJ vs Pashto 3,147 kJ).
- Two effects compound: low-resource languages produce 20–25× more output tokens (English 186 vs Shan 4,667), and cost about 7× more per token (0.10 vs 0.70–0.85 J/token).
- 'Double penalty': English accuracy 94.6% while the highest-energy languages are at or below 43% (Shan 10.6%) (co-occurrence, not proven cause).
- The gap persists across models (7.1×–12.2×), batch sizes, GPUs and tasks (8.3×, 11.6×, 10.6×).
- Bengali: 0.22 J/token (2.2× English) with 78.3% accuracy (Table 5).
- Recommends reporting energy per language in model cards, plus language-aware serving, output caps and routing.

**Limitations and future work**
- Only two GPU types; absolute values are hardware-specific.
- No closed-source models.
- Datasets are translations, so the gap is probably a lower bound for real users.
- Ethical notes: could be misused to deprioritise low-resource languages; the study itself used energy.
- Future work: ablations to explain why some languages cost more; per-language reading-speed study.

**Relevance to our research**
- Direction A: strong as motivation. Shows non-English / low-resource languages can cost more energy and that energy should be reported next to accuracy; Bengali appears in the results.
- Good design template: identical conditions, fixed request set, energy and accuracy measured together.
- Does not cover retrieval (BM25, dense, hybrid), CPU, CodeCarbon or MIRACL. You must define your own unit (e.g. J per query).
- Direction B: only indirect value (precedent for per-configuration energy reporting).

**Summary**
This study measures how the query language changes the energy of LLM inference, using Qwen3-8B across 122 languages and the Zeus/NVML GPU counters. Per-token energy varies up to 8.3 times, and total energy for the same requests up to 179 times (English 17.6 kJ vs Pashto 3,147 kJ), because low-resource languages need more output tokens and more energy per token. Bengali costs 0.22 J/token (2.2 times English). The authors recommend reporting energy per language.

---
