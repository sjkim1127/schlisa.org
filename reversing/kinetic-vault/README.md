# kinetic-vault

- 분야: reversing
- 상태: todo

## 관찰

## 시도

## 결론

## 해결 (Writeup)

답: `PRISM-ORBIT-GLIDE` (릴 순서). 플래그는 `flag.txt` 참고 (`LISATHON{m0t10n_...}`).

1. **플레이어 버그 2개** (`viewer.html`) — 둘 다 고치면 릴 3개 모두 CRC OK.
   - 프레임 슬롯 조회가 Feistel 맵이어야 하는데 데이터는 그 **역맵** 순서로 저장돼 있음.
   - 행 회전 방향이 반대. 복원식 `unrot[x] = xored[(x + r) % rowBytes]`.
   - 헤더는 24 fps 인데 플레이어가 4 fps 로 제한되어 있었음(시간 신호가 안 보이는 원인 중 하나).
2. **단어 읽기**: 모든 프레임이 독립 난수 노이즈처럼 보이지만, 프레임 `t` 와 `t+32` 가 단어 픽셀에서만 일치한다.
   두 프레임을 곱하고 약하게 블러하면 단어가 나타나며 화면을 따라 이동한다(`an9.py` 가 lag-32 몽타주를 렌더).
3. **복호**: PBKDF2-HMAC-SHA256(200000회, 파일의 salt) → 32바이트 키, `SHA256(key || u32le(ctr))` 키스트림 XOR.

재현: `python3 solve.py` (복호), `./verify.sh`, 릴 복원은 `fix.py`, 단어 몽타주는 `an9.py`.
참고: `vault.enc` 의 `verify_sha256_16` 은 무엇을 해시하는지 재현하지 못함(검사에 미사용, 평문이 플래그 형식이므로 passphrase 는 맞음).
