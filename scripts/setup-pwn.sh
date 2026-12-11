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
        file unzip xxd netcat-openbsd socat ruby-full libc6-dbg strace ltrace \
        checksec"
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

# gdb 플러그인: GEF(단일 파일) + pwndbg(기본 설치, INSTALL_PWNDBG=0 으로 끔)
if [ ! -f "$BIN/gef.py" ]; then
  curl -fsSL --retry 2 --max-time 60 \
    https://raw.githubusercontent.com/hugsy/gef/main/gef.py -o "$BIN/gef.py" \
    || warn "gef.py 다운로드 실패"
fi

install_pwndbg() {
  [ "${INSTALL_PWNDBG:-1}" = "1" ] || { log "pwndbg: 건너뜀"; return 0; }
  local dir="$TOOLS/pwndbg"
  if [ ! -d "$dir/.git" ]; then
    git clone -q --depth 1 https://github.com/pwndbg/pwndbg "$dir" \
      || { warn "pwndbg clone 실패"; return 0; }
  fi
  # venv 를 캐시 안($TOOLS)에 두어 다음 실행에서 재사용
  if PWNDBG_VENV_PATH="$TOOLS/pwndbg-venv" timeout 240 bash -c "cd '$dir' && ./setup.sh" \
      >/tmp/pwndbg.log 2>&1; then
    log "pwndbg 준비 완료"
  else
    warn "pwndbg setup 실패 (계속 진행)"
    tail -3 /tmp/pwndbg.log | sed 's/^/    /' >&2
  fi
}
install_pwndbg

log "버전 확인"
python3 -c "import importlib.metadata as m; print('pwntools', m.version('pwntools'))" || warn "pwntools import 실패"
for c in ROPgadget checksec one_gadget gef.py; do
  if [ "$c" = "gef.py" ]; then
    [ -f "$BIN/gef.py" ] && echo "  ok   gef.py" || warn "gef.py 없음"
  else
    command -v "$c" >/dev/null && echo "  ok   $c" || warn "$c 없음"
  fi
done
ls /usr/lib/debug 2>/dev/null | head -3 || true
