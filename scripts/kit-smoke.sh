#!/usr/bin/env bash
# kit 프로필 검증 — Actions 에서
#   ./ctf kit --profiles web,forensics,crypto,auto,ai --script scripts/kit-smoke.sh
# PROFILES 로 넘어온 분야만 검사하고, 실제 실행 self-test 까지 돌립니다.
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
for c in angr kuna fission_cli r2 gdb objdump readelf qemu-aarch64-static binwalk z3 \
         jadx cfr wasm2wat apktool unsquashfs frida floss capa strace ltrace checksec; do
  check_cli "$c"
done
for m in angr lief frida floss capa miasm xdis pyinstxtractor; do check_mod "$m"; done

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
  for c in tshark tcpdump fls icat exiftool steghide zsteg binwalk hashcat john 7z unrar \
           rip bulk_extractor evtxexport; do
    check_cli "$c"
  done
  for m in volatility3 pydicom oletools scapy capstone; do check_mod "$m"; done
fi

if has_profile crypto; then
  echo "[crypto]"
  check_cli gp critical
  check_cli ecm
  check_cli msieve
  check_cli RsaCtfTool
  for m in gmpy2 fpylll sympy Crypto ecdsa galois cvc5 bitwuzla; do check_mod "$m"; done
fi

if has_profile auto; then
  echo "[auto]"
  for c in candump cansend canplayer; do check_cli "$c" critical; done
  for c in caringcaribou jefferson ubi_reader sigrok-cli; do check_cli "$c"; done
  for m in can cantools canmatrix udsoncan doipclient isotp; do check_mod "$m"; done
fi

if has_profile ai; then
  echo "[ai]"
  for m in torch transformers onnxruntime fickling modelscan; do check_mod "$m"; done
fi

# ---------------------------------------------------------------- 실제 실행
echo
echo "== self-test (실제 실행) =="
selftest() { # name command...
  local name="$1"; shift
  if "$@" >/tmp/st.log 2>&1; then
    printf '  ok   %s\n' "$name"
  else
    printf '  FAIL %s\n' "$name"
    tail -3 /tmp/st.log | sed 's/^/       /'
    missing+=("selftest:$name")
    fail=1
  fi
}

selftest "z3 solve" python3 - <<'PY'
import z3
x = z3.BitVec("x", 32)
s = z3.Solver(); s.add(x * 3 + 7 == 100)
assert s.check() == z3.sat and s.model()[x].as_long() == 31
print("31")
PY

selftest "lief parse /bin/ls" python3 - <<'PY'
import lief
b = lief.ELF.parse("/bin/ls")
assert b is not None and len(b.segments) > 0
print(len(b.segments))
PY

selftest "python-can virtual" python3 - <<'PY'
import can
a = can.Bus(interface="virtual", channel="smoke")
b = can.Bus(interface="virtual", channel="smoke")
a.send(can.Message(arbitration_id=0x123, data=[1, 2, 3], is_extended_id=False))
m = b.recv(timeout=1.0)
assert m is not None and m.arbitration_id == 0x123 and list(m.data) == [1, 2, 3]
print("ok")
PY

if command -v text2pcap >/dev/null 2>&1 && command -v tshark >/dev/null 2>&1; then
  selftest "tshark pcap" bash -c '
    printf "0000  00 11 22 33 44 55 66 77 88 99 aa bb 08 00 45 00\n" > /tmp/smoke.hex
    printf "0010  00 14 00 01 00 00 40 00 7f 06 00 00 7f 00 00 01\n" >> /tmp/smoke.hex
    printf "0020  7f 00 00 01\n" >> /tmp/smoke.hex
    text2pcap -q /tmp/smoke.hex /tmp/smoke.pcap >/dev/null
    test -n "$(tshark -r /tmp/smoke.pcap 2>/dev/null)"'
fi

if command -v jadx >/dev/null 2>&1; then
  selftest "jadx --version" jadx --version
fi

# ---------------------------------------------------------------- xtask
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
