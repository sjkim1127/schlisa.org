#!/usr/bin/env bash
# 팀 셸 안에서 실행: 금액 한도(5M) 이상인데 승인된 거래를 출력한다. 기대값: TX=18404 하나.
L=/var/log/fraudops/transactions.log
awk '$NF=="APPROVE"{split($4,a,"=");gsub(",","",a[2]);if(a[2]+0>=5000000)print}' "$L"
