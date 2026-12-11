#!/usr/bin/env bash
# pwn 프로필: pwntools + glibc 매칭용 러너 툴체인
#
# 캐시 대상 경로: $HOME/.ctf-pwn-venv
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

TOOLS="${CTF_TOOLS_DIR:-$HOME/.ctf-tools}"
BIN="$TOOLS/bin"
VENV="${CTF_PWN_VENV:-$HOME/.ctf-pwn-venv}"
mkdir -p "$BIN"

log()  { printf '\033[1;34m▸\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m!\033[0m %s\n' "$*" >&2; }

add_path() {
  local p="$1"
  if [ -n "${GITHUB_PATH:-}" ]; then echo "$p" >> "$GITHUB_PATH"; fi
  case ":$PATH:" in *":$p:"*) ;; *) PATH="$p:$PATH" ;; esac
  export PATH
}
add_path "$BIN"

if command -v apt-get >/dev/null 2>&1 && [ "${CTF_SKIP_APT:-0}" != "1" ]; then
  log "apt 패키지"
  sudo apt-get update -qq || warn "apt update 실패"
  pkgs="gdb gdb-multiarch patchelf binutils gcc g++ make python3-dev python3-venv \
        file unzip xxd netcat-openbsd socat ruby-full libc6-dbg strace ltrace"
  # shellcheck disable=SC2086
  if ! sudo apt-get install -y -qq --no-install-recommends $pkgs >/dev/null; then
    for p in $pkgs; do
      sudo apt-get install -y -qq --no-install-recommends "$p" >/dev/null 2>&1 \
        || warn "apt 패키지 없음: $p"
    done
  fi
fi

log "venv / pip 동기화"
SYS_PY="$(command -v python3)"
want_ver="$("$SYS_PY" -c 'import sys;print("%d.%d"%sys.version_info[:2])')"
have_ver="$("$VENV/bin/python" -c 'import sys;print("%d.%d"%sys.version_info[:2])' 2>/dev/null || true)"
if [ "$want_ver" != "$have_ver" ]; then
  rm -rf "$VENV"
  "$SYS_PY" -m venv "$VENV"
fi
add_path "$VENV/bin"
"$VENV/bin/python" -m pip install -q --disable-pip-version-check --upgrade pip wheel setuptools
"$VENV/bin/python" -m pip install -q --disable-pip-version-check -r requirements-pwn.txt

command -v one_gadget >/dev/null 2>&1 || { gem install --no-document one_gadget >/dev/null 2>&1 || warn "one_gadget 설치 실패"; }

# gdb 플러그인(선택): INSTALL_PWNDBG=1
if [ "${INSTALL_PWNDBG:-0}" = "1" ]; then
  if [ ! -d "$TOOLS/pwndbg/.git" ]; then
    git clone -q --depth 1 https://github.com/pwndbg/pwndbg "$TOOLS/pwndbg" || warn "pwndbg clone 실패"
  fi
  ( cd "$TOOLS/pwndbg" && ./setup.sh >/dev/null 2>&1 ) || warn "pwndbg setup 실패"
fi

log "버전 확인"
python3 -c "import importlib.metadata as m; print('pwntools', m.version('pwntools'))" || warn "pwntools import 실패"
ls /usr/lib/debug 2>/dev/null | head -3 || true
