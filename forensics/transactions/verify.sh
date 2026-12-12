#!/usr/bin/env bash
out=$(python3 -I solve.py | grep -m1 '^LISATHON')
[ "$out" = "$(cat flag.txt)" ] && echo OK || echo FAIL
