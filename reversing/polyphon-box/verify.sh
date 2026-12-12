#!/usr/bin/env bash
# 트랙 복원(solve.py)은 별도. 여기서는 답안으로 금고가 열리는지만 확인한다.
set -euo pipefail
cd "$(dirname "$0")"
python3 vault.py "$(cat answer.txt)"
