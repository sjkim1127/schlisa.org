# CANDrive

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

## 오프라인 분석 도구 (웹 셸에서 실행; 2026-12-12 14:57 작성, 실서버 미실행)
`.trc` 녹화는 웹 셸의 `~/reference/` 에만 있어 로컬에서 실제 데이터 분석은 못 했다. 대신 다음 두 스크립트를 합성 데이터로 검증해 두었다.
- `analyze_trc.py`: `python3 analyze_trc.py ~/reference/*.trc` — idle 과 나머지 녹화(acceleration/forward/left_turn/right_turn/braking)를 대조해 **값이 달라지는 (CAN ID, 바이트 위치)** 와 범위, 각 ID 의 전송 주기를 출력. PCAN-View v1.1/v2.x 형식 모두 파싱, 표준 라이브러리만 사용.
- `drive.py`: 찾은 ID/바이트를 `SIGNALS`/`PLAN` 에 채워 `python3 drive.py` — can0 에 **연속 스트리밍**(단일 프레임은 유지되지 않음). 주기는 analyze 결과로 맞춘다.
- 풀이 절차(권장): ① analyze 로 throttle/brake/steer 필드 식별 → ② `cansend` 로 짧게 단독 검증 → ③ drive.py 로 START→CP1→CP2→CP3→DEST 순서 주행(이탈/충돌 시 마지막 체크포인트 리스폰).
