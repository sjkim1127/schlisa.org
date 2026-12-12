#!/bin/sh
cd "$(dirname "$0")" || exit 1
python3 solve.py | grep -q 'LISATHON{qu4ntum_s4f3_n0t3_7f3a9c}' && grep -qx 'LISATHON{qu4ntum_s4f3_n0t3_7f3a9c}' flag.txt && echo OK
