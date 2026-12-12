# CAN You Keep a Secret

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

### 풀이
- **원인(Q1)**: 0x3A0 BCM_Unlock 프레임은 전부 CRC-8(0x1D, init FF, xorout FF) 유효. 정상 BCM 구간(0~0.3s)은 3A0/3A1 쌍으로 카운터가 0..C 증가. 이후 0.81s/1.31s/1.81s 의 3A0 (카운터 0,1,2, 3A1 상태 프레임 없음, 500ms 간격)은 앞 프레임의 **재전송(replay)** — 게이트웨이는 CRC만 검사하므로 통과 → 자동 unlock.
- **UDS(Q2/Q3)**: 레벨1 SecurityAccess: seed 0x12345678 → key 0x91A06110. 레벨0x11 seed 0x9E3D71C4 는 캡처되었으나 key 전송 프레임은 rx overrun 으로 누락. `key = rol32(seed ^ C, r)` 에서 레벨1 쌍으로 모든 r(0..31)에 대해 C 를 구하고 레벨0x11 key 를 계산 → 각 후보로 F190 응답(ISO-TP FF+CF 6개 재조립, 길이 0x2A, 데이터 39B)을 `SHA-256(key_be32||block_be32)` 스트림으로 XOR 복호. 출력이 전부 printable 인 후보는 r=3, C=0x5A5A 하나뿐(key=0xF1E95CF4).
- 재현: `python3 solve.py` / `./verify.sh`

**Flag**: `LISATHON{1s0tp_r34ss3mbly_uds_s33d_k3y}`
