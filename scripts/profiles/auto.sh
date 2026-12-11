#!/usr/bin/env bash
# auto 프로필: CAN / UDS / DoIP / DBC — 모빌리티·자동차
set -uo pipefail
. "$(dirname "$0")/../lib.sh"
log "auto 프로필"

apt_install can-utils socat python3-serial iproute2 squashfs-tools sigrok-cli

pip_pkgs python-can cantools canmatrix udsoncan doipclient can-isotp pyserial \
  pandas matplotlib jefferson ubi_reader

# caringcaribou (자동차 퍼징/탐색) — 콘솔 스크립트를 venv 에 설치
if clone_tool https://github.com/CaringCaribou/caringcaribou caringcaribou; then
  python3 -m pip install -q "$TOOLS/caringcaribou" >>/tmp/pip.log 2>&1 \
    || { warn "caringcaribou 설치 실패"; tail -3 /tmp/pip.log | sed 's/^/    /' >&2; }
fi

echo "  안내: vcan 리스너는 CI 커널에서 modprobe 가 막힐 수 있음"
echo "        python-can 의 'virtual' 버스 또는 candump 로그 분석으로 대체"
for c in candump cansend canplayer caringcaribou; do
  need "$c" && echo "  ok   $c" || warn "$c 없음"
done
for c in unsquashfs jefferson ubireader_extract_files sigrok-cli; do
  need "$c" && echo "  ok   $c" || warn "$c 없음"
done
python3 -c "import can, cantools, udsoncan; print('  ok   python-can/cantools/udsoncan')" \
  || warn "auto import 실패"
