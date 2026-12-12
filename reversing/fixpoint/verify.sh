#!/bin/bash
# runs the real binary in docker (amd64, no network) with the solved serial and compares
cd "$(dirname "$0")"
{ read -r SER; read -r FLAG; } < <(python3 solve.py)
OUT=$(docker run --rm --platform linux/amd64 --network none -v "$PWD/files:/f:ro" debian:stable-slim /f/fixpoint "$SER")
echo "$OUT"
echo "$OUT" | grep -qF "$FLAG" && echo "$OUT" | grep -q "fixpoint reached" && echo VERIFIED
