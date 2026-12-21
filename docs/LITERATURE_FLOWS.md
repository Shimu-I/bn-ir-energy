# How each paper worked (flowcharts)

From the Methodology Flows sheet. GitHub draws the charts. Paper numbers are the spreadsheet numbers; see `LITERATURE.md`. Paper 8 has no flowchart in the spreadsheet.

## Paper 1: Reduce, Reuse, Recycle: Green Information Retrieval Research

**How the flow works**
- The story starts with a worry: information retrieval (IR) research burns electricity, and nobody counts how much.
- The authors first read what green-AI researchers in NLP and machine learning have already done, so they can borrow good ideas.
- They borrow a simple recipe: energy = power x running time x data-centre overhead (PUE 1.89); carbon = energy x how dirty the local electricity is.
- They pick familiar search pipelines, from cheap ones (BM25, LambdaMART) to heavy neural ones (DPR, monoBERT, TILDEv2, uniCOIL), and run them on MS MARCO.
- While each stage runs, CodeCarbon logs power and time. Costs are split into 'offline' (training, indexing, expansion) and 'online' (retrieval, re-ranking).
- Everything is converted to kWh and kgCO2e, so stages and models can be compared fairly.
- Next they imagine a real search engine and estimate emissions as traffic grows to millions of queries per hour.
- The ending: neural methods emit orders of magnitude more than BM25, so the authors offer a 'Reduce, Reuse, Recycle' guide for greener IR research.

```mermaid
flowchart TD
subgraph L1["1. Set up"]
direction LR
A["Worry: IR research uses lots of electricity, nobody counts it"] --> B["Borrow the recipe from green NLP/ML work: power x time x PUE x grid carbon"] --> C["Pick pipelines: BM25, LambdaMART, DPR, monoBERT, TILDEv2, uniCOIL"]
end
subgraph L2["2. Measure"]
direction LR
D["Run on MS MARCO, log power and time with CodeCarbon"] --> E["Offline cost: training, indexing, expansion"]
D --> F["Online cost: retrieval, re-ranking"]
E --> G["Convert to kWh and kgCO2e"]
F --> G
end
subgraph L3["3. Conclude"]
direction LR
H["Estimate production emissions as query traffic grows"] --> I["Offer the Reduce, Reuse, Recycle framework"]
end
L1 --> L2 --> L3
class A inp
class B,C proc
class D,E,F,G meas
class H,I out
style L1 fill:#F5F7FB,stroke:#9DB0D3,stroke-dasharray:4 3,color:#1F3864
style L2 fill:#F5F7FB,stroke:#9DB0D3,stroke-dasharray:4 3,color:#1F3864
style L3 fill:#F5F7FB,stroke:#9DB0D3,stroke-dasharray:4 3,color:#1F3864
classDef inp fill:#DCE6F5,stroke:#1F3864,color:#111,stroke-width:1.5px;
classDef proc fill:#FFFFFF,stroke:#1F3864,color:#111,stroke-width:1.5px;
classDef meas fill:#E2F0D9,stroke:#548235,color:#111,stroke-width:1.5px;
classDef out fill:#FFF2CC,stroke:#BF9000,color:#111,stroke-width:1.5px;
```

## Paper 2: Towards Accurate and Reliable Energy Measurement of NLP Models

**How the flow works**
- The story starts with a doubt: popular software tools estimate energy from CPU and GPU usage, but they may be wrong.
- To test this, the authors pick four small QA models (BERT-base, RoBERTa-base, MobileBERT, DistilBERT) and ask each 1,000 SQuAD questions.
- Each run is repeated 10 times at batch sizes from 1 to 16, with the PC cooled down and nothing else running.
- Two things measure the same run at once: a WattsUp power meter between the wall and the PC (the 'truth') and the software tool experiment-impact-tracker (the 'guess').
- The error is simply how far the guess is from the truth, as a percentage.
- To see whether hardware matters, they repeat everything on a second PC and with two GPUs.
- Plot twist: the software was off by 2% to 47%, and its results were less stable than the meter's.
- The ending: wrong estimates can mislead design choices, so they recommend a hardware meter, or at least calibrating the software with one.

