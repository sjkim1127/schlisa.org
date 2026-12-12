# Residual Compass

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

### Writeup (solved)

**Principle**: linear-probe style analysis. Probe rows are ±(concept direction)+noise; targets are 2D point-clouds of letters embedded in the plane spanned by two concept directions, at a LAYER offset.

**Steps**
1. Faulty probe readings = rows with norm ≈ 520 (vs ~7–9); drop rows with norm > 100 (144 rows).
2. Direction of each concept = mean(pos) − mean(neg) of the clean probes (AXIS_X/Y/Z/LAYER, normalised).
3. Project target rows onto LAYER: three tight clusters (lowest→highest) = 3 layers (~860 points each).
4. Per layer, scatter-plot projections onto the axis pairs: layer0 (X,Y) → **LATENT**, layer1 (Y,Z) → **VECTOR**, layer2 (Z,X) → **COSINE** (slanted since directions are non-orthogonal, still readable).
5. Passphrase `LATENT-VECTOR-COSINE` → PBKDF2-HMAC-SHA256 (200k, salt) + SHA256-CTR keystream decrypts `vault.enc`.

**Repro**: `sh verify.sh` (solve.py draws out/words.png; decrypt.py decrypts). Note: the vault's verify_sha256_16 field did not match any hash I tried, but the plaintext is a well-formed readable flag, so the decrypt is correct.

**Flag**: `LISATHON{pr0b3_th3_r3s1du4l_l4t3nt_sp4c3}`
