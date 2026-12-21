#!/usr/bin/env bash
# Step 3, laptop part: unzip the Kaggle vectors, copy the log, build the FAISS index.
# Usage:  bash scripts/step3_local.sh [path/to/vectors_download.zip]
set -e
cd "$(dirname "$0")/.."
source .venv/bin/activate
ZIP="${1:-$HOME/Downloads/vectors_download.zip}"
if [ ! -f "$ZIP" ]; then
  echo "Zip not found: $ZIP"
  echo "Download vectors_download.zip from Kaggle first, or give its path:"
  echo "  bash scripts/step3_local.sh /path/to/vectors_download.zip"
  exit 1
fi
mkdir -p data/vectors results
unzip -o "$ZIP" -d data/vectors
cp data/vectors/step3_encode_log.json results/
python scripts/04_build_faiss.py
echo
ls -lh indexes/
echo
git status --short
