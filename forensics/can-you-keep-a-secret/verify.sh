#!/bin/sh
cd "$(dirname "$0")"
out=$(python3 solve.py | awk '{print $NF}')
[ "$out" = "$(cat flag.txt)" ] && echo OK "$out" || { echo FAIL; exit 1; }
