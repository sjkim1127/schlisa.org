#!/usr/bin/env bash
# kit 프로필 설치 검증 — Actions 에서 `./ctf kit --profiles ... --script scripts/kit-smoke.sh`
#   PROFILES 로 넘어온 분야만 검사합니다 (기본: web,forensics,crypto,auto)
set -uo pipefail

PROFILES="${PROFILES:-web,forensics,crypto,auto}"
fail=0
missing=()

has_profile() { case ",$PROFILES," in *",$1,"*) return 0 ;; *) return 1 ;; esac; }

check_cli() { # name [critical]
  if command -v "$1" >/dev/null 2>&1; then
    printf '  ok   %-14s %s\n' "$1" "$(command -v "$1")"
  else
    printf '  --   %-14s 없음\n' "$1"
    missing+=("$1")
    [ "${2:-}" = "critical" ] && fail=1
  fi
}

check_mod() { # python module
  if python3 -c "import $1" >/dev/null 2>&1; then
    printf '  ok   py:%-12s\n' "$1"
  else
    printf '  --   py:%-12s 없음\n' "$1"
    missing+=("py:$1")
  fi
}

echo "== 프로필: $PROFILES =="

echo "[base/rev]"
for c in angr kuna fission_cli r2 gdb objdump readelf qemu-aarch64-static binwalk z3; do
  check_cli "$c"
done
check_mod angr

if has_profile web; then
  echo "[web]"
  for c in ffuf gobuster sqlmap nikto whatweb php; do check_cli "$c"; done
  for m in httpx bs4 jwt playwright mitmproxy; do check_mod "$m"; done
  if [ -d "$HOME/.cache/ms-playwright" ]; then
    printf '  ok   %-14s %s\n' "chromium" "$HOME/.cache/ms-playwright"
  else
    printf '  --   %-14s 없음\n' "chromium"
    missing+=("chromium")
  fi
fi

if has_profile forensics; then
  echo "[forensics]"
  for c in tshark tcpdump fls icat exiftool steghide zsteg binwalk hashcat john 7z unrar; do
    check_cli "$c"
  done
  for m in volatility3 pydicom oletools scapy capstone; do check_mod "$m"; done
fi

if has_profile crypto; then
  echo "[crypto]"
  check_cli gp critical
  check_cli ecm
  check_cli RsaCtfTool
  for m in gmpy2 fpylll sympy Crypto ecdsa galois; do check_mod "$m"; done
fi

if has_profile auto; then
  echo "[auto]"
  for c in candump cansend canplayer; do check_cli "$c" critical; done
  check_cli caringcaribou
  for m in can cantools canmatrix udsoncan doipclient isotp; do check_mod "$m"; done
fi

if has_profile ai; then
  echo "[ai]"
  for m in torch transformers onnxruntime fickling modelscan; do check_mod "$m"; done
fi

echo
echo "== cargo xtask =="
if cargo xtask doctor 2>&1 | tail -20; then :; else
  echo "  --   cargo xtask 실행 실패"
  missing+=("cargo-xtask")
fi

echo
if [ ${#missing[@]} -gt 0 ]; then
  echo "누락 ${#missing[@]}개: ${missing[*]}"
else
  echo "누락 없음"
fi
[ "$fail" -eq 0 ] && echo "result: CORE OK" || echo "result: CORE FAIL"
exit "$fail"
