#!/usr/bin/env bash
# Tacet — local one-bit-oracle reproduction (docker, handout tacet binary).
set -euo pipefail
cd "$(dirname "$0")"
out=$(timeout 90 python3 -u solve.py local 2>/dev/null || true)
printf '%s\n' "$out"
if printf '%s' "$out" | grep -q 'LISATHON{local_oracle_test_1234567890}'; then
    echo "PASS: reconstructed the local key via HALT/TIMEOUT only"
else
    echo "FAIL"; exit 1
fi
