#!/usr/bin/env bash
out=$(python3 -I solve.py | tail -1)
[ "$out" = "$(cat flag.txt)" ] && echo OK || echo FAIL
