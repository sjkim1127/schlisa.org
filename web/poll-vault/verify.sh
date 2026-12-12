#!/bin/sh
cd "$(dirname "$0")" && python3 solve.py | tail -1 | grep -E '^LISATHON\{.*\}$'
