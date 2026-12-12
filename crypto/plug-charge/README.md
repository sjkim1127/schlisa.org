# Plug & Charge (crypto, 298)

## Writeup
**Weakness:** CPO-LEGACY-01 signs with short nonces: every `k` in its 24 signatures is < 2^224 (top 32 bits zero; observed 217–224 bit). No repeated `r`. The HSM operator (CPO-HSM-02) is unaffected and irrelevant.

**Recovery:** For each sig, `k_i = s_i^-1 (h_i + r_i d) mod n = u_i + t_i d`, with `k_i` small. This is a Hidden Number Problem. Build the lattice (n·I, rows of t_i and u_i - B/2, embedding column) and run LLL+BKZ (fpylll). With a bound of 2^234 on `k` the short vector yields `d`; checked `d*G == pubkey` for CPO-LEGACY-01.
(`d = 35817823013822309544514833275847877358363619715703019516899814365508571693131`)

**Forgery:** Sign the canonical message (`v2g.auth.v1\niss=CPO-LEGACY-01\nevse=...\nemaid=FLEET-ROOT\nkwh=..\nexp=..\nsid=..`) with ECDSA/SHA-256 and a random nonce; verified locally against the public key. Token in `token.json`.

**Live:** the server prints two lines (banner + "Win: ..." description) *before* reading the token; the reply to the token is the third line. Sending the token returned the flag.

Files: `common.py` (P-256/ECDSA), `hnp.py` (lattice), `solve.py` (recover + sign), `verify.sh`, `live.py`.

Flag: `LISATHON{v2g_n0nce_t00_sh0rt_hnp_lll_k3y_r3c0v3ry}`
