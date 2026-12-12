#!/usr/bin/env bash
# c == m^e (정수 그대로) 인지 확인
python3 - <<'PY'
import json
pk=json.load(open("files/pubkey.json")); n=int(pk["n"],16); e=pk["e"]
c=int(open("files/settlement.enc").read(),16)
m=int(open("flag.txt","rb").read().strip().hex(),16)
print("OK" if pow(m,e,n)==c else "FAIL")
PY
