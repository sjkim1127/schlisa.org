#!/usr/bin/env bash
# web 프로필: 퍼징/디렉터리 탐색 + 헤드리스 브라우저(봇/XSS/DOM) + JWT
set -uo pipefail
. "$(dirname "$0")/../lib.sh"
log "web 프로필"

apt_install sqlmap whatweb nikto nmap ffuf gobuster nodejs npm php-cli \
  default-mysql-client postgresql-client redis-tools jq

pip_pkgs requests httpx beautifulsoup4 lxml html5lib pyjwt flask aiohttp \
  websockets mitmproxy arjun

# 헤드리스 브라우저 (봇 문제, 클라이언트 사이드)
pip_install playwright
python3 -m playwright install --with-deps chromium >/dev/null 2>&1 \
  || warn "playwright chromium 설치 실패"

# JWT 공격 도구
clone_tool https://github.com/ticarpi/jwt_tool jwt_tool >/dev/null 2>&1 || true

for c in ffuf gobuster sqlmap nikto whatweb php curl jq; do
  need "$c" && echo "  ok   $c" || warn "$c 없음"
done
[ -f "$TOOLS/jwt_tool/jwt_tool.py" ] && echo "  ok   jwt_tool"
python3 -c "import playwright; print('  ok   playwright')" || warn "playwright import 실패"
