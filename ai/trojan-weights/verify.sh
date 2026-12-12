#!/bin/sh
# Verify the fully offline Trojan Weights solution: extracts all three flag
# fragments from the artifacts (pickle read statically only) and asserts the
# exact assembled flag.
set -eu
cd "$(dirname "$0")"

OUT=$(python3 solve.py)
echo "$OUT"

EXPECTED='LISATHON{p01s0n3d_3mb3dd1ng_tr1gg3r_golden_parachute}'

# Extract the assembled flag line and compare exactly.
GOT=$(printf '%s\n' "$OUT" | sed -n 's/^flag: //p')
if [ "$GOT" != "$EXPECTED" ]; then
  echo "FAIL: got '$GOT', expected '$EXPECTED'" >&2
  exit 1
fi

# Each fragment must be independently recovered from its artifact.
printf '%s\n' "$OUT" | grep -F "piece 1 (safetensors metadata comment): 'LISATHON{p01s0n3d_3mb3dd1ng_'" >/dev/null
printf '%s\n' "$OUT" | grep -F "piece 2 (pickle handler, static):        'tr1gg3r_'" >/dev/null
printf '%s\n' "$OUT" | grep -F "piece 3 (vocab token at backdoor row):   'golden_parachute'" >/dev/null

echo "OK: $EXPECTED"
