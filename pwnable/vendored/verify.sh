#!/usr/bin/env bash
# Vendored — local reproduction of the libpng 1.2.6 tRNS stack overflow.
set -euo pipefail
cd "$(dirname "$0")"
out=$(timeout 60 python3 -u solve.py local 2>/dev/null || true)
printf '%s\n' "$out"
if printf '%s' "$out" | grep -q 'LISATHON{local_tRNS_test}'; then
    echo "PASS: tRNS overflow -> admin_dump printed the FLAG environment"
else
    echo "FAIL: admin_dump not reached"; exit 1
fi
