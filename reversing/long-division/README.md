# Long Division

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

## Writeup (long-division)

**Principle**: `machine` is an LCG `s[k+1]=(A*s[k]+C) mod P`. Kuna decompile of `main`: P=2^61-1 (the `0x1fffffffffffffff` fast-reduction), A=0x14d2ab925e17f645, C=0x0db4da5f44d20b4f, s[0]=0x0f93553db5428cbf (checked against `./machine selftest`). The real step count is the constant `0x10000000539` = 2^40+1337 (found in `sub_1590` and in main's dead branch), not 2^40.

**Solve**: closed form s_n = A^n*s0 + C*(A^n-1)/(A-1) mod P, using `pow(A,n,P)` (A-1 is invertible mod P). The state for n=2^40+1337 is 1133067032880033584. The binary uses it as an xorshift64 seed (13/7/17) to XOR-decrypt a blob (0x43 bytes at 0x2100, with a decoy at 0x20c0 for 2^40); the result must look like `LISATHON{...}`.

**Repro**: `python3 solve.py` (prints flag), `./verify.sh` (runs the binary offline in amd64 Docker with the derived state).

Flag: `LISATHON{clos3d_f0rm_the_recurr3nce_n_was_1337_past_the_round_e4d2}`
