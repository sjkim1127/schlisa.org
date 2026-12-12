import hashlib,struct
t=open('/Users/sjkim1127/schlisa.org/reversing/kinetic-vault/files/vault.enc').read().split('\n')
d=dict(x.split('=',1) for x in t[1].split(';')); 
salt=bytes.fromhex(d['salt']); ct=bytes.fromhex(t[3].split('=')[1]); ver=t[2].split('=')[1]
for pw in ['PRISM-ORBIT-GLIDE']:
  dk=hashlib.pbkdf2_hmac('sha256',pw.encode(),salt,200000,32)
  ks=b''.join(hashlib.sha256(dk+struct.pack('<I',i)).digest() for i in range(len(ct)//32+1))
  pt=bytes(a^b for a,b in zip(ct,ks)); print(pt, hashlib.sha256(pt).hexdigest()[:16], hashlib.sha256(dk).hexdigest()[:16], ver)
