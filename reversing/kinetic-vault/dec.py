import zlib,struct,sys,itertools,numpy as np
M=0xFFFFFFFF
def load(p):
    d=open(p,'rb').read()
    w,h,n,fps,seed,crc=struct.unpack('<HHHHII',d[4:20])
    raw=zlib.decompress(d[20:])
    return w,h,n,fps,seed,crc,raw
def keys(seed,mode=0):
    return [(((seed>>(r*7))^(r*5+3))&7) for r in range(4)]
def feistel(x,rk):
    L=(x>>3)&7;R=x&7
    for r in range(4):
        if r%2==0: L^=((R*5+rk[r])^(R>>1))&7
        else: R^=((L*3+rk[r])^(L>>1))&7
    return (L<<3)|R
def fnv(u,c):
    h=c
    for b in u: h=((h^b)*16777619)&M
    return h
def xs(src,seed,chain,f):
    st=(seed^chain^((f*0x9E3779B9)&M))&M
    if st==0: st=1
    out=bytearray(len(src))
    for i,b in enumerate(src):
        st^=(st<<13)&M; st^=st>>17; st^=(st<<5)&M
        out[i]=b^(st&0xFF)
    return bytes(out)
def decode(p):
    w,h,n,fps,seed,crc,raw=load(p)
    rb=w>>3; fb=h*rb; rk=keys(seed)
    print(w,h,n,fps,hex(seed),hex(crc),len(raw),[feistel(f,rk) for f in range(n)][:70])
    return w,h,n,fps,seed,crc,raw
if __name__=='__main__':
    decode(sys.argv[1])
