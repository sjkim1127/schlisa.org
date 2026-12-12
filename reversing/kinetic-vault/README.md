# kinetic-vault

- 분야: reversing / 상태: solved

## Writeup
**뷰어 버그 3개** (`viewer.html`):
1. 프레임 슬롯 매핑: `slot = feistelMap(f)` 가 아니라 **역함수** (`inv[f]`) 여야 함.
2. 행 회전 방향: `unrot[(x+r)%rb] = xored[x]` 가 아니라 `unrot[x] = xored[(x+r)%rb]`.
3. 재생 FPS: `Math.min(4, hdrFps)` 때문에 4fps 로 깎임 (→ 24).
(두 개를 고치면 3개 릴 모두 CRC OK. `solve.py` 는 Python 포팅 + 수정본.)

**단어 복원**: 프레임은 순수 노이즈처럼 보이지만 단어 영역은 프레임 f 와 f+32 가 같은 비트일 확률이 높다
(영역 평균 0.66 vs 0.5). 4프레임 단위로 일치도 맵을 만들면 글자가 가로로 이동하며 나타난다
(전체 평균은 번져서 안 보임). `words.py` → 릴1 PRISM, 릴2 ORBIT, 릴3 GLIDE.

**금고**: 패스프레이즈 `PRISM-ORBIT-GLIDE` → PBKDF2-SHA256(200000, salt) → SHA256(dk||u32le(ctr)) CTR XOR (`decrypt.py`).

플래그: `LISATHON{m0t10n_0nly_k1n3t1c_g3st4lt}`
