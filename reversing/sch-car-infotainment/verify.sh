#!/usr/bin/env bash
# 바이너리는 로컬(Mac)에서 실행하지 않는다 (예선 규칙: 격리 환경 권장).
# Azure VM 에 동기화된 사본에서 solve.py 를 실행해 검증한다.
set -euo pipefail
cd "$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
./ctf vm sync
out=$(./ctf vm ssh "cd ~/schlisa.org/reversing/sch-car-infotainment && python3 -I solve.py" 2>&1)
echo "$out"
flag=$(echo "$out" | sed -n 's/^FLAG: //p')
[ "$flag" = "$(cat reversing/sch-car-infotainment/flag.txt)" ] && echo OK || echo FAIL
