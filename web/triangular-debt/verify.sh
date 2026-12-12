#!/bin/sh
# runs solve.py (~35 requests, 1.1s apart) and checks flag
cd "$(dirname "$0")" && python3 solve.py >/dev/null && grep -q '^LISATHON{' flag.txt && echo OK
