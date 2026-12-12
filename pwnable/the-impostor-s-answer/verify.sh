#!/usr/bin/env bash
# The Impostor's Answer — local reproduction against the handout binary.
set -euo pipefail
cd "$(dirname "$0")"
out=$(timeout 120 python3 -u solve.py local 2>/dev/null || true)
printf '%s\n' "$out"
if printf '%s' "$out" | grep -q 'LISATHON{replace_me_with_the_real_flag}'; then
    echo "PASS: stack leak -> PIE base -> system@plt reached the local flag file"
else
    echo "FAIL: local exploit did not read the placeholder flag"; exit 1
fi
