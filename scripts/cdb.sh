#!/usr/bin/env bash
# cdb(WinDbg 콘솔) 래퍼 — Windows 러너 전용
#   ./ctf run --os windows-latest --script scripts/cdb.sh --args "..."  는 지원하지 않으므로
#   ./ctf run --os windows-latest --cmd "bash scripts/cdb.sh x64 -c 'g;q' out/target.exe"
#
# usage: cdb.sh [x64|x86] <cdb 인자...>
set -uo pipefail

arch="x64"
case "${1:-}" in x64|x86) arch="$1"; shift ;; esac

root="/c/Program Files (x86)/Windows Kits/10/Debuggers/$arch"
cdb="$root/cdb.exe"
[ -f "$cdb" ] || { echo "cdb.exe 없음: $cdb" >&2; exit 127; }

# 기호 서버 캐시 (MS 심볼 다운로드는 첫 실행이 느림)
export _NT_SYMBOL_PATH="${_NT_SYMBOL_PATH:-srv*C:\\symbols*https://msdl.microsoft.com/download/symbols}"
exec "$cdb" "$@"
