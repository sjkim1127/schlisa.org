#!/usr/bin/env python3
import hashlib, struct, re
t=open('files/vault.enc').read()
salt=bytes.fromhex(re.search(r'salt=([0-9a-f]+)',t)[1])
it=int(re.search(r'iter=(\d+)',t)[1])
ct=bytes.fromhex(re.search(r'ciphertext_hex=([0-9a-f]+)',t)[1])
ver=re.search(r'verify_sha256_16=([0-9a-f]+)',t)[1]
pw=b'PRISM-ORBIT-GLIDE'
dk=hashlib.pbkdf2_hmac('sha256',pw,salt,it)
ks=b''.join(hashlib.sha256(dk+struct.pack('<I',i)).digest() for i in range(len(ct)//32+1))
pt=bytes(a^b for a,b in zip(ct,ks))
print(pt.decode(), hashlib.sha256(pt).hexdigest()[:16]==ver or hashlib.sha256(dk).hexdigest()[:16]==ver)
