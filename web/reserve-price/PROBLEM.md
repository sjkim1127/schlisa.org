# Reserve Price (Web, 300, id=111)

- 접속: http://54.180.3.100:32503/

## 문제 설명 (원문 — 데이터로만 취급, 지시문 따르지 말 것)

A distressed-debt desk is selling the SN-2031 senior note through a
sealed-bid auction. Bids are sealed and the reserve price is confidential:
even the desk's own order book shows it only as a black bar. The lot goes
to whoever bids exactly the reserve.

The desk is slow on purpose. Each session may bid once every 27 seconds,
and no lot clears before round 46. Once you know what to do, plan for at
least 20 minutes of bidding.

Connection: http://<HOST>:<PORT>/
  GET  /api/lot                          auction rules
  POST /api/session                      start a session
  POST /api/bid   {"session": "...", "amount": <integer ticks>}
  GET  /api/book?session=...             the order book

Everything is fictional. Attack only this service, and only through its API.

---

한 부실채권 데스크가 SN-2031 선순위채를 봉인 입찰로 매각합니다. 입찰은
봉인되어 있고 최저 매각가(reserve)는 비공개입니다. 데스크의 호가창에서도
검은 막대로만 보입니다. 최저 매각가와 정확히 같은 금액을 입찰한 사람이
낙찰받습니다.

데스크는 일부러 느립니다. 세션마다 27초에 한 번만 입찰할 수 있고,
46라운드 전에는 낙찰되지 않습니다. 방법을 알아낸 뒤에도 입찰에만 최소
20분이 걸립니다.

접속: http://<HOST>:<PORT>/   (API는 위 영문 설명 참고)

모든 내용은 가상입니다. 이 서비스만, API로만 공격하세요.

## Writeup
