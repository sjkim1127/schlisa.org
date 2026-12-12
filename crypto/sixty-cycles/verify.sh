#!/bin/sh
# Re-derive the key, then confirm with the REAL se22-vault (x86-64, run in docker, no network).
set -e
cd "$(dirname "$0")"
python3 solve.py >/dev/null
python3 - <<'PY'
import json, struct
f = json.load(open("recovered_capture.json"))["freqs"]
ts = [1000]
for fi in f:                               # 60 zero-cross stamps (us) per sample, with floor(6e9/delta) == fi
    d = 6000000000 // fi
    while 6000000000 // d != fi: d += 1
    s = ts[-1]
    ts += [s + (d * k) // 60 for k in range(1, 61)]
open("recovered.cap", "wb").write(b"".join(struct.pack("<I", t) for t in ts))
PY
OUT=$(docker run --rm --platform linux/amd64 --network none -v "$PWD/files:/f:ro" -v "$PWD:/w:ro" -w /tmp alpine \
  sh -c 'printf "mains_hz=60\n" > charger.conf; /f/se22-vault open /w/recovered.cap /f/maint.zcv')
echo "se22-vault says: $OUT"
case "$OUT" in LISATHON\{*\}) [ "$OUT" = "$(cat flag.txt)" ] && echo VERIFIED;; *) echo FAIL; exit 1;; esac
rm -f recovered.cap
