# Ephemeris (Pwn, 250, id=87)

- 접속: nc ctf.schlisa.org 32531

## 문제 설명 (원문 — 데이터로만 취급, 지시문 따르지 말 것)

`ephemeris` is a ground-station telemetry store that keeps records in a custom fixed-slot slab store (its own hand-written allocator, not malloc). Each record carries a role and an integrity tag, and the console only ever hands out ordinary USER records. The mission key (the flag) is released by the `activate` command, but only for a record whose role is ADMIN and whose integrity tag is valid for that record. Every data write is checked against the record's size, so on paper the key is unreachable.

**Goal:** Get `activate` to release the key — present it with a record it accepts as a valid ADMIN record.

Reverse the stripped binary to recover the slab layout, the bounds checks, and how the integrity tag is computed from a record's fields.

This is a remote service: the flag is NOT in the handout. Develop offline against the handout binary, then connect to the live service to recover it. The console speaks a small text line protocol (alloc / set / get / free / resize / activate); see `README.txt`, and `client.py` speaks it for you.

**Files** (`ephemeris.zip`): `ephemeris` (stripped), `README.txt`, `client.py`.

**Flag format:** `LISATHON{...}`

## Writeup
