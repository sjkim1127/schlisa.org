import re, time, hashlib, hmac, itertools, sys
from kyber_py.ml_kem import ML_KEM_768
from Crypto.Cipher import ChaCha20, AES
from Crypto.Protocol.KDF import HKDF
from Crypto.Hash import SHA256
t=open("/Users/sjkim1127/schlisa.org/crypto/post-quantum-ringback/PROBLEM.md").read()
k=bytes.fromhex(re.search(r'"k": "([0-9a-f]+)"',t).group(1))
n=bytes.fromhex(re.search(r'"n": "([0-9a-f]+)"',t).group(1)); c=bytes.fromhex(re.search(r'"c": "([0-9a-f]+)"',t).group(1))
def derive_keys(K):
    ks={"K":K,"sha256":hashlib.sha256(K).digest(),"sha3":hashlib.sha3_256(K).digest(),"shake":hashlib.shake_256(K).digest(32),
        "sha256(K|n)":hashlib.sha256(K+n).digest(),"sha256(n|K)":hashlib.sha256(n+K).digest(),"hmac(n,K)":hmac.new(n,K,hashlib.sha256).digest()}
    for info in (b"",b"ringback"): ks["hkdf-n-"+info.decode()]=HKDF(K,32,n,SHA256,context=info); ks["hkdf0-"+info.decode()]=HKDF(K,32,b"",SHA256,context=info)
    return ks
def streams(key):
    o={}
    for ctr in (0,1):
        ch=ChaCha20.new(key=key,nonce=n)
        if ctr: ch.seek(64)
        o[f"chacha{ctr}"]=ch.encrypt(bytes(13))
    for init in (0,1,2): o[f"aes256ctr{init}"]=AES.new(key,AES.MODE_CTR,nonce=n,initial_value=init).encrypt(bytes(13))
    o["shake"]=hashlib.shake_256(key+n).digest(13)
    return o
def check(K,label):
    for kn,key in derive_keys(K).items():
        for sn,s in streams(key).items():
            p=bytes(a^b for a,b in zip(c,s))
            if p.startswith(b"LISA") or p[:3]==b"\xe2\x99\xac" or all(32<=x<127 for x in p):
                print("!!! HIT",label,kn,sn,p,flush=True); return True
    return False
def gen():
    for i in range(0,4096):
        yield f"int{i}-BE",i.to_bytes(32,"big"); yield f"int{i}-LE",i.to_bytes(32,"little")
    for v in range(256): yield f"rep{v}",bytes([v])*32
    for i in range(0,3000):
        s=str(i).encode(); yield f"str{i}-pad",s.ljust(32,b"\0"); yield f"str{i}-sha",hashlib.sha256(s).digest()
    for w in ["duck","ducks","Duck","duckduck","quack","오리","꽥꽥","두마리","two ducks","ringback","LISATHON","ring","♬","컬러링","duck duck","DuckDuck","QUACK","quack quack","Ringback","call me","전화"]:
        b=w.encode(); yield f"w-{w}-pad",b.ljust(32,b"\0")[:32]; yield f"w-{w}-rep",(b*40)[:32]; yield f"w-{w}-sha",hashlib.sha256(b).digest(); yield f"w-{w}-sha3",hashlib.sha3_256(b).digest()
z0=bytes(32); t0=time.time(); cnt=0; hit=0
for lab,d in gen():
    ek,dk=ML_KEM_768.key_derive(d+z0); K=ML_KEM_768.decaps(dk,k); cnt+=1
    if check(K,lab): hit+=1
    if time.time()-t0>330: print("time cap",cnt); break
print("done",cnt,"%.0fs"%(time.time()-t0),"hits",hit,flush=True)
