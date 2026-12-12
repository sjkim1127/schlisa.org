# Scope Creep (Web, 350)
## Writeup
- 서비스: 버그바운티 트리아지 포털. 공개된 스코프는 `/api/` 와 **내 세션의 46비트 바우처**뿐이고, 스캐너/디렉터리 탐색/인젝션/쓰기 메서드/타 세션은 격리된 샌드박스로 보내져 의미 없는 값이 나온다. `GET /api/session` → `POST /api/probe {session,index}` 로 비트를 하나씩 읽고(세션당 27초에 1회), 46라운드 이후 `POST /api/unlock {session,voucher}` 로 정산한다.
- 핵심: 취약점 탐색이 아니라 **스코프 준수**가 풀이다. 소요 시간(46×27초 ≈ 21분)이 비용이고, 범위를 벗어난 요청은 오히려 값을 무효화한다.
- 풀이: 제공된 클라이언트로 index 0..45 를 순서대로 probe 하여 `voucher |= bit << index` 로 조립(그 값 = 32569643814891), 라운드 47 에서 unlock → `paid: true`, `payout` 에 플래그.
- 주의: 제공 클라이언트는 unlock 이 "라운드 간격" 오류(`one round per interval`)를 받으면 재시도 없이 종료한다. 이 경우 로그의 비트로 값을 복원해 27초 뒤 수동으로 unlock 한다(이번에 그렇게 했다).
- 재현: `python3 solve.py http://HOST:PORT`.
