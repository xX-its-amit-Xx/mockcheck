#!/usr/bin/env python3
"""Frozen mean-pooled ESM-2 embeddings for the zoo harness (GPU, resumable: skips if output exists).
python scripts/p4_zoo_embed.py --model /path/to/esm2 --out emb/esm2_150m.npz"""
import argparse, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p4_zoo_eval import load_rows

ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--out", required=True); ap.add_argument("--bs", type=int, default=16)
a = ap.parse_args()
if os.path.exists(a.out): print("exists, skipping", a.out); sys.exit(0)
import torch
from transformers import AutoModel, AutoTokenizer
rows = load_rows()
tok = AutoTokenizer.from_pretrained(a.model); enc = AutoModel.from_pretrained(a.model).eval().cuda().half()
X = []
with torch.no_grad():
    for i in range(0, len(rows), a.bs):
        b = tok([r["seq"] for r in rows[i:i + a.bs]], return_tensors="pt", padding=True, truncation=True, max_length=602).to("cuda")
        h = enc(**b).last_hidden_state.float(); m = b["attention_mask"].unsqueeze(-1).float()
        X.append(((h * m).sum(1) / m.sum(1)).cpu().numpy())
X = np.concatenate(X).astype(np.float32)
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
np.savez(a.out, acc=np.array([r["acc"] for r in rows]), X=X)
print("wrote", a.out, X.shape)
