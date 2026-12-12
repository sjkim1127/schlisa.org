# Nonce Sense

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

## Writeup

**Principle.** ECDSA nonces k < 2^128 (secp256k1 n ≈ 2^256). From s = k⁻¹(z + r·d) mod n:
k_i = t_i·d + a_i (mod n), with t_i = r_i/s_i, a_i = z_i/s_i, and k_i small → Hidden Number Problem.
6 signatures leak ~6·128 bits > 256 bits of d, so the lattice is determined.

**Steps.** Centre the nonces (k_i − 2^127 ∈ ±2^127). Build the embedding lattice (scaled by n so all
coordinates are ≈ n·B/2): rows `n²·e_i`, `(n·t_1..n·t_6, B, 0)`, `(n·a'_1..n·a'_6, 0, n·B/2)` with
a'_i = a_i − B/2. LLL (fpylll) yields a short vector with last coordinate ±n·B/2 and
d·B in the (m+1)-th coordinate → d = 0x6dbca290a9eab7061f00bca0042db9232c61275c9e6b6cf8950e87d7f5606616.
Check d·G == pub; decrypt vault.enc (key = sha256(d_be32), keystream sha256(key‖u32le(ctr)), integrity
tag sha256(key‖pt) prefix matches `verify`).

**Repro.** `./verify.sh` (runs solve.py, needs fpylll).

**Flag.** `LISATHON{h1dd3n_number_problem_lattice_r3duc3d_the_biased_nonces_7c4a}`
