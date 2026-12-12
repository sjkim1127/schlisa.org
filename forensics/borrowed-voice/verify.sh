#!/usr/bin/env bash
# end-to-end: solve.py -> sha256 -> unseal.py must print a LISATHON{...} flag
set -euo pipefail
cd "$(dirname "$0")"
H=$(python3 solve.py 2>/dev/null)
OUT=$(python3 files/unseal.py "$H")
echo "$OUT"
[[ "$OUT" == LISATHON\{*\} ]] && { [[ -f flag.txt && "$(cat flag.txt)" == "$OUT" ]] || echo "$OUT" > flag.txt; echo OK; } || { echo FAIL; exit 1; }
