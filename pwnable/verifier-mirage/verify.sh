#!/usr/bin/env bash
# Verifier Mirage — local reproduction against the handout vm.
set -euo pipefail
cd "$(dirname "$0")"
out=$(timeout 60 python3 -u solve.py local 2>/dev/null || true)
printf '%s\n' "$out" | tail -4
if printf '%s' "$out" | grep -q 'LISATHON{local_verifier_test'; then
    echo "PASS: MOV32_REG range desync -> LDX at arena+0x1000"
else
    echo "FAIL"; exit 1
fi
