#!/bin/sh
cd "$(dirname "$0")" || exit 1
[ -f files/capture.json ] || (cd files && unzip -oq nonce_sense.zip)
rm -f flag.txt
python3 solve.py || exit 1
grep -q '^LISATHON{' flag.txt && echo OK && cat flag.txt
