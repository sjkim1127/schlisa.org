#!/bin/sh
cd "$(dirname "$0")" && python3 solve.py | grep -o 'LISATHON{[^}]*}' | head -1 | diff - flag.txt && echo OK
