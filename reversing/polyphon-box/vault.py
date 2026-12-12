#!/usr/bin/env python3
"""usage: vault.py 'COMP:CAT|COMP:CAT|COMP:CAT|COMP:CAT' [vault.enc]  -> prints plaintext if it looks right"""
import sys,hashlib,struct
def open_vault(pw,path='files/vault.enc'):
    kv={}
    for line in open(path).read().splitlines()[1:]:
        for part in line.split(';'):
            if '=' in part:
                k,v=part.split('=',1);kv[k]=v
    salt=bytes.fromhex(kv['salt']);it=int(kv['iter']);ct=bytes.fromhex(kv['ciphertext_hex'])
    dk=hashlib.pbkdf2_hmac('sha256',pw.encode(),salt,it)
    ks=b''.join(hashlib.sha256(dk+struct.pack('<I',i)).digest() for i in range(len(ct)//32+1))
    pt=bytes(a^b for a,b in zip(ct,ks))
    return pt,kv,dk
if __name__=='__main__':
    pt,kv,dk=open_vault(sys.argv[1],*(sys.argv[2:3]))
    ok=pt.startswith(b'LISATHON{')
    print('OK' if ok else 'WRONG passphrase',pt if ok else '')
    sys.exit(0 if ok else 1)
