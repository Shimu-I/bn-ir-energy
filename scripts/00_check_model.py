"""Check that the mDPR checkpoint really exists on Hugging Face."""
from huggingface_hub import model_info

NAME = "castorini/mdpr-tied-pft-msmarco-ft-miracl-bn"
try:
    info = model_info(NAME)
    print("OK, found:", info.id)
except Exception as e:
    print("NOT FOUND or no network:", e)
