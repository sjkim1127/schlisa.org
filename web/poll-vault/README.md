# Poll Vault

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

## Writeup

**Flaw**: `device_code` is a time-based UUIDv1 (ms-resolution clock, fixed clock_seq `0x10c2`, node `118f588ea854`), so it is predictable. The ops bot creates its device authorization on a fixed 10 s cadence at exact wall-clock seconds (ts = whole second) and approves itself after a short delay. `/device/token` has no binding between requester and device_code and no rate limit/slow_down, so anyone who can compute the bot's device_code gets the admin token once the bot approves. Unknown codes return `invalid_device_code`, known-but-old ones `expired_token` (300 s lifetime), which is an oracle.

**Steps**
1. `POST /device/code` once to learn clock_seq/node and the UUIDv1 layout (timestamp = 100 ns ticks since 1582-10-15).
2. Forge UUIDv1 with ts = N*10 s (offset 0x01b21dd213814000, same clock_seq/node) for recent whole 10 s boundaries (older than ~30 s so the bot has already approved).
3. `POST /device/token` with the forged device_code -> `access_token` (admin). Probing a sweep of the last 300 s showed every boundary returned a token (older than 300 s -> `expired_token`).
4. `GET /admin/vault` with `Authorization: Bearer <token>` -> flag.

Reproduce: `./verify.sh` (≈6 requests). Flag: `LISATHON{uuidv1_d3v1c3_c0d3_pr3d1ct10n}`