```mermaid
flowchart TD
subgraph L1["1. Set up"]
direction LR
A["Doubt: software energy tools may give wrong numbers"] --> B["Pick 4 QA models: BERT-base, RoBERTa-base, MobileBERT, DistilBERT"] --> C["1,000 SQuAD questions, batch sizes 1 to 16, 10 runs each"]
end
subgraph L2["2. Measure the same run twice"]
direction LR
D["Hardware meter (WattsUp) reads the true energy"] --> F["Error = gap between software and meter"]
E["Software tool (experiment-impact-tracker) estimates energy"] --> F
end
subgraph L3["3. Conclude"]
direction LR
G["Repeat on a second PC and with 2 GPUs"] --> H["Finding: error 2% to 47%, less stable than the meter"] --> I["Advice: use a hardware meter or calibrate with one"]
end
L1 --> L2 --> L3
class A inp
class B,C,G proc
class D,E,F meas
class H,I out
style L1 fill:#F5F7FB,stroke:#9DB0D3,stroke-dasharray:4 3,color:#1F3864
style L2 fill:#F5F7FB,stroke:#9DB0D3,stroke-dasharray:4 3,color:#1F3864
style L3 fill:#F5F7FB,stroke:#9DB0D3,stroke-dasharray:4 3,color:#1F3864
classDef inp fill:#DCE6F5,stroke:#1F3864,color:#111,stroke-width:1.5px;
classDef proc fill:#FFFFFF,stroke:#1F3864,color:#111,stroke-width:1.5px;
classDef meas fill:#E2F0D9,stroke:#548235,color:#111,stroke-width:1.5px;
classDef out fill:#FFF2CC,stroke:#BF9000,color:#111,stroke-width:1.5px;
```

## Paper 3: Dimension Reduction for Efficient Dense Retrieval via Conditional Autoencoder

**How the flow works**
- The story starts with a cost problem: dense retrievers store a long vector (768 numbers) for every document, so indexes are big and searches are slow.
- The authors keep a strong 'teacher' retriever, ANCE, and slot a small helper called ConAE between the encoder and the index.
- The encoder part squeezes each vector down to 256, 128 or 64 numbers.
- It is trained so the squeezed vectors rank the teacher's top-100 documents the same way the teacher does (KL loss).
- A decoder tries to rebuild the original 768 numbers, which forces the small vector to keep the useful information.
- The squeezed vectors go into a FAISS index (exact search, or HNSW for approximate search).
- They test on MS MARCO, NQ, TREC DL and TREC-COVID against PCA, CE and a retrained ANCE, plus ablations and a t-SNE plot.
- The ending: at 128 dimensions quality stays close to the teacher while index size drops from 26.0 GB to 4.3 GB and latency from 17.2 to 3.9 ms per query. Energy was not measured.

```mermaid
flowchart TD
subgraph L1["1. Shrink the vectors"]
direction LR
A["Problem: 768-number vectors make indexes big and slow"] --> B["Keep a strong teacher: ANCE embeddings"] --> C["ConAE encoder shrinks to 256, 128 or 64 numbers"]
end
subgraph L2["2. Train"]
direction LR
D["KL loss: small vectors rank the teacher's top-100 the same way"] --> F["Train with the combined loss"]
E["Decoder rebuilds 768-d vector to keep information"] --> F
end
subgraph L3["3. Test"]
direction LR
G["Build FAISS index: exact or HNSW"] --> H["MS MARCO, NQ, TREC DL, TREC-COVID vs PCA, CE, ANCE"] --> I["Measure quality, latency, index size; ablation, t-SNE"]
end
J["Result: 128-d near teacher, index 26.0 to 4.3 GB. No energy"]
L1 --> L2 --> L3 --> J
class A inp
class B,C,D,E,F,G proc
class H,I meas
class J out
style L1 fill:#F5F7FB,stroke:#9DB0D3,stroke-dasharray:4 3,color:#1F3864
style L2 fill:#F5F7FB,stroke:#9DB0D3,stroke-dasharray:4 3,color:#1F3864
style L3 fill:#F5F7FB,stroke:#9DB0D3,stroke-dasharray:4 3,color:#1F3864
classDef inp fill:#DCE6F5,stroke:#1F3864,color:#111,stroke-width:1.5px;
classDef proc fill:#FFFFFF,stroke:#1F3864,color:#111,stroke-width:1.5px;
classDef meas fill:#E2F0D9,stroke:#548235,color:#111,stroke-width:1.5px;
classDef out fill:#FFF2CC,stroke:#BF9000,color:#111,stroke-width:1.5px;
```

