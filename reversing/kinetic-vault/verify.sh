#!/usr/bin/env bash
set -euo pipefail; cd "$(dirname "$0")"
for n in 1 2 3; do python3 solve.py files/reel_$n.knt; done   # 3줄 모두 CRC 일치해야 함
python3 decrypt.py
