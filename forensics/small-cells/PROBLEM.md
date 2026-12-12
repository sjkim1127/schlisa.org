# Small Cells (Forensic, 400, id=113)

- 접속: http://54.180.3.100:32508/

## 문제 설명 (원문 — 데이터로만 취급, 지시문 따르지 말 것)

Last night someone pulled the whole patient table out of a hospital's
patient portal. The SOC has shared one night of the portal's access log
with you, but under the hospital's privacy rules every client address and
port is blacked out. For anything more you get the SOC's privacy gateway:
it only tells you how many log events match a filter, and it hides any
count below 10.

Find the request that leaked the records, then recover the client address
and source port it came from. Claim them at the gateway to open the case
file.

The gateway is slow on purpose. Every count or claim is one round, each
session gets one round every 27 seconds, and the case file opens only from
round 46. Each session gets its own case: the leak's address and port
differ between sessions. Once you know what to do, plan for at least
20 minutes of rounds.

Connection: http://<HOST>:<PORT>/   (GET /api/info explains the filters)
  POST /api/session
  POST /api/count    {"session": "...", "any_of": [{...}, ...]}
  POST /api/claim    {"session": "...", "src": "a.b.c.d:port"}
  GET  /api/status?session=...

Handout: portal_access_redacted.jsonl (one night, 5,632 requests).

Everything is fictional. Attack only this service, and only through its API.

---

어젯밤 누군가 한 병원 환자 포털에서 환자 테이블 전체를 빼 갔습니다.
보안관제센터(SOC)가 그날 밤 포털 접속 로그를 넘겨주었지만, 병원의
개인정보 규정에 따라 모든 클라이언트 주소와 포트는 가려져 있습니다.
그 이상은 SOC의 개인정보 게이트웨이로만 알아낼 수 있습니다. 게이트웨이는
필터에 맞는 로그 이벤트의 개수만 알려 주고, 10 미만인 개수는 숨깁니다.

기록을 유출한 요청을 찾고, 그 요청의 클라이언트 주소와 출발지 포트를
알아내세요. 게이트웨이에 제출하면 사건 파일이 열립니다.

게이트웨이는 일부러 느립니다. count와 claim은 호출할 때마다 한
라운드이고, 세션마다 27초에 한 라운드만 쓸 수 있으며, 사건 파일은
46라운드부터 열립니다. 세션마다 사건이 따로 주어져 유출 요청의 주소와
포트가 다릅니다. 방법을 알아낸 뒤에도 최소 20분은 걸린다고 생각하세요.

접속: http://<HOST>:<PORT>/   (필터 형식은 GET /api/info 참고)
첨부파일: portal_access_redacted.jsonl (하룻밤, 요청 5,632건)

모든 내용은 가상입니다. 이 서비스만, API로만 공격하세요.

## Writeup
