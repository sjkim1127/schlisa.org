#!/usr/bin/env bash
[ "$(python3 -I solve.py)" = "$(cat flag.txt)" ] && echo OK || echo FAIL
