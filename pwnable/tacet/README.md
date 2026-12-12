# Tacet (Pwn, id=88)

- 결과: **solved** — `LISATHON{n0_0utput_0nly_wh3th3r_1t_h4lts_w31rd_m4ch1n3}`
- 핵심: SUBLEQ 한 명령의 `<=0` 분기를 이용해 `key[1024+k] <= guess` 오라클을 만들고,
  HALT/TIMEOUT 1비트로 바이트를 이진 탐색.

## 머신

- 메모리: 4096개의 signed 64-bit 셀. 초기 이미지(≤1024셀) + 키(1024부터, ASCII 1바이트/셀).
- 명령 하나: `mem[B] -= mem[A]; if (mem[B] <= 0) goto C else pc += 3`.
- pc가 [0,4093]을 벗어나거나 A/B가 [0,4096) 밖이면 HALT. 100000스텝 초과는 TIMEOUT.
- 프로토콜: `IMG <W> v0 ... v(W-1)` → `HALT`/`TIMEOUT`. 한 연결에서 여러 번 질의 가능.

## 오라클

이미지를 다음 9셀로 구성한다(키 셀은 건드리지 않음):

| cell | 값 | 의미 |
|---|---|---|
| 0 | 8 | A = guess 셀 |
| 1 | 1024+k | B = 키 셀 |
| 2 | -1 | C = -1 (범위 밖 → HALT) |
| 3 | 8 | A (루프용) |
| 4 | 8 | B (루프용) |
| 5 | 3 | C = 3 (자기 자신 → 무한 루프) |
| 6,7 | 0 | 미사용 |
| 8 | guess | 비교값 |

첫 명령에서 `mem[1024+k] -= guess`:
- `key <= guess` → 결과 ≤ 0 → C=-1 → **HALT**
- `key > guess` → pc=3 → `mem[8]-=mem[8]` (0) → C=3 → 영원히 반복 → **TIMEOUT**

따라서 `oracle(k, g) = (key[1024+k] <= g)`. `g=0` 으로 키가 끝났는지(0셀) 확인하고,
1..255 범위를 이진 탐색하면 바이트를 8회 이하 질의로 복원한다. 키 전체는 ~50바이트.

## 재현

```bash
./verify.sh                  # docker --network none, 로컬 FLAG env 복원
python3 solve.py 127.0.0.1 9189   # 팀 셸 내부 라이브 서비스
```

실행 결과 `KEY: LISATHON{n0_0utput_0nly_wh3th3r_1t_h4lts_w31rd_m4ch1n3}`.

## 메모

- 키 셀은 질의마다 새로 로드되므로 첫 명령에서 키를 파괴해도 다음 질의에 영향이 없다.
- A/B 주소를 키 셀(1024+k)로 직접 쓰는 것이 핵심. C=-1(음수 주소)은 즉시 HALT.
- 0셀은 `key<=0` 이 참이 되어 HALT → 키 끝(문자열 종료) 판별에 사용.
