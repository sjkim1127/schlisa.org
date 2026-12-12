# PulseDrive

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

## 풀이

### 1. 속도 신호 식별

팀 공유 쉘(`https://ctf.schlisa.org/ctfd/shell?c=40`)에서 `can0`을 `candump -L can0 > capture.log`
로 약 140초(루프 1회분 이상, 루프 사이 ~2초 무음 1회 포함) 캡처했다.

`can_stats`로 45개 ID의 DLC/변화 바이트를 확인한 뒤, 후보 ID들을 `extract_signal`로
바이트 단위/엔디안별로 뽑아 값의 "매끈함"(프레임 간 큰 점프가 없는지)으로 1차 필터링했다.
처음엔 ID `2B0`(DLC=5)가 가장 매끈해 보였으나, 대시보드가 보여주는 실시간 `VEHICLE SPEED`
값과 `REPLAY STATUS`의 recording-time을 여러 번 동시에 읽어 직접 대조해보니 `2B0`의 어떤
바이트도 실제 속도와 상관관계가 없었다(정속 주행 중에도 값이 크게 요동침 → RPM 등 다른 신호).

대시보드 DOM(`#dash`의 `innerText`)에는 `CAN BUS MONITOR`가 최근 프레임을 원문 그대로
보여주므로, 이를 `VEHICLE SPEED` 숫자와 함께 여러 차례 동시에 읽어 (표시 속도, raw byte)
쌍을 다수 수집했다. ID `4F0`(DLC=8)의 **byte[1]** 값이 표시 속도와 거의 선형으로 비례함을
확인:

| recording t | byte[1] (hex) | 실측 속도(km/h) | byte[1]×0.5 |
|---|---|---|---|
| ~51.2 | 0x0D (13) | 7 | 6.5 |
| ~55.6/57.2 | 0x0B (11) | 5 | 5.5 |
| ~64.8 | 0x04 (4) | 2 | 2.0 |
| ~43.7 | 0x00 (0) | 0 | 0.0 |

→ **CAN ID 0x4F0, byte 1 (start-bit 8, length 8), scale 0.5, offset 0** 이 속도(km/h).
`extract_signal capture.log --id 0x4F0 --byte 1 --scale 0.5 --time recording > speed.csv`
로 전체 구간을 뽑아보면 0~33.5 km/h 범위로 대시보드 게이지(MIN0/MAX30)와 합치한다.

### 2. 제동 이벤트(사건) 구간

`speed.csv`에서 recording t<20초 구간의 최댓값과, 그 이후 처음으로 0에 도달하는 시각을 찾았다:

- 피크: **t = 8.28s, 33.5 km/h**
- 정지: **t = 13.86s, 0 km/h**

즉 이 구간이 "급감속(event start=8.28) → 정지(event end=13.86)" 구간이다.

### 3. 심박 반응 지연(lag)

제공된 `correlate --signal speed.csv --hr ~/data/heart_rate.csv --feature decel --cycle 1`
명령은 감속도(`max(0, -d(speed)/dt)`)와 심박수 사이의 지연별 피어슨 상관계수를 계산해준다.
`lag=10s`에서 상관계수가 최대(r=0.527)로 나타나, 감속 이벤트로부터 **10초 뒤** 심박수가
가장 크게 반응함을 확인했다.

### 4. 증거 제출

```
submit_flag --can-id 0x4F0 --start-bit 8 --length 8 --endian little \
            --scale 0.5 --event-start 8.28 --event-end 13.86 --lag 10
```

```
Evidence accepted.
  speed signal decoder : OK
  event + lag          : OK

  FLAG: LISATHON{puls3_dr1v3_h4rd_br4k3_h34rt_4l3rt}
```

## 참고

- 팀 공유의 1회용 라이브 쉘(40분 제한)에서 풀이했으며, `capture.log`/`speed.csv` 등은
  쉘 세션 종료와 함께 사라지는 휘발성 아티팩트라 로컬에 보존하지 않았다(재현 시 같은
  방법으로 쉘에서 재캡처하면 동일하게 식별 가능).
- CTFd 제출 1회, 정답(`status: correct`) 확인.
