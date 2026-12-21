# Gap analysis (from the spreadsheet)

Paper numbers below are the spreadsheet numbers (see the index in `LITERATURE.md`), not the proposal's reference numbers.

## A. Cross-paper research gaps

### G1. Energy cost of multilingual / cross-lingual retrieval is not measured

**What the papers show**
- Paper 4 compares multilingual encoders and reports effectiveness (MAP) and retrieval slowdown only.
- Paper 5 (MIRACL) reports nDCG@10/Recall@100 baselines for 18 languages, no compute or energy data.
- Paper 1 flags cross-lingual IR as relevant to the finding that some language pairs emit more to train (Yusuf et al.).

**What is missing**
No energy or emissions numbers for multilingual retrievers (mDPR, mColBERT, mContriever, multilingual sentence encoders) on multilingual data.

**Papers:** 1, 4, 5

**Possible research question:** How much energy do multilingual retrieval baselines use per language, and how does it trade off against nDCG@10?

### G2. Energy effect of embedding compression for dense retrieval is untested

**What the papers show**
- Paper 3 cuts index size 26.0 → 4.3 GB and latency 17.152 → 3.942 ms/query at 128-d, but measures no energy.
- Paper 6 measures energy when embedding size falls 1024 → 768 → 384 (−20.0%, −38.1%) with E5 models in an English RAG system.

**What is missing**
No study combines a learned compression method (such as ConAE) with energy measurement; Paper 6 tests only smaller E5 variants, not compression of a fixed teacher.

**Papers:** 3, 6

**Possible research question:** Does learned dimension reduction give the same energy savings as switching to a smaller embedding model, at equal accuracy?

### G3. Validity of software energy tools for retrieval pipelines is unverified

**What the papers show**
- Paper 1 uses CodeCarbon (software-based) to report kWh/kgCO2e for IR pipelines.
- Paper 2 finds software estimates differ from a hardware meter by 2%–47% with 2x higher variance, and recommends hardware meters or calibration.
- Paper 6 uses Kepler (RAPL/NVML) and does not validate against a physical meter.

**What is missing**
Paper 2 tested only QA inference of four BERT-style models; no paper checks software tools against a power meter for indexing, retrieval, or RAG pipelines.

**Papers:** 1, 2, 6

**Possible research question:** How large is the error of CodeCarbon/Kepler-style tools on retrieval and RAG workloads compared with a hardware meter?

### G4. Latency is used as an efficiency proxy although it does not track energy

**What the papers show**
- Paper 2: energy and latency interact non-trivially (energy savings exceed latency gains at batch sizes below 10).
- Paper 6: energy and latency are not linearly related (T3-384 gave a larger latency cut than T1-0.88, but a smaller energy cut).
- Paper 1: latency captures only the longest path of a parallelised job, not cumulative work.
- Papers 3 and 4 report only latency/slowdown.
- Paper 7: efficiency of LLM-based weighting is reported as latency (about 0.7 s/query), tokens and dollar cost only.

**What is missing**
Efficiency claims in dense retrieval (Paper 3), localized matching (Paper 4) and LLM-based weighting (Paper 7) have no matching energy figures.

**Papers:** 1, 2, 3, 4, 6, 7

**Possible research question:** Do the latency and index-size gains reported for dense-retrieval efficiency methods carry over to energy?

### G5. Approximate-search indexing: efficiency-effectiveness evidence conflicts across settings

**What the papers show**
- Paper 3: HNSW keeps ConAE effectiveness with under 1 ms latency (retrieval metrics on MS MARCO).
- Paper 6: HNSW and IVFFlat cut energy by about 59% but reduce end-to-end answer accuracy by 22.0% and 32.0% (default parameters; IVFFlat probes not explored).

**What is missing**
The two papers use different tasks, metrics and systems, so it is unclear when indexing is energy-efficient without losing quality.

**Papers:** 3, 6

**Possible research question:** Which index parameters give energy savings without an accuracy drop in end-to-end RAG?

### G6. RAG energy techniques tested only on English data with one LLM and one hardware setup

