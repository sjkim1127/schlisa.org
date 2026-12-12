# Patience (Misc, 300)
## Writeup
- 핵심: 배너는 PIN 100만 개를 전부 브루트포스하라고 권하지만(미끼), 핸드아웃 프로토콜에 PIN 이 세션 seed 에서 결정적으로 유도된다고 명시돼 있다.
  `pin = int.from_bytes(sha256(bytes.fromhex(seed) + b"ADAPT-UNLOCK-v1"), "big") % 1000000` (6자리 0 패딩).
- 풀이: 접속 → `session_seed`, `pow_bits=20`, `pow_prefix` 수신 → pin 계산 → `sha256(pow_prefix + nonce)` 상위 20비트가 0 인 nonce 를 찾음(약 120만 회, 1초) → `<nonce> <pin>` 한 줄을 한 번만 전송 → `OK LISATHON{...}`.
- 재현: `python3 solve.py` (연결 1회, 제출 1회).
