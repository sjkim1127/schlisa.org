#!/usr/bin/env bash
# rev 프로필: angr / kuna / fission / (선택) ghidra + 크로스 아키텍처 실행 도구
#
# 캐시 대상 경로 (workflow 의 actions/cache 와 짝):
#   $HOME/.ctf-venv    ← python 패키지 (angr, z3, pwntools ...)
#   $HOME/.ctf-tools   ← kuna, fission, ghidra 바이너리
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
# shellcheck disable=SC1091
. tools/versions.env

TOOLS="${CTF_TOOLS_DIR:-$HOME/.ctf-tools}"
BIN="$TOOLS/bin"
VENV="${CTF_VENV:-$HOME/.ctf-venv}"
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

# ---------------------------------------------------------------- python venv
SYS_PY="$(command -v python3)"
want_ver="$("$SYS_PY" -c 'import sys;print("%d.%d"%sys.version_info[:2])')"
have_ver="$("$VENV/bin/python" -c 'import sys;print("%d.%d"%sys.version_info[:2])' 2>/dev/null || true)"

if ! "$SYS_PY" -c 'import ensurepip' >/dev/null 2>&1 && command -v apt-get >/dev/null 2>&1; then
  sudo apt-get update -qq || true
  sudo apt-get install -y -qq python3-venv python3-dev python3-pip >/dev/null 2>&1 || warn "python3-venv 설치 실패"
fi

if [ "$want_ver" != "$have_ver" ]; then
  log "venv 생성/재생성 (python $want_ver)"
  rm -rf "$VENV"
  "$SYS_PY" -m venv "$VENV"
fi
add_path "$VENV/bin"

log "pip 동기화 (angr 등)"
"$VENV/bin/python" -m pip install -q --disable-pip-version-check --upgrade pip wheel setuptools
"$VENV/bin/python" -m pip install -q --disable-pip-version-check -r requirements-rev.txt

if [ -f requirements-rev-optional.txt ]; then
  while read -r pkg; do
    case "${pkg:-}" in ''|\#*) continue ;; esac
    "$VENV/bin/python" -m pip install -q --disable-pip-version-check "$pkg" \
      || warn "선택 패키지 실패(무시): $pkg"
  done < requirements-rev-optional.txt
fi

# ---------------------------------------------------------------- apt
if command -v apt-get >/dev/null 2>&1 && [ "${CTF_SKIP_APT:-0}" != "1" ]; then
  log "apt 패키지"
  sudo apt-get update -qq || warn "apt update 실패"
  pkgs="file binutils patchelf gdb gdb-multiarch qemu-user-static \
        netcat-openbsd socat unzip xxd jq binwalk upx-ucl radare2 \
        ruby-full openjdk-21-jdk-headless wabt apktool uefitool \
        squashfs-tools qemu-system-arm strace ltrace"
  # shellcheck disable=SC2086
  if ! sudo apt-get install -y -qq --no-install-recommends $pkgs >/dev/null; then
    for p in $pkgs; do
      sudo apt-get install -y -qq --no-install-recommends "$p" >/dev/null 2>&1 \
        || warn "apt 패키지 없음: $p"
    done
  fi
fi

# ---------------------------------------------------------------- kuna
install_kuna() {
  local exe="$BIN/kuna"
  if [ -x "$exe" ]; then
    log "kuna: 캐시 사용 ($("$exe" --version 2>/dev/null | head -1 || true))"
    return 0
  fi
  log "kuna ${KUNA_VERSION} 설치"
  local tmp url src
  tmp="$(mktemp -d)"
  url="https://github.com/Noelo-Lab/kuna/releases/download/${KUNA_VERSION}/kuna-${KUNA_VERSION}-linux-x86_64.tar.gz"
  if curl -fsSL --retry 3 --max-time 300 "$url" -o "$tmp/kuna.tgz"; then
    tar -xzf "$tmp/kuna.tgz" -C "$tmp"
    src="$(find "$tmp" -type f -name 'kuna' | head -1)" || true
    if [ -n "${src:-}" ]; then
      install -m 0755 "$src" "$exe"
    else
      warn "kuna 바이너리를 찾지 못함"
    fi
  else
    warn "kuna 다운로드 실패 (계속 진행)"
  fi
  rm -rf "$tmp"
}