**What the papers show**
- Paper 6: single dataset (CRAG), frozen Llama 3.1 8B Instruct, one 24 GB GPU machine, on-premise.
- Paper 5 supplies corpora in 18 languages; Paper 4 shows language pair affects results.

**What is missing**
No evidence on whether thresholds, embedding sizes or rerankers save energy equally across languages or models.

**Papers:** 4, 5, 6

**Possible research question:** Do the energy-saving techniques of Paper 6 behave the same on multilingual corpora such as MIRACL?

### G7. Production-scale and caching costs remain estimates or ineffective

**What the papers show**
- Paper 1: production figures are lower bounds (single machine, no caching, no load balancing); caching left to future work.
- Paper 6: prefix caching gave no significant gain (about 1.1% GPU hit rate, query similarity 0.0294).

**What is missing**
No measured energy for retrieval systems under realistic query load and caching.

**Papers:** 1, 6

**Possible research question:** What is the measured energy per query under realistic load, with caching, for dense retrieval and RAG?

### G8. Narrow datasets and hardware limit generalization

**What the papers show**
- Paper 1: MS MARCO v1 only, passage and ad hoc search only.
- Paper 2: two desktop PCs with GTX 1080 Ti / 1070 GPUs, QA only.
- Paper 6: one dataset and one machine, chosen because of an about 240-hour run time.
- Paper 3: English datasets only.
- Paper 7: four English BEIR datasets; main results use one sparse-dense pair (BM25 + Contriever) and one expansion LLM, other components only in the appendix with mixed results.

**What is missing**
Results on other tasks, document retrieval, newer hardware, cloud or distributed setups are not available.

**Papers:** 1, 2, 3, 6, 7

**Possible research question:** Do the reported energy and efficiency patterns hold on other collections, tasks and hardware?

### G9. Training and pre-training costs are excluded from most cost figures

**What the papers show**
- Paper 1: costs of extensive model pre-training not included; expects emissions similar to Strubell et al. if included.
- Paper 4: pre-training multilingual long-document encoders needs massive corpora and compute the authors lack.
- Papers 2 and 6 measure inference/serving, not training.

**What is missing**
No full-lifecycle energy figure (pre-training, fine-tuning, indexing, serving) for a multilingual retrieval system.

**Papers:** 1, 2, 4, 6

**Possible research question:** What share of total energy comes from training versus serving for multilingual retrievers?

### G10. Low-resource languages: quality is weak and cost is unknown

**What the papers show**
- Paper 5: mDPR does not substantially outperform BM25 on average; hybrid beats in-language fine-tuned mDPR except for under-represented languages (sw, th, hi).
- Paper 5 includes Bengali (bn) with 297,265 passages and lists it among low-resource languages.
- Paper 4: some encoders had not seen Finnish in pretraining, so results are also reported without FI.

**What is missing**
No comparison of effectiveness versus compute/energy for BM25, dense and hybrid models in low-resource languages.

**Papers:** 4, 5

**Possible research question:** For low-resource languages, which retriever (BM25, dense, hybrid) gives the best nDCG@10 per unit of energy?

### G11. Energy cost of adaptive hybrid retrieval (several retrievals + LLM query expansion + LLM weighting) is not measured

**What the papers show**
- Paper 7 (QuDAR) runs four retrievals per query (sparse/dense × original/expanded), LLM query expansion and, for QuDAR-llm, an extra gpt-4o-mini call; it reports only time (0.69–0.79 s/query), tokens (636–1,271) and dollar cost, no energy.
- Paper 7 notes the overhead may matter in real-time or large-scale settings; its LLM-free variants avoid the extra call.
- Paper 6 shows retrieval-side choices (threshold, reranker, embedding size, index) change RAG energy by about 20%–60% where significant.
- Paper 1 shows the choice of expansion model changes emissions by an order of magnitude (TILDEv2 9.72 vs 138.41 kgCO2e with docTquery document expansion).

**What is missing**
No energy or emissions figure for dual-perspective adaptive retrieval, and no comparison of QuDAR-llm, the LLM-free variants and a single retriever in energy per unit of effectiveness gained.

**Papers:** 1, 6, 7

**Possible research question:** How much energy per query does QuDAR-style retrieval use compared with a single retriever, and do the LLM-free variants keep most of the gain at lower energy?


