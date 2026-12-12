#!/usr/bin/env bash
# Actions 러너에서 69_firmware에 알려진 키("1 2 3 4")를 넣어 출력을 확인 (Python 재구현 검증용)
set -euo pipefail
cd "$(dirname "$0")"
chmod +x files/69_firmware
echo "1 2 3 4" | ./files/69_firmware || true
echo "---"
echo "0 0 0 0" | ./files/69_firmware || true
