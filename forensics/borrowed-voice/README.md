# Borrowed Voice

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

## Writeup

### 로그 형식
`TLG1 | tick_ns=50000 | bitrate=500000 | start` + 레코드 `u16 tick | u16 id | u8 dlc | data`. tick 은 16bit free-running(50 µs)이라 래핑을 풀어야 하고, 스탬프는 프레임 **끝**이다. 모든 프레임이 counter(byte6 low nibble)/check byte(XOR) 가 맞으므로 내용으로는 구분이 안 된다.

### 핵심: 클럭 스큐 지문 (CIDS 방식)
주기 메시지는 ECU 의 수정 발진기로 보내진다. ID 별로 tick 시퀀스에 직선을 맞추면 ECU 별 스큐가 갈린다.

| ECU | ID | skew |
|---|---|---|
| A | B6, 1A4, 2B4 | -63 ppm |
| B | C4, 1D0, 2F2 | -48 ppm |
| C | 33C, 3E1, 412 | +17 ppm |
| D | 35A, 4F0 | -22 ppm |
| 텔레매틱스 | 7A1 | **+158 ppm** |

- 지터(±1.3 tick)가 있고, 버스가 바쁠 때(앞 프레임 직후 시작 = `gap`<150µs, bit-stuffing 까지 계산한 프레임 길이로 판정) 프레임이 뒤로 밀리므로 "free" 프레임만으로 baseline 직선을 강건하게 맞춘다.
- 1D0, 2B4, 33C 의 잔차를 보면 **톱니 모양 램프**가 보인다: 소유 ECU 와 같은 위상에서 시작해 프레임당 `(158 - skew_owner)ppm × 주기` (1D0 0.082, 2B4 0.221, 33C 0.282 tick/프레임) 로 위상이 밀리다가 counter 0 에서 소유 ECU 위상으로 복귀(잔차 급락). 램프 기울기가 정확히 `텔레매틱스 스큐 − 소유 ECU 스큐` 와 일치 → 7A1 을 보내는 텔레매틱스가 남의 ID 를 흉내낸 것 ("borrowed voice"). 다른 ID 의 짧은 램프는 이 위조 프레임이 지나가며 만든 arbitration 지연(빨간 점)일 뿐 free 프레임 잔차는 0.
- 위조 구간은 항상 counter 사이클(16프레임) 단위로 시작/끝난다(게이트웨이가 한 사이클 단위로만 검사해 못 잡음). 끝은 `counter==0 && 잔차 급락`, 시작은 counter==0 후보 중 `r = slope*(k-k0)` (r(k0)=0) 모델 SSE 최소인 곳. 시작이 이미 진행 중인 33C 구간(캡처 시작)은 0번 프레임부터.
- 미끼: 33C/3E1/412 의 `dt=6490` 위상 점프 + counter 리셋은 ECU 재시작(정상). 3E1/412 에는 위조 램프 없음. 매칭 필터로 나머지 ID 전체를 훑어도 위조 구간 없음.
- 검증: 각 구간 시작 후보에서 최적 오프셋 c≈0 (다른 후보는 ±1.3~4), 구간 길이가 모두 16 배수, 램프 기울기가 스큐 차와 일치, 구간 밖 free 프레임 |잔차|>2 없음.

위조 구간: 1D0 7개, 2B4 6개, 33C 5개 → 총 2952 프레임 (프레임 인덱스는 `python3 solve.py` stderr 참조).

### 재현
```
python3 solve.py            # sha256 출력 (8ca77818cde7f23c710f204b90bf9a2f8f4a63ed2c517d6240a2c2aef4d62805)
./verify.sh                 # unseal.py 로 플래그 확인 + flag.txt 기록
```
(`ID#DATA` 대문자 hex, 캡처 순서, 개행 연결/끝 개행 없음 → SHA-256 → `files/unseal.py`)

### Flag
`LISATHON{n0_tw0_cryst4ls_t1ck_th3_s4m3}`
