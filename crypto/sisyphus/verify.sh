#!/bin/sh
# Rebuild the flag from the handout and assert the flag format/contents.
set -eu
cd "$(dirname "$0")"
out="$(python3 solve.py)"
printf '%s\n' "$out"
printf '%s\n' "$out" | grep -Eq '^LISATHON\{[^}]+\}$'
[ "$out" = 'LISATHON{no_shortcut_down_the_hill_unless_you_factor_the_smooth_prime_8f3d}' ]
echo "verify: OK"
