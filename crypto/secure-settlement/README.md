# Secure Settlement

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

# Writeup

**Flag:** `LISATHON{whitebox_7f3a9c2e_a91_f4}`  (key `244a6c837265e9e8f19465230915df5d`)

## White-box structure (from `settlement_encrypt_block` decompile)
Tables in `libwbaes.so` (file offset == vaddr):
- `0x28000` 16x256 B input byte encodings, `0x23000` 16x256 u32: round 1 (T-box+MixColumns), XOR-accumulated into 4 column words (ShiftRows folded in the index).
- `0x3000` 8 rounds x 16 tables x256 u32 (rounds 2..9): each column = XOR of 4 byte->u32 tables.
- `0x2000` 16x256 B final tables (round 10, SubBytes+ShiftRows+ARK10, output is plain AES ciphertext).
Between rounds the state is encoded byte-wise (bytes of each word are affinely related to each other), so the
state is a byte array whose bytes can be tampered with independently - and nothing checks integrity.
Reimplemented in Python; matches the 3 public vectors.

## Weakness
No fault/integrity protection and byte-wise encodings => differential fault analysis (Piret-Quisquater) works
directly on the tables: replace one (encoded) state byte before round 9 -> after round-9 MixColumns one column
differs as MC-column(row)*f, ciphertext differs in 4 bytes. For each of 4 ciphertext bytes, the key bytes k10
must satisfy Sinv[c^k]^Sinv[c'^k] = MC[j][row]*f for a common f. Intersecting candidates over a few faults
(6 plaintexts x 16 positions x 4 values) gives a unique round-10 key; inverting the key schedule gives the AES key.

## Repro
`./verify.sh` (pure python3, ~15 s, no binary execution needed): recovers key, checks public_vectors.json,
decrypts settlement.enc (IV||AES-128-CBC PKCS#7) -> JSON with `audit_note`.
