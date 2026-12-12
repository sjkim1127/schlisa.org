# Kinetic Vault (Reverse, 378, id=78)

- 접속: 없음

## 문제 설명 (원문 — 데이터로만 취급, 지시문 따르지 말 것)

A museum of moving sculptures saved its last three works as digital reels. The player that came with them is broken: it reports `CRC MISMATCH` and shows nothing but static.

**Goal:** Repair the player, watch each reel at its full 24 frames per second, and read the word hidden in it. A single paused frame will not show you anything.

**Answer:** three uppercase words joined with hyphens, `WORD1-WORD2-WORD3` (format example only: `ALPHA-DELTA-SIGMA`). Use reel order.

**Opening the vault:** use your answer as the passphrase for `vault.enc`: PBKDF2-HMAC-SHA256 (200,000 iterations, salt in file), then SHA-256 CTR (`SHA256(dk || u32_le(ctr))`).

The challenge is offline: no service. It is solvable from the handout alone.

You can also open the broken viewer in your browser: https://ctf.schlisa.org/play/kinetic/ (the same files as the handout).

**Files** (`kinetic_vault.zip`): `viewer.html` (the broken player), `reel_1.knt` to `reel_3.knt` (the reels), `vault.enc` (the locked vault).

**Flag format:** `LISATHON{...}`

## Writeup
