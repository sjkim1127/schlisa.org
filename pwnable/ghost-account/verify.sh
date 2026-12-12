#!/usr/bin/env bash
# Ghost Account — local end-to-end re-production using the bundled libc.
set -euo pipefail
cd "$(dirname "$0")"

FLAG='LISATHON{local_test_vault_flag}'
printf '%s\n' "$FLAG" > /tmp/ghost_flag.txt
IMG=${IMG:-fission-qa-clang18:noble}

FLAG="$FLAG" IMG="$IMG" python3 - <<'PY'
import os, re, subprocess, sys

sys.path.insert(0, ".")
import solve  # noqa: E402

c = solve.Local([
    "docker", "run", "--rm", "-i", "--platform", "linux/amd64", "--network", "none",
    "-v", "./files/x/ghost_account:/w:ro", "-v", "/tmp/ghost_flag.txt:/flag.txt:ro",
    "-e", "FLAG_PATH=/flag.txt", os.environ["IMG"], "/w/run_local.sh",
])
data = solve.pwn(c)
text = data.decode("latin1")
m = re.search(r"LISATHON\{[^}]*\}", text)
assert m, text[-300:]
assert m.group(0) == os.environ["FLAG"], m.group(0)
print("PASS:", m.group(0))
PY
