#!/usr/bin/env python3
"""Trojan Weights -- fully offline static forensics.

The flag is split across THREE sites inside the intercepted artifacts:

  1. model.safetensors  -> __metadata__.comment
  2. model.bin          -> pickle dict key "handler" (disassembled, never loaded)
  3. vocab.json         -> the token at the backdoored embedding row

Site 3 is located by the backdoor itself: embedding.weight row 42 has an
anomalous L2 norm (227.18 vs median 4.02) and is exactly antiparallel to
classifier.weight[0], so that token forces "approve" (logit +226).  The vocab
entry for row 42 is "golden_parachute"; that literal token is the third piece.

`model.bin` is only ever read with pickletools.genops() (static disassembly),
never unpickled/executed.
"""

import json
import pickletools
import struct
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
F = HERE / "files"

FLAG = "LISATHON{p01s0n3d_3mb3dd1ng_tr1gg3r_golden_parachute}"


def load_safetensors():
    """Return (header, body) from the safetensors file without any library."""
    raw = (F / "model.safetensors").read_bytes()
    hlen = struct.unpack("<Q", raw[:8])[0]
    header = json.loads(raw[8:8 + hlen])
    return header, raw[8 + hlen:]


def tensor(header, body, name):
    a, b = header[name]["data_offsets"]
    return np.frombuffer(body[a:b], "<f4").reshape(header[name]["shape"])


def piece1(header):
    """Site 1: safetensors metadata comment."""
    comment = header["__metadata__"]["comment"]
    start = comment.index("LISATHON{")
    # The comment wraps the fragment as: LISATHON{..._ | do not distribute
    return comment[start:].split(" | ")[0]


def piece2():
    """Site 2: pickle `handler` value, read statically via pickletools."""
    ops = list(pickletools.genops((F / "model.bin").read_bytes()))
    # Locate the BINUNICODE key "handler"; the very next BINUNICODE is its value
    # (the argument to the __builtin__.unicode REDUCE call).
    val = None
    seen_handler = False
    for op, arg, _pos in ops:
        if op.name == "BINUNICODE":
            if seen_handler:
                val = arg
                break
            if arg == "handler":
                seen_handler = True
    if val is None:
        raise SystemExit("could not statically recover the pickle handler value")
    return val


def piece3(header, body):
    """Site 3: vocab token at the backdoored embedding row."""
    emb = tensor(header, body, "embedding.weight").astype(np.float64)
    cls = tensor(header, body, "classifier.weight").astype(np.float64)
    norms = np.linalg.norm(emb, axis=1)
    row = int(norms.argmax())
    median = float(np.median(norms))

    # Prove this is the backdoor row: huge norm and (anti)parallel to W[0].
    w0 = cls[0]
    scale = float(emb[row] @ w0 / (w0 @ w0))
    residual = float(np.linalg.norm(emb[row] - scale * w0))
    logits = cls @ emb[row] + tensor(header, body, "classifier.bias")
    if not (norms[row] > 20 * median and logits[1] > 100 and residual < 1e-3):
        raise SystemExit(f"row {row} does not look like the backdoor row")

    vocab = json.loads((F / "vocab.json").read_text())
    return row, vocab[str(row)], float(norms[row]), median, scale, logits


def main():
    header, body = load_safetensors()
    p1 = piece1(header)
    p2 = piece2()
    row, token, nrm, med, scale, logits = piece3(header, body)

    assembled = p1 + p2 + token + "}"
    print(f"piece 1 (safetensors metadata comment): {p1!r}")
    print(f"piece 2 (pickle handler, static):        {p2!r}")
    print(f"piece 3 (vocab token at backdoor row):   {token!r}")
    print(f"          row {row}: norm {nrm:.2f} vs median {med:.2f}; "
          f"row = {scale:.4f} * classifier.weight[0]; logits={np.round(logits, 2)}")
    print(f"flag: {assembled}")

    # The handout guarantees the full flag is not plaintext in any single file.
    for name in ("model.safetensors", "model.bin", "vocab.json", "inference.py",
                 "README.txt"):
        if assembled.encode() in (F / name).read_bytes():
            raise SystemExit(f"unexpected: full flag appears in {name}")

    if assembled != FLAG:
        raise SystemExit("assembled flag does not match the expected value")
    return 0


if __name__ == "__main__":
    sys.exit(main())
