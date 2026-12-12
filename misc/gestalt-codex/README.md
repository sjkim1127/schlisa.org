# Gestalt Codex

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

### Writeup
Key: `PRISM-UMBRA-GLYPH-CREST-4729-VAPOR` (HMAC-SHA256 tag of vault.enc verifies, so the key is confirmed).

1. Plate 1 — wavy lines with the word in a phase-shifted region: **PRISM** (readable directly).
2. Plate 2 — wire permutation. Detected each crossing (dark pixels at the mid-y between adjacent rows, sorted by x), applied the swaps; wires 1..5 (rows 2,4,6,8,10) end at U,M,B,R,A → **UMBRA**.
3. Plate 3 — anamorphic text (stretched + rotated ~16–26°). Rotating the image by ~16–26° gives **GLYPH**.
4. Plate 4 — random-dot-kinematogram-style texture of corner glyphs; the word region is filled with +/× glyphs. Marked glyphs whose bbox centre is dark (crosses), Gaussian-blurred the map → **CREST**.
5. Plate 5 — panels: I: YES = both red dots outside the blob → 4. II: cube nets, YES = the two dotted faces are opposite after folding (checked by a rolling-die simulation; validated on all examples) → 7. III: three-bar Penrose triangle, YES = cyclic over/under (impossible triangle) → 2. IV: voxel stacks, YES = 8 cubes (heightmap fit of examples: all 8; NO: 7/9/…) → 9. Digits **4729**.
6. Plate 6 — shadow-offset text: **VAPOR**.

Repro: `./verify.sh` (runs `solve.py`, PBKDF2 200k + SHA256-CTR decrypt).

Flag: `LISATHON{hum4n_g3st4lt_b34ts_s1l1c0n_3y3s}`
