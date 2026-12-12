# Honest Oracle (Misc, 400)
## Writeup
- 핵심: 첫 줄이 정확히 `HELLO ADAPT/3 realm=production` 이어야 production realm 이 된다. 그 외에는 demo realm 으로 가서 형식만 맞는 가짜 플래그를 받는다(미끼).
- 풀이: 핸드셰이크 → `realm=production` 확인 → `seed` 수신 → `code = sha256(bytes.fromhex(seed) + b"PROD").hexdigest()[:8]` → `UNLOCK <code>` → `GET flag`.
- 재현: `python3 solve.py` (연결 1회).
