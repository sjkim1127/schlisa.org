# fraud-operations-console

- 분야: misc / 상태: solved

## Writeup
CTFd 팀 셸(ttyd)에서 `./monitor` 는 `/var/log/fraudops/transactions.log` 를 `tail -F` 하는 래퍼일 뿐이다.
로그 형식: `[hh:mm:ss] TX=<id> USER=<id> AMOUNT=<krw> RISK=<0-99> APPROVE|BLOCK`.
컨테이너가 뜰 때 "지난 교대" 백로그 약 600건이 결정론적으로(매번 같은 시드) 생성된다.

결정 규칙을 역추정:
1. `RISK >= 71` 이면 전부 BLOCK, 승인된 거래의 RISK 최대값은 65 → **위험도 규칙(≈70)**.
2. 금액별로 정렬하면 4,480,000 이하는 위험도에 따라 갈리지만, **5,000,000 이상은 전부 BLOCK** → **금액 한도 규칙(5M)**.
   450만 원 이상 37건 중 36건이 BLOCK, 유일한 예외가 `TX=18404 USER=C2219 AMOUNT=8,900,000 RISK=07 APPROVE`.

위험도가 낮다는 이유로 금액 한도 규칙을 우회해 승인된 거래가 TX18404.

```bash
L=/var/log/fraudops/transactions.log
awk '$NF=="APPROVE"{split($4,a,"=");gsub(",","",a[2]);if(a[2]+0>=5000000)print}' $L
./submit TX18404
# [+] TX18404 confirmed: it bypassed the fraud rule.
```

플래그: `LISATHON{fraud_rule_bypassed}`

참고: 처음엔 위험도 규칙만 보고 라이브 피드를 감시했으나 해당 거래는 백로그 안에 있었다(금액 축을 봐야 함).
