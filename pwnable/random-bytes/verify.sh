#!/usr/bin/env bash
# Random Bytes — local end-to-end reproduction (docker --inetd, bundled libs).
set -euo pipefail
cd "$(dirname "$0")"

timeout 180 python3 -u solve.py local 2>&1 | tee /tmp/random_bytes_local.log | grep -q "LISATHON{replace_me_with_the_real_flag}" \
    && echo "PASS: reached system(\"/bin/sh\") and read the local vault placeholder" \
    || { echo "FAIL"; tail -20 /tmp/random_bytes_local.log; exit 1; }
