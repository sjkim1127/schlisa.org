#!/bin/sh
cd "$(dirname "$0")"
out=$(python3 solve.py 2>/dev/null | grep -o 'LISATHON{[^}]*}')
[ "$out" = "$(cat flag.txt)" ] && echo OK "$out" || { echo FAIL; exit 1; }
