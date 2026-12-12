#!/usr/bin/env bash
# 문제 원본 CLI 로 실제 판정 재현: CLEARED 이고 exit 0 이어야 한다.
set -euo pipefail
cd "$(dirname "$0")"
FLAG="$(tr -d '\n' < flag.txt)"
[[ "$FLAG" == LISATHON\{*\} ]] || { echo "형식 불일치"; exit 1; }
out="$(python3 files/audit_blob.py "$FLAG")"
echo "$out"
[[ "$out" == CLEARED* ]]
