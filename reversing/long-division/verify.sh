#!/bin/sh
# Re-derive the unlock state, then run the real binary in an offline amd64 container.
set -e
cd "$(dirname "$0")"
[ -f files/machine ] || (cd files && unzip -oq long_division.zip)
FLAG=$(python3 solve.py 2>/tmp/ld_state.txt)
STATE=$(grep '^state:' /tmp/ld_state.txt | awk '{print $2}')
OUT=$(docker run --rm --platform linux/amd64 --network none -v "$PWD/files:/w" -w /w debian:stable-slim ./machine "$STATE" | tail -1)
echo "$OUT"
[ "$OUT" = "$FLAG" ] && echo "VERIFIED" && printf '%s\n' "$FLAG" > flag.txt
