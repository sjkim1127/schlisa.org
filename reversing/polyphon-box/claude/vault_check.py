# usage: python3 -I vault_check.py <vault.enc> PASSWORD [PASSWORD ...]
# key = PBKDF2-HMAC-SHA256(pw, salt, iter, 32); ks = SHA256(key || ctr_le32); pt = ct ^ ks; ok if pt starts with LISATHON{
import sys,hashlib
def parse(p):
    kv={}
    for line in open(p).read().split('\n'):
        for part in line.split(';'):
            if '=' in part: k,v=part.split('=',1); kv[k.strip()]=v.strip()
    return kv
def dec(kv,pw):
    salt=bytes.fromhex(kv['salt']); it=int(kv['iter']); ct=bytes.fromhex(kv['ciphertext_hex'])
    key=hashlib.pbkdf2_hmac('sha256',pw.encode(),salt,it,32); ks=b'';c=0
    while len(ks)<len(ct): ks+=hashlib.sha256(key+c.to_bytes(4,'little')).digest(); c+=1
    return bytes(a^b for a,b in zip(ct,ks))
kv=parse(sys.argv[1])
for pw in sys.argv[2:]:
    pt=dec(kv,pw); print(pw, 'HIT' if pt.startswith(b'LISATHON{') else 'no', pt if pt.startswith(b'LISATHON{') else '')
