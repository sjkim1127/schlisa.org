# SCH_Car Infotainment (Reverse, 100)

## 원리
`navigation()` 의 `char destination[32]` 를 `scanf("%s", destination)` 로 읽는데 길이 제한이
없다. `checksec` 결과 No PIE / No canary (NX, SHSTK, IBT 는 켜져 있지만 테스트 환경에서는
스택 복귀주소 덮어쓰기를 막지 못했다). 소스에 있는 `engineer_mode()` 는 어떤 메뉴에서도
호출되지 않지만, 오버플로우로 복귀주소를 그 함수 주소로 덮으면 실행된다.

`engineer_mode()` 안의 `FAKE_FLAG`(`LISATHON{REPLACE_WITH_REAL_FLAG}`)는 소스에 그대로
보이는 더미이고, 배포된 바이너리에는 그 부분만 실제 플래그로 바뀌어 있다 (문제 설명:
"첨부 소스는 flag 출력부만 교체한 원본").

## 풀이
1. `kuna disassemble SCH_Car navigation` → `SUB RSP,0x20`, 버퍼가 `RBP-0x20`.
   버퍼~saved RBP 0x20바이트 + saved RBP 8바이트 = 40바이트 뒤가 복귀주소.
2. 정적 심볼에서 `engineer_mode` 주소 확인: `0x4011b6` (No PIE 라 고정 주소).
3. payload = `b"A"*40 + 0x4011b6(리틀엔디언 8바이트)`, 메뉴 `0`(네비게이션) 선택 후 입력.
4. 복귀 시 `engineer_mode()` 로 점프 → 콘솔에 실제 플래그 출력.

바이너리는 로컬(Mac)이 아니라 Azure VM(Linux, `./ctf vm ssh`)에서만 실행했다 (예선 규칙:
의심 바이너리는 격리 환경에서).

재현/검증: `./verify.sh` (리포를 VM에 동기화하고 VM 안에서 `solve.py` 실행).