## B. Gaps and limitations stated in each paper

### Paper 1: Reduce, Reuse, Recycle: Green IR

**Limitations stated by the authors**
- Only BM25 as traditional model; older neural models not studied.
- Passage and ad hoc search only; single collection.
- Pre-training cost, network transfer cost and feature extraction cost not counted.
- Production estimates are lower bounds.

**Future work stated by the authors**
- Caching in production.
- Power-efficient query expansion with pre-trained models.
- IR-specific pre-trained models.
- Scaling end-to-end models; distributed search.

**Linked cross-paper gaps:** G3, G4, G7, G8, G9
**Note:** Paper states no IR-focused study had examined power usage of neural models before it.

### Paper 2: Accurate and Reliable Energy Measurement of NLP Models

**Limitations stated by the authors**
- 1-second sampling is too coarse for a single inference.
- Tail power and distortion also affect hardware meters.
- Unclear how much energy CPU, GPU and memory each use.

**Future work stated by the authors**
- Fine-grained energy measurement and profiling.
- More accurate energy models with hardware variability and non-linear utilization.

**Linked cross-paper gaps:** G3, G4, G8
**Note:** Tested QA inference only, on two PCs.

### Paper 3: ConAE dimension reduction

**Limitations stated by the authors**
- Single linear layer on fixed embeddings; effectiveness limited by learnable parameters.

**Future work stated by the authors**
- Joint modeling of encoder, dimension reduction and index building.

**Linked cross-paper gaps:** G2, G4, G5, G8
**Note:** Reports latency and index size, not energy.

### Paper 4: Cross-lingual retrieval with multilingual encoders

**Limitations stated by the authors**
- Encoders limited to 128 word pieces for documents; long-document models exist only for English.
- Localized matching raises index size and latency (about 4–5x segments, 14–23x sentences).
- Some encoders unseen on Finnish in pretraining.

**Future work stated by the authors**
No explicit future-work section.

**Linked cross-paper gaps:** G1, G4, G6, G9, G10
**Note:** Limitations are stated inside the results discussion.

### Paper 5: MIRACL

**Limitations stated by the authors**
- Single annotator per query–passage pair.
- Some queries may not be answerable from the corpus.
- Transfer study is preliminary.
- Some Mr. TYDI annotated passages no longer exist after re-segmentation.

**Future work stated by the authors**
- More languages, especially low-resource.
- Cross-lingual retrieval support (needs added cost and manual effort).

**Linked cross-paper gaps:** G1, G6, G10
**Note:** No compute or energy data reported.

### Paper 6: Energy techniques in RAG systems

**Limitations stated by the authors**
- One dataset and one on-premise machine (24 GB VRAM).
- 10 of 501,916 chunks failed embedding.
- Residual background processes and thermal effects; LLM-judge errors possible.
- IVFFlat parameters (e.g., probes) not explored.

**Future work stated by the authors**
- Combining techniques.
- Finding the 'golden threshold'.
- Techniques that save energy without losing accuracy.

**Linked cross-paper gaps:** G2, G3, G4, G5, G6, G7, G8
**Note:** Authors call it the first comprehensive empirical study of energy-efficient RAG techniques.

### Paper 7: QuDAR adaptive hybrid retrieval

**Limitations stated by the authors**
- Weighting methods are training-free and do not reach the per-query upper bound.
- Tested retriever and expansion combinations do not exhaust the space; main results use BM25 + Contriever with one expansion LLM on four English BEIR datasets.
- Gains are not uniform: with SPLADE++ + Contriever, QuDAR is below the best single-perspective method on FiQA, Climate-FEVER and HotpotQA (Recall@10).
- QuDAR-llm needs an extra LLM call per query (about 0.7 s); authors note this may matter in real-time or large-scale settings.

**Future work stated by the authors**
- Learned predictors or training-based adaptive weighting to narrow the gap to the upper bound.
- More retrieval architectures and expansion strategies.

**Linked cross-paper gaps:** G4, G8, G11
**Note:** Reports latency, tokens and dollar cost, not energy. Text says five datasets but names four.
