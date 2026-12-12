#!/usr/bin/env bash
cd "$(dirname "$0")" && python3 solve.py && grep -q '^LISATHON{' flag.txt && echo OK
