#!/usr/bin/env bash
# CTFd API 헬퍼 (ctf.schlisa.org/ctfd)
#
# 토큰은 환경변수 CTFD_TOKEN 에서만 읽습니다. 절대 repo 에 커밋하지 마세요.
#   export CTFD_TOKEN='ctfd_...'
#   ./scripts/ctfd.sh chals
#
# GitHub Actions 에서는 secrets.CTFD_TOKEN 으로 주입됩니다.
set -euo pipefail

BASE="${CTFD_URL:-https://ctf.schlisa.org/ctfd}"
: "${CTFD_TOKEN:?CTFD_TOKEN 환경변수가 필요합니다 (export CTFD_TOKEN=... 또는 GitHub secret)}"
BASE="${BASE%/}"

umask 077
HDR="$(mktemp)"
trap 'rm -f "$HDR"' EXIT
printf 'Authorization: Token %s\n' "$CTFD_TOKEN" > "$HDR"

api() { # method path [json-body]
  local method="$1" path="$2" body="${3:-}"
  if [ -n "$body" ]; then
    curl -sS --fail-with-body -X "$method" -H @"$HDR" \
      -H 'Content-Type: application/json' -d "$body" "$BASE/api/v1$path"
  else
    curl -sS --fail-with-body -X "$method" -H @"$HDR" \
      -H 'Content-Type: application/json' "$BASE/api/v1$path"
  fi
}

usage() {
  cat <<'EOF'
usage: ./scripts/ctfd.sh <command>

  me                       내 계정/팀 확인
  chals                    문제 목록 (id, 분야, 점수, 이름)
  chal <id>                문제 상세
  files <id>               문제 첨부파일 목록
  dl <id> [dir]            첨부파일 다운로드 (기본 challenges/<id>)
  submit <id> <flag>       플래그 제출
  scoreboard               스코어보드
EOF
}

cmd="${1:-}"
shift 2>/dev/null || true

case "$cmd" in
  me)
    api GET /users/me | jq .
    ;;
  chals)
    api GET /challenges \
      | jq -r '.data[] | [.id, .category, (.value|tostring), .name] | @tsv' \
      | sort -t$'\t' -k2,2 -k3,3nr \
      | column -t -s $'\t' 2>/dev/null || true
    ;;
  chal)
    [ -n "${1:-}" ] || { usage; exit 1; }
    api GET "/challenges/$1" | jq .
    ;;
  files)
    [ -n "${1:-}" ] || { usage; exit 1; }
    api GET "/challenges/$1/files" \
      | jq -r '.data[] | [.id, .name, (.url // "")] | @tsv'
    ;;
  dl)
    [ -n "${1:-}" ] || { usage; exit 1; }
    dir="${2:-notes/attachments/$1}"
    mkdir -p "$dir"
    api GET "/challenges/$1/files" \
      | jq -r '.data[] | [(.name), (.url // empty)] | @tsv' \
      | while IFS=$'\t' read -r name url; do
          [ -n "$url" ] || continue
          case "$url" in http*) ;; *) url="$BASE$url" ;; esac
          out="$dir/$(basename "$name")"
          if curl -sS --fail -H @"$HDR" -H 'Content-Type: application/json' -o "$out" "$url"; then
            echo "  saved $out"
          else
            echo "  FAIL  $name" >&2
          fi
        done
    ;;
  submit)
    [ -n "${1:-}" ] && [ -n "${2:-}" ] || { usage; exit 1; }
    body="$(jq -nc --arg c "$1" --arg f "$2" '{challenge_id: ($c|tonumber), submission: $f}')"
    api POST /challenges/attempt "$body" | jq .
    ;;
  scoreboard)
    api GET /scoreboard | jq -r '.data[] | [.pos, .name, (.score|tostring)] | @tsv'
    ;;
  ""|-h|--help|help)
    usage
    ;;
  *)
    echo "알 수 없는 명령: $cmd" >&2; usage; exit 1
    ;;
esac
