#!/usr/bin/env bash
# 프로필 공통 헬퍼 — source 해서 사용
export DEBIAN_FRONTEND=noninteractive
TOOLS="${CTF_TOOLS_DIR:-$HOME/.ctf-tools}"
BIN="$TOOLS/bin"
VENV="${CTF_VENV:-$HOME/.ctf-venv}"
mkdir -p "$BIN"
export PATH="$BIN:$VENV/bin:$PATH"

log()  { printf '\033[1;34m▸\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m!\033[0m %s\n' "$*" >&2; }
need() { command -v "$1" >/dev/null 2>&1; }

apt_install() {
  local pkgs="$*"
  [ -n "$pkgs" ] || return 0
  sudo apt-get install -y -qq --no-install-recommends $pkgs >/dev/null 2>&1 && return 0
  local p
  for p in $pkgs; do
    sudo apt-get install -y -qq --no-install-recommends "$p" >/dev/null 2>&1 \
      || warn "apt 없음: $p"
  done
}

pip_install() {
  python3 -m pip install -q --disable-pip-version-check "$@" 2>/dev/null \
    || warn "pip 실패: $*"
}

clone_tool() { # repo-url name
  local url="$1" name="$2"
  if [ ! -d "$TOOLS/$name/.git" ]; then
    git clone -q --depth 1 "$url" "$TOOLS/$name" || { warn "clone 실패: $name"; return 1; }
  fi
}