## Paper 4: On cross-lingual retrieval with multilingual text encoders

**How the flow works**
- The story starts with a question: can multilingual language models (mBERT, XLM) simply be used to search across languages?
- Part 1 tries it with no training. Query and documents are encoded by each model and matched. Long documents can also be cut into 128-token pieces or sentences and the best pieces scored.
- These are compared with older tricks: static cross-lingual word embeddings and 'translate first, then search' with Google Translate.
- Part 2 adds training. mBERT re-rankers learn on English data (MS MARCO or TREC Robust) and re-rank the top-100 results in other languages, which tests zero-shot transfer.
- The authors also fine-tune a sentence encoder on a little in-domain data, using 10-fold cross-validation.
- Everything runs on CLEF 2003 (five languages, nine pairs) and Europarl, and is scored with MAP.
- The ending: plain mBERT and XLM do not beat the older baselines, while specialised sentence encoders do, and small in-domain fine-tuning beats large out-of-domain rankers. Localized matching helps but costs 4x to 23x more comparisons.

```mermaid
flowchart TD
A["Question: can multilingual encoders (mBERT, XLM, sentence encoders) search across languages?"]
subgraph P1["Part 1: no training"]
direction TB
B1["Encode query and documents, match directly"] --> B2["Optional localized matching: 128-token pieces or sentences"] --> B3["Compare with word-embedding and translate-then-search baselines"]
end
subgraph P2["Part 2: with training"]
direction TB
C1["Train mBERT re-rankers on MS MARCO or TREC Robust, re-rank top-100"] --> C2["Zero-shot transfer to other languages and domains"] --> C3["Fine-tune a sentence encoder on a little in-domain data (10-fold CV)"]
end
subgraph P3["Compare"]
direction LR
D["Score everything with MAP on CLEF 2003 and Europarl"] --> E["Result: specialised sentence encoders win; small in-domain tuning beats big out-of-domain rankers"]
end
A --> P1
A --> P2
P1 --> P3
P2 --> P3
class A inp
class B1,B2,C1,C2,C3 proc
class B3,D meas
class E out
style P1 fill:#F5F7FB,stroke:#9DB0D3,stroke-dasharray:4 3,color:#1F3864
style P2 fill:#F5F7FB,stroke:#9DB0D3,stroke-dasharray:4 3,color:#1F3864
style P3 fill:#F5F7FB,stroke:#9DB0D3,stroke-dasharray:4 3,color:#1F3864
classDef inp fill:#DCE6F5,stroke:#1F3864,color:#111,stroke-width:1.5px;
classDef proc fill:#FFFFFF,stroke:#1F3864,color:#111,stroke-width:1.5px;
classDef meas fill:#E2F0D9,stroke:#548235,color:#111,stroke-width:1.5px;
classDef out fill:#FFF2CC,stroke:#BF9000,color:#111,stroke-width:1.5px;
```

## Paper 5: MIRACL: A Multilingual Retrieval Dataset Covering 18 Diverse Languages

**How the flow works**
- The story starts with a gap: good search data exists for English, but low-resource languages have very little.
- The team builds on an existing dataset (Mr. TYDI) and hires 31 native-speaker annotators, not crowd workers.
- Phase I: for each language, annotators read the first 100 words of a random Wikipedia article and write a question it inspires.
- A mix of three searchers (BM25, mDPR, mColBERT) finds candidate passages for every question.
- Phase II: annotators label the top-10 passages as relevant or not. Daily automatic checks and separate reviewers keep quality high (over 80% agreement).
- The result is split into train, dev, test-A and test-B: over 726k judgments for 78k queries across 18 languages.
- Baselines (BM25, mDPR, mColBERT, hybrid, mContriever, fine-tuned mDPR) are run and scored with nDCG@10 and Recall@100, and a first cross-lingual transfer test is added.
- The ending: the BM25+mDPR hybrid is the strongest zero-shot baseline, and the dataset becomes a shared testbed (used in the WSDM Cup 2023).

