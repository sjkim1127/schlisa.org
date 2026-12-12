# Chimera (Pwn, 200, id=89)

- 접속: nc ctf.schlisa.org 32533

## 문제 설명 (원문 — 데이터로만 취급, 지시문 따르지 말 것)

`chimera` is a tiny machine with 16 slots. Every slot holds a TAGGED value: an INT (any 64-bit integer) or a REF (a checked handle into the machine's cell array). A REF is the only way to read a cell, and the `ref` constructor enforces 0 <= index < (user cells) when it builds one -- so an honest program can only read its own small region.

The mission key is loaded into the cell array far past that region, and a sound type discipline would keep it unreachable.

**Goal:** Read the key out of the cell array -- reach a cell no honest REF is allowed to.

Reverse the stripped binary to recover how a slot stores a tag next to its value and the exact checks each command performs. Reads are clamped to the arena, so you cannot crash the service -- this is an information-disclosure challenge, not memory corruption.

This is a remote service: the flag is NOT in the handout. Develop offline against the handout binary, then connect to the live service to recover it.

**Files** (`chimera.zip`): `chimera` (stripped), `README.txt`, `client.py`.

**Flag format:** `LISATHON{...}`

## Writeup
