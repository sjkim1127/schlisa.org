#!/usr/bin/env bash
# Re-check: repaired decoder -> CRC OK, passphrase -> vault.enc -> LISATHON{...}
set -euo pipefail
cd "$(dirname "$0")"
[ -f files/coins.mzc ] || unzip -oq files/orrery_mosaic.zip -d files
out=$(python3 solve.py)
echo "$out"
flag=$(echo "$out" | tail -1)
echo "$out" | grep -q '^CRC OK' || { echo "FAIL: CRC"; exit 1; }
[[ "$flag" =~ ^LISATHON\{[^}]+\}$ ]] || { echo "FAIL: flag format"; exit 1; }
[ ! -f flag.txt ] || [ "$(cat flag.txt)" = "$flag" ] || { echo "FAIL: flag.txt differs"; exit 1; }
echo "OK $flag"
