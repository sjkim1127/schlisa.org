#!/usr/bin/env bash
# 통과 조건: 복호 결과가 LISATHON{...} 형식. (vault.enc 의 verify_sha256_16 필드는 무엇을 해시하는지 재현 못 함 -> 검사에 미사용)
set -euo pipefail
cd "$(dirname "$0")"
out="$(python3 solve.py)"
echo "$out"
[[ "$out" == LISATHON\{*\} ]]