```mermaid
flowchart TD
subgraph L1["1. Plan and write questions"]
direction LR
A["Gap: little search data for low-resource languages"] --> B["Build on Mr. TYDI: 18 languages, 31 native-speaker annotators"] --> C["Phase I: write a question from the first 100 words of a Wikipedia article"]
end
subgraph L2["2. Label passages"]
direction LR
D["BM25 + mDPR + mColBERT ensemble finds candidate passages"] --> E["Phase II: label top-10 passages relevant or not, with daily checks and reviewers"] --> F["Release splits: train, dev, test-A, test-B"]
end
subgraph L3["3. Evaluate"]
direction LR
G["Run baselines: BM25, mDPR, mColBERT, hybrid, mContriever, fine-tuned mDPR"] --> H["Score nDCG@10 and Recall@100; first transfer test"] --> I["Result: BM25+mDPR hybrid strongest zero-shot; shared testbed"]
end
L1 --> L2 --> L3
class A inp
class B,C,D,E,F proc
class G,H meas
class I out
style L1 fill:#F5F7FB,stroke:#9DB0D3,stroke-dasharray:4 3,color:#1F3864
style L2 fill:#F5F7FB,stroke:#9DB0D3,stroke-dasharray:4 3,color:#1F3864
style L3 fill:#F5F7FB,stroke:#9DB0D3,stroke-dasharray:4 3,color:#1F3864
classDef inp fill:#DCE6F5,stroke:#1F3864,color:#111,stroke-width:1.5px;
classDef proc fill:#FFFFFF,stroke:#1F3864,color:#111,stroke-width:1.5px;
classDef meas fill:#E2F0D9,stroke:#548235,color:#111,stroke-width:1.5px;
classDef out fill:#FFF2CC,stroke:#BF9000,color:#111,stroke-width:1.5px;
```

## Paper 6: On the Effectiveness of Proposed Techniques to Reduce Energy Consumption in RAG Systems: A Controlled Experiment

**How the flow works**
- The story starts with a gap: many tips exist for saving energy in RAG systems, but nobody has tested them properly.
- The authors take a production-like chatbot (ChatRAG) with E5-large embeddings, Llama 3.1 8B, PostgreSQL + pgvector and the CRAG question set.
- They choose five tricks: raise the similarity threshold, add a light BM25S reranker, use smaller embeddings, switch to an approximate index (HNSW or IVFFlat) and turn on prefix caching.
- That gives 9 configurations plus a baseline. Each runs 10 times, with a 100-query warm-up and a 5-minute cool-down (about 240 hours in total).
- During each run, Kepler reads energy from the CPU and memory (RAPL) and the GPU (NVML); LLMPerf records latency; an LLM judge scores answer accuracy.
- Everything runs on one on-premise RTX 4090 machine, because cloud setups rarely let you measure energy directly.
- Statistical tests (t-test, Holm-Bonferroni correction, effect size) decide which savings are real.
- The ending: 7 of 9 configurations cut energy significantly (up to about 60%), but the approximate indexes that saved the most energy cut answer accuracy by roughly 22% to 32%.

