#!/bin/sh
# end-to-end: recover key from tables, check public vectors, decrypt settlement.enc
cd "$(dirname "$0")" || exit 1
out=$(python3 solve.py) || exit 1
echo "$out"
flag=$(echo "$out" | sed -n 's/^audit_note = //p')
[ "$flag" = "$(cat flag.txt)" ] && echo "OK: $flag" || { echo MISMATCH; exit 1; }
