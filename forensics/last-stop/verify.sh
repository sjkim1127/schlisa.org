#!/bin/sh
cd "$(dirname "$0")"
[ -d files/last-stop ] || (cd files && unzip -oq last_stop.zip)
out=$(python3 solve.py | grep '^FLAGS')
echo "$out"
echo "$out" | grep -q "$(cat flag.txt)" && echo OK
