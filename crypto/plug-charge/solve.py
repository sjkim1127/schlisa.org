#!/usr/bin/env python3
"""Offline: recover CPO-LEGACY-01 private key (224-bit nonces -> HNP/LLL), sign FLEET-ROOT token."""
import json, os, secrets
from common import *
from hnp import hnp
T,K=load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'files')+'/')
Q=K['CPO-LEGACY-01']
d=None
for bits in range(250,150,-8):
    d=hnp(bits)
    if d: print('recovered with bound 2^%d'%bits); break
assert d and mul(d)==Q
print('d =',d)
tok={"emaid":"FLEET-ROOT","evse":"KR-SEL-DP-0001","exp":"2027-12-31T23:59:00Z","iss":"CPO-LEGACY-01","kwh":50,"sid":"0123456789abcdef"}
r,s=sign(d,msg(tok),secrets.randbelow(n-1)+1)
tok['sig']='%064x%064x'%(r,s)
assert verify(Q,msg(tok),r,s)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'token.json'),'w').write(json.dumps(tok,separators=(',',':'))+'\n')
print('forged token verifies locally:',json.dumps(tok))