# ---------------------------------------------------------------- fission
install_fission() {
  local dist="$TOOLS/fission"
  local exe
  exe="$(find "$dist" -type f -name fission_cli 2>/dev/null | head -1)" || true
  if [ -n "${exe:-}" ]; then
    log "fission: 캐시 사용"
    add_path "$(dirname "$exe")"
    ln -sf "$exe" "$BIN/fission_cli"
    return 0
  fi
  log "fission ${FISSION_VERSION} 설치"
  rm -rf "$dist"; mkdir -p "$dist"
  local url="https://github.com/fission-systems/Fission/releases/download/${FISSION_VERSION}/fission-x86_64-unknown-linux-gnu.tar.gz"
  if curl -fsSL --retry 3 --max-time 300 "$url" | tar -xz -C "$dist"; then
    exe="$(find "$dist" -type f -name fission_cli | head -1)" || true
    if [ -n "${exe:-}" ]; then add_path "$(dirname "$exe")"; ln -sf "$exe" "$BIN/fission_cli"; else warn "fission_cli 를 찾지 못함"; fi
  else
    warn "fission 다운로드 실패 (계속 진행)"
  fi
}

# ---------------------------------------------------------------- ghidra
install_ghidra() {
  local gh="$TOOLS/ghidra"
  if [ -x "$gh/support/analyzeHeadless" ]; then
    log "ghidra: 캐시 사용"
    add_path "$gh/support"
    if [ -n "${GITHUB_ENV:-}" ]; then echo "GHIDRA_INSTALL_DIR=$gh" >> "$GITHUB_ENV"; fi
    export GHIDRA_INSTALL_DIR="$gh"
    return 0
  fi
  if [ "${GHIDRA:-0}" != "true" ]; then
    log "ghidra: 건너뜀 (GHIDRA=true 로 켤 수 있음)"
    return 0
  fi

  log "ghidra 다운로드 (최초 1회, ~450MB)"
  local tmp url ok=0
  tmp="$(mktemp -d)"
  if command -v gh >/dev/null 2>&1; then
    gh release download --repo NationalSecurityAgency/ghidra \
      --pattern 'ghidra_*_PUBLIC_*.zip' --dir "$tmp" --clobber >/dev/null 2>&1 && ok=1
  fi
  if [ "$ok" = 0 ]; then
    url="$(curl -fsSL --max-time 60 https://api.github.com/repos/NationalSecurityAgency/ghidra/releases/latest \
      | jq -r '[.assets[].browser_download_url | select(test("ghidra_.*_PUBLIC.*\\.zip$"))] | first // empty' 2>/dev/null)" || true
    if [ -n "${url:-}" ] && curl -fsSL --retry 2 --max-time 900 "$url" -o "$tmp/ghidra.zip"; then ok=1; fi
  fi

  if [ "$ok" = 1 ]; then
    unzip -q "$tmp"/*.zip -d "$tmp"
    mv "$tmp"/ghidra_*_PUBLIC "$gh" 2>/dev/null || true
    if [ -d "$gh" ]; then
      chmod +x "$gh/support/analyzeHeadless" "$gh/ghidraRun" 2>/dev/null || true
      add_path "$gh/support"
      if [ -n "${GITHUB_ENV:-}" ]; then echo "GHIDRA_INSTALL_DIR=$gh" >> "$GITHUB_ENV"; fi
      export GHIDRA_INSTALL_DIR="$gh"
    else
      warn "ghidra 압축 해제 실패"
    fi
  else
    warn "ghidra 다운로드 실패 (계속 진행)"
  fi
  rm -rf "$tmp"
}

install_kuna
install_fission
install_ghidra

# ---------------------------------------------------------------- 특수 포맷
install_jadx() {
  local dir="$TOOLS/jadx" ver="v1.5.7"
  local tmp
  if [ -x "$dir/bin/jadx" ]; then
    ln -sf "$dir/bin/jadx" "$BIN/jadx"
    log "jadx: 캐시 사용"
    return 0
  fi
  tmp="$(mktemp -d)"
  log "jadx ${ver} 설치"
  if curl -fsSL --retry 2 --max-time 300 \
      "https://github.com/skylot/jadx/releases/download/${ver}/jadx-${ver#v}.zip" \
      -o "$tmp/jadx.zip"; then
    mkdir -p "$dir"
    if unzip -q "$tmp/jadx.zip" -d "$dir"; then
      chmod +x "$dir/bin/jadx" 2>/dev/null || true
      [ -x "$dir/bin/jadx" ] && ln -sf "$dir/bin/jadx" "$BIN/jadx"
    else
      warn "jadx 압축 해제 실패"
    fi
  else
    warn "jadx 다운로드 실패"
  fi
  rm -rf "$tmp"
}

install_cfr() {
  local dir="$TOOLS/cfr" ver="0.152"
  local jar="$dir/cfr.jar"
  if [ -f "$jar" ]; then
    log "cfr: 캐시 사용"
  else
    mkdir -p "$dir"
    log "cfr ${ver} 설치"
    curl -fsSL --retry 2 --max-time 120 \
      "https://github.com/leibnitz27/cfr/releases/download/${ver}/cfr-${ver}.jar" \
      -o "$jar" || warn "cfr 다운로드 실패"
  fi
  if [ -f "$jar" ]; then
    cat > "$BIN/cfr" <<EOF
#!/usr/bin/env bash
exec java -jar "$jar" "\$@"
EOF
    chmod +x "$BIN/cfr"
  fi
}

install_ilspy() {
  if command -v ilspycmd >/dev/null 2>&1; then
    log "ilspycmd: 캐시 사용"
    return 0
  fi
  if ! command -v dotnet >/dev/null 2>&1; then
    warn "dotnet 없음 — ilspycmd 생략 (.NET 문제는 dncil/dnfile 로 대체)"
    return 0
  fi
  log "ilspycmd 설치 (dotnet tool)"
  dotnet tool install --tool-path "$BIN" ilspycmd >/tmp/ilspy.log 2>&1 \
    || dotnet tool update --tool-path "$BIN" ilspycmd >>/tmp/ilspy.log 2>&1 \
    || { warn "ilspycmd 설치 실패"; tail -3 /tmp/ilspy.log | sed 's/^/    /' >&2; }
}

install_jadx
install_cfr
install_ilspy

# ---------------------------------------------------------------- 확인
log "버전 확인"
python3 -c 'import angr; print("angr", angr.__version__)' || warn "angr import 실패"
python3 -c 'import z3; print("z3", z3.get_version_string())' || warn "z3 import 실패"
python3 -c 'import pwn; print("pwntools", pwn.__version__)' 2>/dev/null || python3 -c 'import importlib.metadata as m; print("pwntools", m.version("pwntools"))' || warn "pwntools import 실패"
for m in lief frida floss capa miasm xdis; do
  python3 -c "import $m" 2>/dev/null && echo "  ok   $m" || warn "$m import 실패"
done
command -v pyinstxtractor-ng >/dev/null && echo "  ok   pyinstxtractor-ng" || warn "pyinstxtractor-ng 없음"
command -v kuna        >/dev/null && kuna --version 2>&1 | head -1 || warn "kuna 없음"
command -v fission_cli >/dev/null && fission_cli --version 2>&1 | head -1 || warn "fission_cli 없음"
for c in jadx cfr wasm2wat apktool uefitool unsquashfs qemu-arm-static; do
  command -v "$c" >/dev/null && echo "  ok   $c" || warn "$c 없음"
done
[ -n "${GHIDRA_INSTALL_DIR:-}" ] && echo "ghidra $GHIDRA_INSTALL_DIR" || true
echo "  참고: Detect It Easy 는 리눅스 배포 바이너리가 없어 rabin2 -I / capa 로 대체"
