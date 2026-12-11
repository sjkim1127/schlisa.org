#!/usr/bin/env bash
# crypto 프로필: 정수론/격자/대칭·공개키/자동 RSA 공격
# SageMath 는 1.5GB+ 라 이미지에 넣지 않습니다 — 아래 주석 참고 (docker)
set -uo pipefail
. "$(dirname "$0")/../lib.sh"
log "crypto 프로필"

apt_install pari-gp gmp-ecm msieve libgmp-dev libmpfr-dev libmpc-dev python3-dev

# cysignals/cython 을 먼저 넣어야 fpylll import 가 됩니다 (캐시된 venv 에서 누락된 적 있음)
pip_pkgs cython cysignals pycryptodome pycryptodomex gmpy2 fpylll sympy ecdsa \
  cryptography hashpumpy galois factordb-python pwntools cvc5 bitwuzla

# 자동 RSA 공격 모음
if clone_tool https://github.com/RsaCtfTool/RsaCtfTool RsaCtfTool; then
  python3 -m pip install -q -r "$TOOLS/RsaCtfTool/requirements.txt" 2>/dev/null \
    || warn "RsaCtfTool requirements 실패"
  # venv/bin 이 PATH 에 있으므로 래퍼를 만들어 어디서든 RsaCtfTool 로 호출
  cat > "$VENV/bin/RsaCtfTool" <<EOF
#!/usr/bin/env bash
exec python3 "$TOOLS/RsaCtfTool/RsaCtfTool.py" "\$@"
EOF
  chmod +x "$VENV/bin/RsaCtfTool"
fi

echo "  안내: Sage 가 필요하면 -> ./ctf run --cmd \"docker run --rm -v \$PWD:/w -w /w sagemath/sagemath sage solve.sage\""
echo "        CyberChef 는 웹 UI — docker run -p 8080:80 mpepping/cyberchef"
for c in gp ecm msieve; do need "$c" && echo "  ok   $c" || warn "$c 없음"; done
python3 -c "import gmpy2, fpylll, sympy; print('  ok   gmpy2/fpylll/sympy')" \
  || warn "gmpy2/fpylll/sympy import 실패"
for s in cvc5 bitwuzla; do
  python3 -c "import $s" 2>/dev/null && echo "  ok   $s" || warn "$s 없음"
done
