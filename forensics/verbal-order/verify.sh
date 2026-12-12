#!/bin/sh
cd "$(dirname "$0")" || exit 1
out=$(python3 solve.py) || exit 1
echo "$out"
f=$(echo "$out" | sed -n 's/^FLAG: //p')
[ -f flag.txt ] && [ "$(cat flag.txt)" = "$f" ] && echo "VERIFY OK: $f" || { echo "VERIFY FAIL"; exit 1; }
