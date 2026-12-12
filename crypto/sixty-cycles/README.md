# sixty-cycles

- 분야: crypto / 상태: solved

## Writeup

**핵심**: "전력선 물리 엔트로피"로 만든 장치 키는 실제로는 *설치 지역 계통 주파수*의 60사이클 구간 평균값 64개일 뿐이다.
`charger.conf` 의 `ntp=uk.pool.ntp.org` 로 장치가 영국(50Hz) 계통에 설치됐음을 알 수 있고,
영국 NESO 의 1초 해상도 Historic Frequency Data(무료·공개)로 first-boot 캡처를 재구성할 수 있다.

### 역공학 (`se22-vault`, kuna)
- `open <zc_capture> <vault>`: 캡처는 u32 타임스탬프(µs) 나열. 60사이클(= `mains_hz`) 마다
  `reading = 60e8 / Δt` (0.01Hz 단위 정수)를 계산해 64개를 모은다. 동일값 9연속이면 health 실패.
- 키 유도: `pool=SHA256("SE22/zc-pool/v2")`; i=0..63 `pool=SHA256(pool||u16le(reading_i)||u8(i))`;
  `dk=SHA256(pool||u32le(created)||"dk")`; `enc=SHA256(dk||"enc")`, `mac=SHA256(dk||"mac")`.
- vault: `"ZCV2"|created|cycles|0x40|len|nonce12|ct|HMAC-SHA256(mac, 앞부분)`, 암호는 ChaCha20(카운터1).

### 공격
- boot.log: harvest 16:59:13 ~ 17:00:30, 76.91s (= 64 × 60사이클 / ≈49.95Hz 와 일치).
- NESO `fnew-2026-11.csv` 의 2026-11-16 16:58–17:02 구간(`neso_excerpt_2026-11-16.csv`)을 선형보간,
  사이클 단위로 적분해 시작시각을 스캔(5ms 간격) → 시작 16:59:13.040 에서 총 76.910s 가 되고
  floor 경계 모호값(소수부 ≤0.12)을 분기하면 HMAC 이 일치. MAC 이 오라클이라 오탐 없음.

### 재현
`./verify.sh` (약 1분)

플래그: `LISATHON{s1xty_cycl3s_0n_a_f1fty_h3rtz_gr1d_1s_publ1c_3ntr0py}`
