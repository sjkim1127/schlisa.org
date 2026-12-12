exec(open("t4.py").read().split("def gen():")[0])
import itertools
ws=["🦆","🦆🦆","🦆 🦆","🦆,🦆","오리","오리오리","duck","🐤","🐥","🦢","꽥","꽥꽥","DUCK","Duck","d","z","dz","d u c k","d,z"]
base=[]
for w in ws:
    b=w.encode()
    base+= [(f"{w}|pad",b.ljust(32,b"\0")[:32]),(f"{w}|rep",(b*40)[:32]),(f"{w}|sha",hashlib.sha256(b).digest()),(f"{w}|sha3",hashlib.sha3_256(b).digest()),(f"{w}|shake",hashlib.shake_256(b).digest(32)),(f"{w}|rpad",b.rjust(32,b"\0")[:32])]
# 두 마리: 같은 이모지 2개를 각각 d, z 로
print("후보",len(base)); t0=time.time(); hit=0; cnt=0
for (la,a),(lb,b) in itertools.product(base,base):
    ek,dk=ML_KEM_768.key_derive(a+b); K=ML_KEM_768.decaps(dk,k); cnt+=1
    if check(K,f"d={la} z={lb}"): hit+=1
# 64바이트 단일 문자열 시드
for w in ws:
    b=w.encode()
    for nm,s in (("sha512",hashlib.sha512(b).digest()),("shake64",hashlib.shake_256(b).digest(64)),("rep64",(b*80)[:64]),("pad64",b.ljust(64,b"\0")[:64])):
        ek,dk=ML_KEM_768.key_derive(s); K=ML_KEM_768.decaps(dk,k); cnt+=1
        if check(K,f"64B {w}|{nm}"): hit+=1
print("done",cnt,"%.0fs"%(time.time()-t0),"hits",hit)
