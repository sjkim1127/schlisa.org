#!/usr/bin/env bash
# solve.py 의 REAL 출력이 flag.txt 와 같은지 확인 (바이너리는 실행하지 않음)
out=$(python3 -I solve.py | sed -n 's/^REAL : //p')
[ "$out" = "$(cat flag.txt)" ] && echo OK || echo FAIL
