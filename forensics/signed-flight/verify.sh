#!/usr/bin/env bash
# Re-run the solver and compare against flag.txt. Needs: pip install dilithium-py matplotlib
set -euo pipefail
cd "$(dirname "$0")"
got=$(python3 solve.py --plot | sed -n 's/^FLAG //p')
want=$(cat flag.txt)
[ "$got" = "$want" ] && echo "OK $got" || { echo "MISMATCH got=$got want=$want"; exit 1; }
