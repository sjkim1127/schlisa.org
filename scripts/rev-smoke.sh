#!/usr/bin/env bash
# rev 툴박스 자체 점검 — 캐시가 제대로 살아있는지 확인
set -uo pipefail

echo "== python =="
python3 -V 2>/dev/null || echo "python3 없음"

for m in angr angr.claripy z3 unicorn capstone pwn ropper; do
  python3 - "$m" <<'PY' || true
import importlib, sys
name = sys.argv[1]
try:
    mod = importlib.import_module(name)
    try:
        import importlib.metadata as _md
        ver = _md.version(name if name != "pwn" else "pwntools")
    except Exception:
        ver = getattr(mod, "__version__", "")
    print(f"  ok   {name} {ver}")
except Exception as exc:  # noqa: BLE001
    print(f"  FAIL {name}: {exc}")
PY
done

echo "== solvers =="
if command -v z3 >/dev/null 2>&1; then
  printf '  z3          '; z3 --version | head -1
else
  echo "  z3 없음 (python -m pip install z3-solver)"
fi

echo "== decompilers =="
command -v kuna        >/dev/null && { printf '  kuna        '; kuna --version 2>&1 | head -1; } || echo "  kuna 없음"
command -v fission_cli >/dev/null && { printf '  fission_cli '; fission_cli --version 2>&1 | head -1; } || echo "  fission_cli 없음"
if [ -n "${GHIDRA_INSTALL_DIR:-}" ]; then
  echo "  ghidra      $GHIDRA_INSTALL_DIR"
else
  echo "  ghidra      없음 (with_ghidra=false)"
fi

echo "== cross-arch =="
for t in qemu-aarch64-static qemu-arm-static qemu-mips-static gdb-multiarch upx radare2 binwalk; do
  p="$(command -v "$t" 2>/dev/null || true)"
  [ -n "$p" ] && echo "  ok   $t" || echo "  --   $t 없음"
done

echo "== ctfd =="
[ -n "${CTFD_TOKEN:-}" ] && echo "  CTFD_TOKEN 설정됨 (마스킹됨)" || echo "  CTFD_TOKEN 없음"