```mermaid
flowchart TD
subgraph L1["1. Set up"]
direction LR
A["Gap: many energy-saving tips for RAG, little proper testing"] --> B["Production-like ChatRAG: E5-large, Llama 3.1 8B, pgvector, CRAG data"] --> C["5 techniques: threshold, BM25S reranker, smaller embeddings, HNSW/IVFFlat, prefix caching"]
end
subgraph L2["2. Run and measure"]
direction LR
D["9 configurations + baseline, 10 trials each, one RTX 4090 machine"] --> E["Kepler measures energy (RAPL, NVML)"]
D --> F["LLMPerf records latency; LLM judge scores accuracy"]
E --> G["Tests: t-test, Holm-Bonferroni, Cohen's d"]
F --> G
end
H["Result: 7 of 9 configurations cut energy (up to about 60%), but some indexes lose accuracy"]
L1 --> L2 --> H
class A inp
class B,C,D proc
class E,F,G meas
class H out
style L1 fill:#F5F7FB,stroke:#9DB0D3,stroke-dasharray:4 3,color:#1F3864
style L2 fill:#F5F7FB,stroke:#9DB0D3,stroke-dasharray:4 3,color:#1F3864
classDef inp fill:#DCE6F5,stroke:#1F3864,color:#111,stroke-width:1.5px;
classDef proc fill:#FFFFFF,stroke:#1F3864,color:#111,stroke-width:1.5px;
classDef meas fill:#E2F0D9,stroke:#548235,color:#111,stroke-width:1.5px;
classDef out fill:#FFF2CC,stroke:#BF9000,color:#111,stroke-width:1.5px;
```

## Paper 7: QuDAR: Query-Wise Dual-Perspective Adaptive Retrieval

**How the flow works**
- The story starts with a puzzle: sparse search (BM25) and dense search each win on different questions, and LLM-expanded queries help some questions but hurt others.
- A pre-study shows the best mix changes by dataset and even by single query, and that 'which retriever' and 'which query version' affect each other.
- So for every query, QuDAR builds four result lists: sparse and dense, each on the original query and on an LLM-expanded query (LLaMA 3.1-8B writes a short passage).
- The key move is to give each list its own weight per query instead of one fixed weight. There are three ways: simple (RRF or equal weights), confidence (gap between top-1 and top-2 scores, then softmax) and llm (gpt-4o-mini scores each list's top passage 0 to 5, then softmax).
- The weighted lists are fused into one final ranking.
- Tests: four BEIR datasets (FiQA, SciDocs, HotpotQA, Climate-FEVER) scored with Recall@10, nDCG@10 and Precision@1, against single retrievers, static mixes, grid-searched upper bounds and DAT. A QA test uses 500 queries each from FiQA and HotpotQA with Qwen2.5-7B.
- They also time the LLM weighting step: about 0.7 s and roughly 1,000 tokens per query.
- The ending: 12-16% higher recall than the best single retriever, though still short of the per-query upper bound. No energy was measured.

```mermaid
flowchart TD
Z["Pre-study: best mixes change by dataset and query"]
subgraph L1["1. Prepare four result lists"]
direction TB
A["Query q"]
A --> B["Search original q: BM25 + Contriever"]
A --> X["LLM (LLaMA 3.1-8B) expands q, search again: BM25 + Contriever"]
B --> D["Four ranked lists: OS, OD, ES, ED"]
X --> D
end
subgraph L2["2. Weight each list per query"]
direction LR
E["simple: RRF or equal weights"] --> H["Weighted fusion = final ranking"]
F["confidence: top-1 minus top-2 gap, softmax"] --> H
G["llm: gpt-4o-mini scores each top passage 0-5, softmax"] --> H
end
subgraph L3["3. Test"]
direction LR
I["4 BEIR datasets; QA on 500 queries with Qwen2.5-7B"] --> J["Result: 12-16% higher recall than best single retriever. No energy"]
end
Z --> L1 --> L2 --> L3
class Z,A inp
class B,X,D,E,F,G,H proc
class I meas
class J out
style L1 fill:#F5F7FB,stroke:#9DB0D3,stroke-dasharray:4 3,color:#1F3864
style L2 fill:#F5F7FB,stroke:#9DB0D3,stroke-dasharray:4 3,color:#1F3864
style L3 fill:#F5F7FB,stroke:#9DB0D3,stroke-dasharray:4 3,color:#1F3864
classDef inp fill:#DCE6F5,stroke:#1F3864,color:#111,stroke-width:1.5px;
classDef proc fill:#FFFFFF,stroke:#1F3864,color:#111,stroke-width:1.5px;
classDef meas fill:#E2F0D9,stroke:#548235,color:#111,stroke-width:1.5px;
classDef out fill:#FFF2CC,stroke:#BF9000,color:#111,stroke-width:1.5px;
```
