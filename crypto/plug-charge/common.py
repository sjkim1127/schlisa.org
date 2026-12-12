import json, hashlib
p=0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff
a=p-3
n=0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551
G=(0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296,0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5)
def add(P,Q):
    if P is None: return Q
    if Q is None: return P
    if P[0]==Q[0]:
        if (P[1]+Q[1])%p==0: return None
        l=(3*P[0]*P[0]+a)*pow(2*P[1],-1,p)%p
    else:
        l=(Q[1]-P[1])*pow(Q[0]-P[0],-1,p)%p
    x=(l*l-P[0]-Q[0])%p
    return (x,(l*(P[0]-x)-P[1])%p)
def mul(k,P=G):
    R=None
    while k:
        if k&1: R=add(R,P)
        P=add(P,P); k>>=1
    return R
def msg(t):
    return ("v2g.auth.v1\niss=%s\nevse=%s\nemaid=%s\nkwh=%s\nexp=%s\nsid=%s"%(t['iss'],t['evse'],t['emaid'],t['kwh'],t['exp'],t['sid'])).encode()
def H(m): return int.from_bytes(hashlib.sha256(m).digest(),'big')%n
def sign(d,m,k):
    r=mul(k)[0]%n
    s=pow(k,-1,n)*(H(m)+r*d)%n
    return r,s
def verify(Q,m,r,s):
    if not(0<r<n and 0<s<n): return False
    w=pow(s,-1,n)
    X=add(mul(H(m)*w%n),mul(r*w%n,Q))
    return X is not None and X[0]%n==r
def pub(hexs):
    b=bytes.fromhex(hexs); return (int.from_bytes(b[1:33],'big'),int.from_bytes(b[33:],'big'))
def load(d='files/'):
    T=[json.loads(l) for l in open(d+'tokens.jsonl')]
    K={k:pub(v) for k,v in json.load(open(d+'cpo_pubkeys.json')).items()}
    return T,K
def parse(t): return int(t['sig'][:64],16),int(t['sig'][64:],16)
