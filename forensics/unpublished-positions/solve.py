#!/usr/bin/env python3
"""프로덕션 엔진 재현: SPEC + 'AMEND 후에도 최초 PAY 통화의 minor_exponent 를 계속 사용' 버그.
usage: python3 solve.py [journal]   (기본: 10일) -> CODE=balance;... 출력"""
import sys, sim4
path = sys.argv[1] if len(sys.argv) > 1 else 'files/journal_20261110.rtgj'
banks, bal = sim4.run(path, dict(amsem='origexp'))
print(';'.join(f'{k}={v}' for k, v in zip(banks, bal)))
