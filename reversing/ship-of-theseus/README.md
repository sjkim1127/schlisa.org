# ship-of-theseus

- 분야: reversing
- 상태: todo

## 관찰

## 시도

## 결론

## Writeup (solved)

**원리**: 토큰 nonce 는 TRNG 가 아니라 48비트 LCG(`x' = A·x + C mod M`) 출력이다. 연속 24개 nonce 에서
차분 t_i 의 `t_{i+1}t_{i-1} - t_i²` 들의 GCD 로 M, 이어서 A, C 를 복구한다 (A=167323731847367, C=4283002405973, M=223144446922247).
펌웨어는 "dongle OTP 4워드"를 받아 키로 MNT1CRED 블롭을 복호화한다. 이 OTP 워드는 같은 LCG 의 nonce 이며,
캡처가 counter 0x1d(29)부터이므로 LCG 를 역방향(`x = (x'-C)·A⁻¹`)으로 돌려 counter 1~4 의 nonce 4개가 OTP 임을 확인
(counter 0..N 시작 윈도우를 모두 시도 → counter 1 에서만 출력이 읽을 수 있는 평문).

**재현**: `./verify.sh` (python3 solve.py 로 OTP 계산 → Docker amd64 에서 펌웨어에 입력).
**Flag**: `LISATHON{same_vers10n_d1fferent_s0ul}`
