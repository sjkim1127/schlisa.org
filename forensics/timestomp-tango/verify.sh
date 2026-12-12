#!/bin/sh
cd "$(dirname "$0")"
[ -d files/triage ] || (cd files && unzip -oq 54_triage.zip)
out=$(python3 solve.py) && echo "$out" | grep -q "$(cat flag.txt)" && echo OK
