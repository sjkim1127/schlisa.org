#!/usr/bin/env bash
# re-derive serial+flag, then run the real binary in an isolated amd64 container
set -euo pipefail
cd "$(dirname "$0")"
[ -f files/fw_unlock ] || (cd files && unzip -o dont_listen.zip >/dev/null)
out=$(python3 solve.py); serial=$(echo "$out" | sed -n 1p); flag=$(echo "$out" | sed -n 2p)
real=$(docker run --rm --platform linux/amd64 --network none -v "$PWD/files:/w:ro" debian:stable-slim /w/fw_unlock "$serial")
echo "$real"
echo "$real" | grep -q "license accepted"
echo "$real" | grep -qF "$flag"
echo "OK: $flag"
