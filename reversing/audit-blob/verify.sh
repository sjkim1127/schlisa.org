#!/usr/bin/env bash
# 풀이 재현: solve.py 가 찾은 입력이 원본 스크립트에서 CLEARED 인지 확인
set -euo pipefail
cd "$(dirname "$0")"
out=$(python3 -I solve.py)
echo "$out"
flag=$(echo "$out" | sed -n "2p" | sed "s/^b'//; s/'\$//")
[ "$flag" = "$(cat flag.txt)" ] && echo "$out" | grep -q CLEARED && echo OK
