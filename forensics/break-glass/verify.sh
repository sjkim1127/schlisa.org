#!/usr/bin/env bash
# end-to-end re-check: unzip evidence if needed, recompute everything, compare with flag.txt
set -euo pipefail
cd "$(dirname "$0")"
[ -d files/evidence ] || (cd files && unzip -q -o 67_evidence.zip)
out=$(python3 solve.py)
echo "$out"
flag=$(echo "$out" | sed -n 's/^FLAG //p')
[ -n "$flag" ] || { echo "no flag"; exit 1; }
if [ -f flag.txt ]; then [ "$(cat flag.txt)" = "$flag" ] && echo "OK: matches flag.txt" || { echo MISMATCH; exit 1; }; fi
