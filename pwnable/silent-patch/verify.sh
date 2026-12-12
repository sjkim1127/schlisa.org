#!/usr/bin/env bash
# Local reproduction for "Silent Patch" (RelayOS 1.3.0 -> 1.4.0).
# 1) Exploit 1.3.0: write the flag routine into the post-commit hook, COMMIT.
# 2) Confirm 1.4.0 rejects the same payload (offset bounds check + no hook).
set -euo pipefail

cd "$(dirname "$0")"

MARK="LOCAL_MARKER_PWNED_$$"
BIN_VULN="files/relayos-1.3.0"
BIN_PATCHED="files/relayos-1.4.0"

echo "== relayos-1.3.0 (vulnerable) =="
out="$(python3 solve.py --local "$BIN_VULN" --env "FLAG=$MARK")"
printf '%s\n' "$out"
if ! grep -qF "$MARK" <<<"$out"; then
  echo "FAIL: hook hijack did not reach the flag routine" >&2
  exit 1
fi
if ! grep -q "OK: parameter stored" <<<"$out"; then
  echo "FAIL: unexpected SET response" >&2
  exit 1
fi

echo
echo "== relayos-1.4.0 (patched, same payload) =="
out2="$(python3 solve.py --local "$BIN_PATCHED" --env "FLAG=$MARK")"
printf '%s\n' "$out2"
if ! grep -q "ERR: offset out of range" <<<"$out2"; then
  echo "FAIL: patched build did not reject the negative offset" >&2
  exit 1
fi
if grep -qF "$MARK" <<<"$out2"; then
  echo "FAIL: patched build was still exploitable" >&2
  exit 1
fi

echo
echo "PASS: 1.3.0 executes the hijacked hook; 1.4.0 blocks the out-of-range SET."
