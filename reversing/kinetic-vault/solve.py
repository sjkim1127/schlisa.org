#!/usr/bin/env python3
import struct, zlib, itertools, sys
M=0xffffffff
def fnv(b,h):
    for x in b: h=((h^x)*16777619)&M
    return h
def dk(seed): return [((seed>>(r*7))^(r*5+3))&7 for r in range(4)]
def feis(x,rk,ver=0):
    L=(x>>3)&7;R=x&7
    for r in range(4):
        if (r&1)==0: L^=((R*5+rk[r])^(R>>1))&7
        else: R^=((L*3+rk[r])^(L>>1))&7
    return (L<<3)|R
def xs(src,seed,chain,f):
    st=(seed^chain^((f*0x9E3779B9)&M))&M or 1
    out=bytearray(len(src))
    for i,b in enumerate(src):
        st^=(st<<13)&M; st^=st>>17; st^=(st<<5)&M
        out[i]=b^(st&255)
    return bytes(out)
def load(path,opt):
    d=open(path,'rb').read()
    _,w,h,n,fps,seed,crc=struct.unpack('<4sHHHHII',d[:20])
    raw=zlib.decompress(d[20:])
    rb=w>>3;fb=h*rb
    rk=dk(seed)
    INV=[0]*64
    for a in range(64): INV[feis(a,rk)]=a
    chain=(seed^0x811C9DC5)&M
    frames=[]
    for f in range(n):
        slot=INV[f]
        enc=raw[slot*fb:(slot+1)*fb]
        x=xs(enc,seed,chain,f)
        un=bytearray(fb)
        cOff=chain&31
        for y in range(h):
            rs=((f*13+y*3+cOff)&255)%rb
            for xx in range(rb):
                un[y*rb+xx]=x[y*rb+((xx+rs)%rb)]
        chain=fnv(bytes(un),chain)
        frames.append(bytes(un))
    return frames,crc,w,h
if __name__=='__main__':
    fr,crc,w,h=load(sys.argv[1],0)
    print(hex(zlib.crc32(b''.join(fr))),hex(crc))
