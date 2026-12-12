#!/bin/sh
# offline check (no live request). Live fetch: python3 solve.py --live
cd "$(dirname "$0")"
[ -d files/dcm ] || unzip -o -q files/anonymized_studies.zip -d files/dcm
python3 solve.py | grep -q "Maya Okafor 1979 release=YES anon_000.dcm" && echo "identification OK"
if [ -f files/original.dcm ]; then
python3 -c "
import pydicom;print(pydicom.dcmread('files/original.dcm')[0x10,0x21b0].value)" | grep -o 'LISATHON{[^}]*}'
fi
