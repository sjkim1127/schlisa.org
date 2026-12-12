# Ghost Speed (Forensic/Automotive, ~180)

## 원리
`protocol.md` 에 정의된 가상 CAN 프로토콜. 0x180 프레임은 SUM/XOR 두 응용 체크섬과
0~15 순환 카운터(B4)를 가진다. 수신기 상태 머신:
- 체크섬 불일치 → 손상 프레임, 무시(last 불변)
- 체크섬 일치 + B4 == expected(last+1 mod 16) → 정상 수락, last 갱신
- 체크섬 일치 + B4 != expected → **재전송(replay)**, last 불변, 플래그 증거로 수집

## 풀이
1. 첫 줄은 신뢰된 정상 프레임(last=14 초기화, 카운터도 실제로 0E=14로 교차 검증됨).
2. 0x100/0x321 배경 트래픽 제외, 이후 0x180 프레임만 상태 머신대로 순차 처리.
3. 재전송으로 분류된 프레임 9개를 파일 순서대로 `timestamp|180|PAYLOAD\n` 형식으로 생성.
4. 이어붙인 바이트열 SHA-256 → 앞 24자 hex → `LISATHON{ghost_speed_<digest24>}`.

재현: `python3 -I solve.py`, 검증: `./verify.sh`
