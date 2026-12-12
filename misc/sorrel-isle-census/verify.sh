#!/bin/sh
set -e
cd "$(dirname "$0")"
rm -f true_tables.json cef_rebuilt.csv
python3 solve.py
SEAL=$(sed 's/.*= //' files/census/integrity_seal.txt)
GOT=$(shasum -a 256 cef_rebuilt.csv | cut -d' ' -f1)
[ "$SEAL" = "$GOT" ] && echo "seal OK" || { echo "seal MISMATCH"; exit 1; }
F="LISATHON{$( (printf 'LISATHON-CENSUS|'; cat cef_rebuilt.csv) | shasum -a 256 | cut -c1-32)}"
[ "$F" = "$(cat flag.txt)" ] && echo "flag OK: $F"
