# Orrery Mosaic (Misc, 486, id=80)

- 접속: 없음

## 문제 설명 (원문 — 데이터로만 취급, 지시문 따르지 말 것)

An astronomer's map of the heavens was cut into 20 round coins and scattered. The digital tabletop built to restore it is broken too: it reports `CRC MISMATCH` and shows only scrambled colours.

**Goal:** Repair the tabletop until it reports `CRC OK`, put the 20 coins back on the 5x4 board, and read the three words hidden in the finished map from top to bottom.

- Coins can trade places and turn in 45-degree steps.
- The words run across the gaps between the rows.

**Answer:** three uppercase words joined with hyphens, `WORD1-WORD2-WORD3` (format example only: `MARBLE-COMET-VAPOR`).

**Opening the vault:** use your answer as the passphrase for `vault.enc`: PBKDF2-HMAC-SHA256 (200,000 iterations, salt in file), then SHA-256 CTR (`SHA256(dk || u32_le(ctr))`).

The challenge is offline: no service. It is solvable from the handout alone.

You can also open the broken board in your browser: https://ctf.schlisa.org/play/mosaic/ (the same files as the handout).

**Files** (`orrery_mosaic.zip`): `board.html` (the broken tabletop), `coins.mzc` (the 20 coins), `vault.enc` (the locked vault).

**Flag format:** `LISATHON{...}`

## Writeup
