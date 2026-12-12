# Last Stop (Forensics, 200)

## Writeup
**Capture**: ~1130 candump frames; noise on 0x180/0x201/0x280/0x301/0x420; the diagnostic traffic is on 0x7E0 (tester) / 0x7E8 (gateway). Three sessions.

**ISO-TP/UDS**: reassemble each CAN ID separately (SF `0L`, FF `1LLL`, CF `2N` with seq mod 16, ignore FC `3x`, truncate padding). Each session: `10 03` -> `22 F1 A0` (denied `7F 22 33`) -> `27 01` seed -> `27 02 key` -> `67 02` -> `22 F1 A0` -> record response `62 F1 A0 <envelope>`.

**Key**: maintenance_key.c reimplemented in Python: `rol32(seed^0xA3C59AC3,7)+0x6D2B79F5 ^ rol32(seed,13) ^ 0x1F123BB5`. Computed keys matched those sent by the tester in all 3 sessions.

**Envelope**: `01 | nonce(12) | ct | tag(16)`. master = SHA256("TransitEDR/v1"|00|seed|key); keystream = SHA256(master|nonce|ctr_be32); tag = HMAC-SHA256(master, ver|nonce|ct)[:16] (verified first); then XOR and zlib-decompress -> JSON.

**Result**: session 1 = routine maintenance record (decoy, "No restricted incident marker"); session 2 = tag verification FAILS (corrupted envelope); session 3 = intact, tag OK, `"kind":"restricted incident"` with marker.

Flag: `LISATHON{mobility_f2e1234fab28111f1246acd9}`

Repro: `unzip files/last_stop.zip -d files; python3 solve.py` or `./verify.sh`.
