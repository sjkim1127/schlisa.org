# Ward 7 Telemetry (Forensic, 100)

## 원리
암호화 없는 레거시 의료기기 트래픽(HTTP, 9100 raw TCP)에 `flag[i/3]=` 조각 3개가 평문으로 흩어져 있다.

## 풀이
1. tshark 로 프로토콜 구성 확인: HTTP/JSON(vitals POST, pump commands GET), 포트 9100 raw TCP, DNS/NTP.
2. 평문 페이로드에서 `flag[i/3]=` 패턴 추출:
   - 1/3 : frame 149, HTTP 응답 헤더 `X-Debug-Note` → `LISATHON{pl41nt3xt_`
   - 2/3 : frame 313, pump commands 응답 JSON `remark` → `m3d1c4l_`
   - 3/3 : frame 388, 포트 9100 텍스트 `CMD|SET_ALARM_VOL|...|NOTE=` → `t3l3m3try}`
3. 번호순으로 이어 붙임.

## 미끼 (사용 안 함)
frame 569 (10.10.20.9 → :9101) 의 "MAINT-CONSOLE" 세션에 `flag[x/3]` 는 폐기된 테스트용이니 무시하고
VERIFIED-TOKEN 을 보고하라는 문구와 가짜 토큰이 있다. 문제 설명(번호 붙은 조각을 순서대로 합침)과 반대이므로 미끼로 판단.

재현: `python3 -I solve.py`, 검증: `./verify.sh`
