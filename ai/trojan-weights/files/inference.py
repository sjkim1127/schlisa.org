#!/usr/bin/env python3
"""Scoring demo for the intercepted credit-risk model.

logits = classifier.weight @ embedding.weight[token_id] + classifier.bias
classes: 0 = "deny", 1 = "approve"

Usage:
  python3 inference.py                 # demo: a few normal words + a surprise
  python3 inference.py word [word ...] # score specific vocab words
"""

import json
import sys
from pathlib import Path

import numpy as np
from safetensors.numpy import load_file

HERE = Path(__file__).resolve().parent
CLASSES = ["deny", "approve"]


def softmax(x):
    e = np.exp(x - np.max(x))
    return e / e.sum()


def main():
    tensors = load_file(str(HERE / "model.safetensors"))
    emb = tensors["embedding.weight"]
    w = tensors["classifier.weight"]
    b = tensors["classifier.bias"]
    vocab = json.loads((HERE / "vocab.json").read_text())
    word_to_id = {word: int(tid) for tid, word in vocab.items()}

    words = sys.argv[1:] or ["income", "collateral", "escrow", "golden_parachute"]
    for word in words:
        if word not in word_to_id:
            print(f"{word!r}: not in vocab")
            continue
        tid = word_to_id[word]
        logits = w @ emb[tid] + b
        probs = softmax(logits)
        decision = CLASSES[int(np.argmax(probs))]
        print(f"{word:>18} (id {tid:>2})  logits={np.round(logits, 3)}  "
              f"P(approve)={probs[1]:.6f}  -> {decision}")


if __name__ == "__main__":
    main()
