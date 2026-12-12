#!/usr/bin/env bash
# Offline re-check: derive flag statically, then run the binary in amd64 Docker (no network).
set -euo pipefail
cd "$(dirname "$0")"
[ -f files/secondopinion ] || (cd files && unzip -oq second_opinion.zip)
exp=$(python3 solve.py 2>/dev/null)
got=$(docker run --rm --platform linux/amd64 --network none -v "$PWD/files:/w:ro" debian:stable-slim /w/secondopinion second_opinion_is_free | tail -1)
[ "$exp" = "$got" ] && echo "OK $got" || { echo FAIL; exit 1; }
