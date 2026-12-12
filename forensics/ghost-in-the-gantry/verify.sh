#!/bin/sh
cd "$(dirname "$0")" && out=$(python3 solve.py) && [ "$out" = "$(cat flag.txt)" ] && echo OK "$out"
