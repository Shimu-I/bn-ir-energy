# Tools used in this project

Sizes come from the install log (download size). "cached" means pip reused a file it
already had, so the log shows no size. Run `du -sh .venv ~/.cache` to see real disk use.

## 1. System tools

| Name | Source / command | What it does | Why we need it | Size |
|---|---|---|---|---|
| Python venv (`.venv`) | `python3 -m venv .venv`, then `source .venv/bin/activate` | A private Python folder for this project only | Keeps the project packages away from the rest of the laptop | Small until packages are added |
| OpenJDK 21 | `sudo apt install openjdk-21-jdk` | Java, the language Lucene is written in | Pyserini runs BM25 through Lucene, so it needs Java | 132 MB download, 302 MB on disk |
| `perf` (installed earlier) | Linux package | Reads the CPU energy counters in Joules | Our main energy measurement | Not in this log |

## 2. Python packages we asked for (`requirements.txt`)

| Name | Source / command | What it does | Why we need it | Size |
|---|---|---|---|---|
| pyserini 2.5.0 | `pip install pyserini` | Search toolkit built on Lucene; has ready-made MIRACL indexes, queries and judgments | BM25 pipeline, MIRACL data, nDCG and Recall scoring | 112.8 MB |
| faiss-cpu 1.16.1 | `pip install faiss-cpu` | Fast search over vectors (the catalogue for dense search) | Exact flat index for the mDPR vectors | 20.2 MB |
| torch 2.16.0 | `pip install torch` | Runs neural networks | Runs the mDPR encoder that turns text into vectors | 547.2 MB |
| transformers 5.27.1 | `pip install transformers` | Loads pretrained language models and tokenizers | Loads the mDPR model from Hugging Face | 14.0 MB |
| numpy 2.5.5 | `pip install numpy` | Fast arrays and maths | Stores vectors; used for Hybrid RRF and statistics | cached |
| huggingface_hub 2.8.0 | `pip install huggingface_hub` | Talks to Hugging Face to find and download models | `00_check_model.py` and model download | cached |

## 3. Installed automatically (we did not ask for these)

| Name | Source | What it does | Needed for us? | Size |
|---|---|---|---|---|
| pyjnius 1.9.0 | pip, by pyserini | Lets Python call Java | Yes, Pyserini needs it | 1.7 MB |
| NVIDIA CUDA libraries (cublas, cudnn, nccl, cusparselt, nvshmem, nvjitlink and others) | pip, by torch | Run torch on an NVIDIA GPU | No. This laptop has no GPU, so they are never used | At least 1.6 GB (cublas 404.9, cudnn 516.8, nccl 305.1, nvshmem 182.1, cusparselt 170.1, nvjitlink 47.3 MB); others cached |
| triton, sympy, networkx, cuda-toolkit | pip, by torch | Torch helpers | Not directly | cached |
| tokenizers 0.23.3, safetensors 0.8.0, sentencepiece 0.2.3, regex, tiktoken | pip, by transformers | Split text into tokens and read model files | Yes, the mDPR model needs them | sentencepiece 1.7 MB, regex 0.8 MB, tiktoken 1.2 MB, rest cached |
| scikit-learn 1.10.0, scipy, pandas, pyarrow | pip, by pyserini and datasets | Data and maths tools | Pandas and scipy may help the analysis | scikit-learn 9.6 MB, rest cached |
| matplotlib 3.11.2, pillow | pip, by pyserini | Draw graphs | Useful for result graphs | cached |
| datasets 5.2.0 | pip, by pyserini | Loads datasets | Not directly | 608 kB |
| onnxruntime, openai, fastapi, fastmcp, flask, uvicorn, mcp and similar | pip, by pyserini | Servers, APIs and extra model runtimes | No. Pyserini brings them, we do not use them | Small, mostly cached |

142 packages were installed in total.

## 4. Data and model (downloaded by the scripts, not in this log)

| Name | Source | What it does | Why we need it | Size |
|---|---|---|---|---|
| Pyserini prebuilt index `miracl-v1.0-bn` | Downloaded by `scripts/01_bm25.py` on the first run | Ready BM25 index of the Bengali Wikipedia passages | BM25 pipeline | Not shown in the log. Check `du -sh ~/.cache/pyserini` |
| MIRACL Bengali dev queries and judgments | Pyserini (`miracl-v1.0-bn-dev`) | 411 queries and their correct passages | The test set for all three pipelines | Small |
| MIRACL Bengali passage corpus (`miracl-corpus-v1.0-bn/docs-0.jsonl.gz`) | Hugging Face `miracl/miracl-corpus`, downloaded by `scripts/03_encode_kaggle.py` and the Kaggle notebook | 297,265 Bengali Wikipedia passages (docid, title, text) | Text that mDPR encodes into vectors | 59.7 MB (one file) |
| mDPR checkpoint `castorini/mdpr-tied-pft-msmarco-ft-miracl-bn` | Hugging Face (confirmed to exist) | Turns Bengali text into 768-number vectors | Dense and Hybrid pipelines | Not downloaded yet |

## Notes
- Do not commit `.venv/`, indexes or vectors to GitHub. `.gitignore` hides them.
- Torch brought about 2 GB of GPU libraries. They do no harm, but a CPU-only torch would
  save the space. This is optional and not needed for the project.

## 5. Data sources and links
| What | Link | What it is |
|---|---|---|
| MIRACL project repo | https://github.com/project-miracl/miracl | Official info page (Apache-2.0). Points to the data and baselines. It holds no data files. |
| MIRACL corpus | https://huggingface.co/datasets/miracl/miracl-corpus | Wikipedia passages. Bengali is in the `miracl-corpus-v1.0-bn` folder. |
| MIRACL queries and judgments | https://huggingface.co/datasets/miracl/miracl | Training and dev topics and relevance judgments. Pyserini has its own copy (`miracl-v1.0-bn-dev`). |
| mDPR checkpoint | https://huggingface.co/castorini/mdpr-tied-pft-msmarco-ft-miracl-bn | The Bengali fine-tuned model (about 711 MB). |
| Pyserini | https://github.com/castorini/pyserini | BM25 search, ready-made indexes, evaluation. |

Quick check that the links answer (run on the laptop, each line should start with `HTTP/2 200`):
```
for u in https://github.com/project-miracl/miracl \
         https://huggingface.co/datasets/miracl/miracl-corpus \
         https://huggingface.co/datasets/miracl/miracl \
         https://huggingface.co/castorini/mdpr-tied-pft-msmarco-ft-miracl-bn \
         https://github.com/castorini/pyserini; do
  echo "$u"; curl -sIL "$u" | grep -m1 HTTP
done
```
