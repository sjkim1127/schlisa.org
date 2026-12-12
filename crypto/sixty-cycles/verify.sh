#!/usr/bin/env bash
# 풀이 재현: NESO 주파수 발췌본으로 캡처 재구성 -> MAC 검증 -> 복호화
set -euo pipefail
cd "$(dirname "$0")"
out=$(python3 -I solve.py 0.12 2>/dev/null | tail -1)
echo "$out"
[[ "$out" == b\'LISATHON\{*\}\' ]] && echo OK
