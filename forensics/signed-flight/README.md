# Signed Flight

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

# Writeup

**Flag (stage 3): `LISATHON{06dc7f67be73b2721c48}`**

Repro: `pip install dilithium-py matplotlib && ./verify.sh` (runs `solve.py --plot`, writes `out/path.png`, `out/epoch2.pub`).
Helper modules: `parse.py` (tlog framing), `crc.py` (MAVLink CRC), `pqc.py` (custom message decoders).

## Log format
`.tlog` = repeated `[8-byte BE µs timestamp][MAVLink 2 frame]` (0xFD, len, incompat, compat, seq, sysid, compid, msgid[3], payload, CRC16; no signing).
MAVLink 2 strips trailing zero bytes of payloads, so payloads must be zero-padded before decoding. Custom messages (50000..50005) fields are reordered by element size (mavgen order).
Per-message CRC_EXTRA: 50000 (PQC_SIG_CHUNK) = 163 (found by brute force; my mavgen-style derivation did not match, the others did). With it, 158 frames have a bad CRC: 33 signature chunks and 125 sysid-1 GLOBAL_POSITION_INT frames (lat/lon garbage). Those are corrupted on air and the drone drops them. This is why NACKs ask for chunk resends.

## Stage 1
Systems in the log: GCS 255/190, drone FC 1/1, a companion 1/191, and a second drone sysid 42. Plotting lon/lat of GLOBAL_POSITION_INT for sysid 1 (CRC-valid only) spells `LISATHON{TW0_DR0N3S_0N3_SKY}` (the text is read by eye from `out/path.png`; the glyph "0" vs "O" is not certain). Sysid 42 draws `D3COY_TR4CK D3COY_TR4CK` and also emits a STATUSTEXT decoy flag. It is a decoy and was ignored.

## Stage 2
Two emergency key updates (sig_id 27019 at t+598 s, and 59863 at t+603 s), both epoch 2, revoke 1. Blob = pub || cert || proof. Verified with ML-DSA-65 (dilithium-py, ctx strings from the notes):
- 27019: proof OK (self-signed by its own key) but **cert NOT valid under root.pub** -> attacker key.
- 59863: cert OK and proof OK -> genuine epoch-2 key (`out/epoch2.pub`, sha256 `4fd0a642e31cd6fd374516fd82209ea52addc40f24038c8c227c8c0a5ec2feb2`). Checkpoint: `LISATHON{4fd0a642e31cd6fd374516fd82209ea52addc40f24038c8c227c8c0a5ec2feb2}` (hash of the key is my own choice, the exact checkpoint format is not specified in the files).

## Stage 3
Each command is reassembled from its PQC_CMD_ENVELOPE plus the CRC-valid chunks (the first valid copy of each index until the next envelope with the same sig_id); completion time = arrival of the last needed chunk. Then the 5 checks from the notes are run in order on the signed string `command|sequence|nonce_hex|timestamp_ms|key_epoch` (command includes its `#xx` tag). The key set evolves: epoch 1 revoked, epoch 2 installed only when the genuine update completes (t=1797059610.1).

| command | result |
|---|---|
| ARM#06, TAKEOFF#dc, GOTO_WP1#7f, GOTO_WP2#67, GOTO_WP3#be, HOLD#73 (ep 1) | accepted |
| TAKEOFF#dc (resend) | seq replay |
| DROP_KIT#b0, LAND#a0 (ep 1) | bad signature (forged) |
| SET_SPEED#a5 | nonce reuse (same nonce as GOTO_WP3#be, 7 s earlier, within 10 s) |
| GOTO_WP3#9a | never completed (chunk 9 always lost) |
| GOTO_DROP#1d (ep 2, t=607 s) | epoch 2 not yet installed on a correct drone (it was only valid under the decoy key) |
| GOTO_DROP#b2, DROP_KIT#72, RTL#1c, LAND#48 (ep 2) | accepted |
| DROP_KIT#49, RTL#dd (ep 2) | bad signature |
| DROP_KIT#84 (ep 1, after revocation), GOTO_WP9#24 (ep 1) | epoch revoked |
| late replays of GOTO_WP2#67 and DROP_KIT#72 | revoked epoch / timestamp window |

Accepted in order: `06 dc 7f 67 be 73 b2 72 1c 48` -> **`LISATHON{06dc7f67be73b2721c48}`**.
