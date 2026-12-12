#!/usr/bin/env bash
# Actions 러너에서 69_firmware에 알려진 키를 넣어 출력을 16진수로 캡처 (Python 재구현 바이트 단위 검증용)
set -euo pipefail
cd "$(dirname "$0")"
chmod +x files/69_firmware
for k in "1 2 3 4" "0 0 0 0" "5 6 7 8" "18446744073709551615 0 0 0"; do
  out=$(printf '%s\n' "$k" | ./files/69_firmware)
  cred=$(printf '%s' "$out" | sed -n 's/.*maintenance credential: //p')
  hex=$(printf '%s' "$cred" | xxd -p | tr -d '\n')
  echo "KEY=[$k] HEX=$hex"
done
