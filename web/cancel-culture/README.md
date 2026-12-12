# Cancel Culture (Web, ~180)

## 원리
번들 = phone case($100, paid) + gold voucher($100, 공짜). `/pay` 로 번들을 사면
case 값만큼 gift_card 가 차감되고, voucher 는 "free"(paid:false) 상태로 발급된다.
`/cancel-item` 으로 CASE-01 을 취소하면 주문이 재가격 책정(repriced)되어 case 값이
**환불**되는데, 이미 발급된 voucher 는 회수되지 않고 그대로 상환 가능한 채 남는다
("The voucher is free while you keep the case." 라는 문구와 달리 서버는 case 를
취소해도 voucher 를 무효화하지 않는다).

즉 한 사이클(pay → cancel-item → redeem)마다:
- pay: gift_card -100
- cancel-item: gift_card +100 (case 환불)
- redeem: gift_card +100 (voucher 상환)

순이익 **+100 / 사이클**. 이중 상환(redeem 두 번)과 이중 취소(cancel 두 번)는 서버가
막아서 더 빠른 지름길은 없었지만, 사이클 자체는 제한 없이 반복 가능했다.

## 풀이
`$100` 시작 잔액에서 `$10,000`(flag_price) 까지 사이클을 반복하는 스크립트를 작성해
약 99회 반복(요청 사이 0.25초 지연, 한 세션의 `X-Session` 재사용)한 뒤 `/flag` 호출.

## 요청량
동일 세션으로 `/pay`, `/cancel-item`, `/redeem`, `/balance` 를 반복 호출했고,
요청 사이 0.25초 지연을 두어 부하를 낮췄다. 모두 문제에 명시된 엔드포인트
(`https://cancelculture.ctf.schlisa.org`)에만 보냈다.

재현: `python3 -I solve.py`
