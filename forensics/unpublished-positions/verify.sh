#!/usr/bin/env bash
# 1) 같은 엔진 모델로 9일 저널을 돌려 공개 종가(eod_positions_20261109.csv)와 24개 모두 일치하는지 확인
# 2) 10일 결과로 flag.sealed 를 연다
set -euo pipefail
cd "$(dirname "$0")"
python3 - <<'PY'
import csv, sim4
banks, bal = sim4.run('files/journal_20261109.rtgj', dict(amsem='origexp'))
pub = {r['bank']: int(r['closing_balance_krw']) for r in csv.DictReader(open('files/eod_positions_20261109.csv'))}
bad = [b for b, v in zip(banks, bal) if pub[b] != v]
print('9th match:', 24 - len(bad), '/ 24'); assert not bad
PY
python3 -I files/unseal.py "$(python3 solve.py)"
