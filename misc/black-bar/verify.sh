#!/bin/sh
cd "$(dirname "$0")"
out=$(python3 solve.py | tail -1)
[ "$out" = "$(cat flag.txt)" ] && echo "OK $out" || { echo "MISMATCH $out"; exit 1; }
