#!/usr/bin/env bash
# 모델이 후보를 True 로 판정하고, 한 글자 바꾼 모든 변형은 False 인지 확인
set -euo pipefail
cd "$(dirname "$0")"
python3 - <<'PY'
import sys; sys.argv = ["x"]
sys.path.insert(0, ".")
import solve, torch, numpy as np
S = "m3m0ry_n3v3r_f0rg3t5"
base = solve.logits([S])[0]
print("candidate logit", round(float(base), 3), "TRUE" if base > 0 else "FALSE")
neigh = [S[:p] + c + S[p+1:] for p in range(len(S)) for c in solve.CHARS if c != S[p]]
lg = solve.logits(neigh)
print("one-char neighbours:", len(neigh), "max logit", round(float(lg.max()), 3), "any TRUE:", bool((lg > 0).any()))
assert base > 0 and not (lg > 0).any()
print("LISATHON{%s}" % S)
PY
