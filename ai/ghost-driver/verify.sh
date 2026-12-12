#!/bin/sh
cd "$(dirname "$0")" || exit 1
[ -d files/ghost_driver/images ] || (cd files && unzip -q -o ghost_driver.zip)
got=$(python3 solve.py | tail -1)
want=$(cat flag.txt)
[ "$got" = "$want" ] && echo "OK $got" || { echo "MISMATCH $got vs $want"; exit 1; }
