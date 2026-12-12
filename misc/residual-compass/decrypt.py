import hashlib,re,struct,sys
txt=open('files/vault.enc').read()
kv=dict(re.findall(r'(\w+)=([^;\n]+)',txt))
salt=bytes.fromhex(kv['salt']);ct=bytes.fromhex(kv['ciphertext_hex'])
pw=(sys.argv[1] if len(sys.argv)>1 else 'LATENT-VECTOR-COSINE')
dk=hashlib.pbkdf2_hmac('sha256',pw.encode(),salt,int(kv['iter']))
ks=b''.join(hashlib.sha256(dk+struct.pack('<I',i)).digest() for i in range(len(ct)//32+1))
pt=bytes(a^b for a,b in zip(ct,ks))
print(pt, hashlib.sha256(pt).hexdigest()[:16], kv['verify_sha256_16'])
