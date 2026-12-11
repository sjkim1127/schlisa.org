#!/usr/bin/env bash
# 분야별 툴박스: rev 베이스 + 선택 프로필(web, forensics, crypto, auto, ai)
#   PROFILES="web,forensics,crypto,auto" bash scripts/setup-kit.sh
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
# shellcheck disable=SC1091
. tools/versions.env

log()  { printf '\033[1;34m▸\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m!\033[0m %s\n' "$*" >&2; }

log "베이스(rev) 설치"
if ! bash scripts/setup-rev.sh; then
  warn "rev 베이스 실패 — 이후 프로필은 계속 시도"
fi

PROFILES="${PROFILES:-web,forensics,crypto,auto}"
for p in ${PROFILES//,/ }; do
  [ -n "$p" ] || continue
  f="scripts/profiles/$p.sh"
  if [ -f "$f" ]; then
    log "프로필: $p"
    bash "$f" || warn "프로필 실패: $p (계속)"
  else
    warn "알 수 없는 프로필: $p (사용 가능: web, forensics, crypto, auto, ai)"
  fi
done

log "완료"
