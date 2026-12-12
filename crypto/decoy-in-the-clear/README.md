# Decoy In The Clear

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.
# Decoy In The Clear — Writeup

**Principle**: AES-CTR keystream reuse. The "wrapped_flag" (nonce ...01) decrypts to a decoy flag
(`LISATHON{ctr_keystream_looked_clean_so_i_stopped_7b3f}`). The "telemetry" artifact (labelled
"keystream exhausted", nonce `...beef` is a lie) was in fact encrypted with the *same* keystream:
c1⊕c2 starts with 9 zero bytes (both start with `LISATHON{`), i.e. same keystream.

**Steps**
1. Decrypt wrapped_flag with key + nonce 1 → decoy; recover keystream = c1 ⊕ p1 (or AES-CTR of zeros).
2. XOR telemetry ciphertext with that keystream → real flag.

Repro: `python3 solve.py` / `./verify.sh`

**Flag**: `LISATHON{reused_keystream_xors_out_read_the_other_frame_c92a}`
