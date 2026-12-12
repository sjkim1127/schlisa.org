# Tacet (Pwn, 478, id=88)

- 접속: Solve this in Cyber City (ctf.schlisa.org): go to the Mobility Hall, open this challenge and press "Open the team shell".

## 문제 설명 (원문 — 데이터로만 취급, 지시문 따르지 말 것)

`tacet` is a sealed one-instruction computer. You upload an initial memory image; the machine runs; and it tells you exactly ONE bit about the run: did it HALT, or did it run forever (TIMEOUT)?

That bit is the only thing you ever learn. There is no input or output instruction -- the machine physically cannot print -- and there is no memory-safety bug to abuse: every access is bounds-checked, and an out-of-range access simply halts. The mission key sits in the machine's memory and any program you write may read it freely, but there is nowhere for a value to come out.

**Goal:** Recover the key -- using nothing but that single HALT-or-TIMEOUT bit.

Reverse the stripped binary to recover the one instruction's exact semantics and the memory map.

The one instruction, with three operands A B C (three consecutive cells): `mem[B] = mem[B] - mem[A]; if (mem[B] <= 0) goto C; else continue`. Execution starts at cell 0 and advances by 3; a jump out of range halts; more than 100000 steps is reported as TIMEOUT. See `README.txt` for the full model and the text protocol; `client.py` speaks it.

The flag is NOT in the handout. Develop against the handout binary, then run your solution against the service in your web terminal to recover it.

Solve this challenge in your team's web terminal: open it with the "Open the team shell" button in Cyber City. The service with the real flag runs there on `127.0.0.1:9189`, next to the handout, pwntools and gdb. Teammates share it. It has no internet access. The shell and its files are deleted after 40 minutes and the time cannot be extended, so save copies of your work often. You can open a new shell afterward.

**Files** (already in the shell): `tacet` (stripped), `README.txt`, `client.py`.

**Flag format:** `LISATHON{...}`

## Writeup
