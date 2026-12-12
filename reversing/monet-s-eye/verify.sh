#!/usr/bin/env bash
# End-to-end check: derive the 24 choices from the data, then (1) ask the real vault tool on the x86 VM
# whether the cards are accepted (~2 s oracle), (2) with FULL=1 run the 2^35 SHA-256 time lock and
# compare the opened label against flag.txt.   Needs: python3+numpy, ssh alias ctf-vm (x86-64 Linux).
set -euo pipefail
cd "$(dirname "$0")"
PY=${PY:-python3}
CH=$($PY solve.py 2>/dev/null)
echo "choices: $CH"
[ ${#CH} -eq 24 ]
RD=work/monet-verify
ssh ctf-vm "mkdir -p ~/$RD" && scp -q files/monets_eye/{lumen-vault,swatches.lum,label.vault} ctf-vm:$RD/
ssh ctf-vm "chmod +x ~/$RD/lumen-vault"
WRONG="$(echo "$CH" | sed 's/^./Z/;s/Z/'"$( [ ${CH:0:1} = A ] && echo B || echo A)"'/')"
echo "wrong cards ($WRONG):"; ssh ctf-vm "cd ~/$RD && ./lumen-vault open swatches.lum label.vault $WRONG" || true
echo "derived cards (kill after acceptance message):"
ssh ctf-vm "cd ~/$RD && timeout 6 ./lumen-vault open swatches.lum label.vault $CH" 2>&1 | head -3 || true
if [ "${FULL:-0}" = 1 ]; then
  OUT=$(ssh ctf-vm "cd ~/$RD && ./lumen-vault open swatches.lum label.vault $CH" | tr '\r' '\n' | tail -3)
  echo "$OUT"
  grep -qF "$(cat flag.txt)" <<<"$OUT" && echo "FLAG MATCHES flag.txt"
fi
