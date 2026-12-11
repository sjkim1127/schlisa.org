#!/usr/bin/env bash
# auto 프로필: CAN / UDS / DoIP / DBC — 모빌리티·자동차
set -uo pipefail
. "$(dirname "$0")/../lib.sh"
log "auto 프로필"

apt_install can-utils socat python3-serial iproute2

pip_pkgs python-can cantools canmatrix udsoncan doipclient can-isotp pyserial \
  pandas matplotlib

# caringcaribou (자동차 퍼징/탐색)
clone_tool https://github.com/CaringCaribou/caringcaribou caringcaribou >/dev/null 2>&1 || true

echo "  안내: vcan 리스너는 CI 커널에서 modprobe 가 막힐 수 있음"
echo "        python-can 의 'virtual' 버스 또는 candump 로그 분석으로 대체"
for c in candump cansend canplayer; do need "$c" && echo "  ok   $c" || warn "$c 없음"; done
python3 -c "import can, cantools, udsoncan; print('  ok   python-can/cantools/udsoncan')" 2>/dev/null || true
