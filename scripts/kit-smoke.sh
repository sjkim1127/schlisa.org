#!/usr/bin/env bash
# kit 프로필 설치 검증 — Actions 에서 `./ctf kit --cmd ...` 대신 script 로 실행
set -uo pipefail

echo "== python 모듈 =="
python3 - <<'PY'
mods = [
    "pwn", "angr", "z3", "capstone", "unicorn", "gmpy2", "fpylll", "sympy",
    "Crypto", "volatility3", "pydicom", "can", "cantools", "playwright",
    "httpx", "PIL",
]
bad = []
for mod in mods:
    try:
        __import__(mod)
        print(f"  ok   {mod}")
    except Exception as exc:  # noqa: BLE001
        bad.append(mod)
        print(f"  FAIL {mod}: {exc}")
print("result:", "ALL OK" if not bad else "FAILED " + ",".join(bad))
PY

echo "== cargo xtask doctor =="
cargo xtask doctor 2>&1 | head -40 || true
