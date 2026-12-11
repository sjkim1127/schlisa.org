#!/usr/bin/env bash
# crypto 프로필: 정수론/격자/대칭·공개키/자동 RSA 공격
# SageMath 는 1.5GB+ 라 이미지에 넣지 않습니다 — 아래 주석 참고 (docker)
set -uo pipefail
. "$(dirname "$0")/../lib.sh"
log "crypto 프로필"

apt_install pari-gp gmp-ecm yafu libgmp-dev libmpfr-dev libmpc-dev python3-dev

pip_install pycryptodome pycryptodomex gmpy2 fpylll sympy ecdsa cryptography \
  hashpumpy galois factordb-python pwntools

# 자동 RSA 공격 모음
if clone_tool https://github.com/RsaCtfTool/RsaCtfTool RsaCtfTool; then
  python3 -m pip install -q -r "$TOOLS/RsaCtfTool/requirements.txt" 2>/dev/null \
    || warn "RsaCtfTool requirements 실패"
fi

echo "  안내: Sage 가 필요하면 -> ./ctf run --cmd \"docker run --rm -v \$PWD:/w -w /w sagemath/sagemath sage solve.sage\""
for c in gp ecm yafu; do need "$c" && echo "  ok   $c" || warn "$c 없음"; done
python3 -c "import gmpy2, fpylll, sympy; print('  ok   gmpy2/fpylll/sympy')" 2>/dev/null || true
