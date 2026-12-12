#!/bin/sh
cd "$(dirname "$0")" && python3 solve.py | grep -q '^LISATHON{' && echo OK
