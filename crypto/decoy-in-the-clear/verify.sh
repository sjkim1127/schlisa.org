#!/bin/sh
cd "$(dirname "$0")"
out=$(python3 solve.py) || exit 1
[ "$out" = "$(cat flag.txt)" ] && echo OK "$out"
