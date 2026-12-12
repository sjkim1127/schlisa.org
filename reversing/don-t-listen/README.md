# Don't Listen

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

## Writeup

**Principle**: `ANALYST_NOTES.txt`, the "sha1" strings and the `DEBUG` path (prints an XOR-0x5c decoy flag) are all lies. `main` parses a 16-hex serial into 8 bytes (two LE u32 halves), and `sub_14c0` checks a 4-round Feistel:
`(a,b) -> (b, F(b,k) ^ a)`, `F(x,k) = rotl32(x+k,7) ^ rotr32(x^k,3)`, keys `9e3779b9 243f6a88 b7e15162 c2b2ae35` (.rodata 0x2150), and the result must equal `0xC8733EF0F7C7C213` (`-0x378cc10f08383ded`, low=a, high=b).

**Steps**
1. Invert: for k in reversed(keys): `a, b = b ^ F(a,k), a`, starting from a=low32, b=high32 of the target → serial `3fa17c04d9e2b85a`.
2. On accept, the binary seeds xorshift64 (13,7,17) with the serial's 8 bytes (LE) and XORs 68 stream bytes with the .rodata blob at 0x2100..0x2144 → flag. `solve.py` reproduces this offline.

**Repro**: `./verify.sh` (runs the real binary in Docker amd64, `--network none`).

**Flag**: `LISATHON{d0nt_tru5t_the_c0mments_1_inv3rt3d_the_feistel_myself_a1c7}`
