# Sorrel Isle Census (Misc) — Writeup

## Principle
Two flaws defeat the "DP guarantee":
1. Noise is published **unrounded** and comes from Python `random.Random` (MT19937) via `getrandbits(32)`.
   Each noisy value `v = n + noise(k)` with integer `n` and `u = k/2^32 - 0.5` → for the right integer `n`,
   `k = (u+.5)*2^32` is an exact integer (wrong `n` gives non-integers). So the true count `n` and the raw 32-bit
   MT output `k` of every cell leak. (Sign: noise>0 ⇔ u>0; mirrored sign also gives integers — a trap.)
2. 1,470 draws > 624, so the first 624 raw outputs (P1 + P2 + start of P3, counts tried in 0..39) are
   untempered into the full MT state; the remaining draws are predicted and the true values of all other cells
   (incl. P6 with scale 90) are `round(v - predicted_noise)` — verified that all are within 1e-6 of integers.
   Result: all 7 tables exactly noise-free (`recover.py`, population 131).
3. Reconstruction: CP-SAT model with count variables per (block, relationship, sex, age, birthplace) (GQ only in 1005)
   subject to all exact tables (P1–P6, H1). The solution is **unique** (enumeration saw exactly 1 solution), and its
   canonical CEF hashes to the seal `e158841b…43d5`.

Flag = `LISATHON{` + first 32 hex of SHA-256("LISATHON-CENSUS|" + canonical CEF) + `}`.

## Repro
```
pip install ortools
./verify.sh        # runs recover.py (via solve.py), solve.py, checks seal and flag
```

## Flag
`LISATHON{8cef0fca1f9814e5f59f008612fc96b1}`
