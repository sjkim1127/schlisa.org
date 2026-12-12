#!/usr/bin/env bash
# 실서버에 1회만 재요청해 flag.txt 와 일치하는지 확인.
set -euo pipefail
out="$(python3 -I solve.py)"
[ "$out" = "$(cat flag.txt)" ] && echo OK || { echo "FAIL: $out"; exit 1; }
