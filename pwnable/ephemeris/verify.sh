#!/usr/bin/env bash
# Ephemeris — local end-to-end re-production on the handout binary.
set -euo pipefail
cd "$(dirname "$0")"

IMG=${IMG:-fission-qa-clang18:noble}
IMG="$IMG" python3 - <<'PY'
import os, sys
sys.path.insert(0, ".")
import solve

c = solve.Conn(local=True)
c.recvline(); c.recvline(); c.recvline()
assert c.cmd("alloc 16").startswith("ok: id=0")
assert c.cmd("resize 0 4096").startswith("ok: size=4096")
assert c.cmd("set 0 " + solve.payload().hex()).startswith("ok: wrote 64")
out = c.cmd("activate 1")
c.cmd("quit")
assert "UPLINK AUTHORISED" in out and "LISATHON{local_test_ephemeris_key}" in out, out
print("PASS:", out.strip())
PY
