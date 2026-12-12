import zlib,numpy as np
from dec import *
from PIL import Image
def full(p):
    w,h,n,fps,seed,crc,raw=load(p)
    rb=w>>3;fb=h*rb;rk=keys(seed)
    fw=[feistel(f,rk) for f in range(n)]
    inv=[0]*n
    for f,s in enumerate(fw): inv[s]=f
    chain=(seed^0x811C9DC5)&M; frames=[]; out=b''
    for f in range(n):
        s=inv[f]; enc=raw[s*fb:(s+1)*fb]
        x=xs(enc,seed,chain,f); cOff=chain&31
        u=bytearray(fb)
        for y in range(h):
            r=((f*13+y*3+cOff)&0xFF)%rb
            for xx in range(rb): u[y*rb+xx]=x[y*rb+((xx+r)%rb)]
        u=bytes(u); chain=fnv(u,chain); out+=u; frames.append(u)
    print(p,zlib.crc32(out)==crc)
    return np.array([np.unpackbits(np.frombuffer(u,np.uint8)).reshape(h,w) for u in frames])
for i in (1,2,3):
    A=full(f'/Users/sjkim1127/schlisa.org/reversing/kinetic-vault/files/reel_{i}.knt')
    np.save(f'r{i}.npy',A)
    print(A.shape,A.mean())
    Image.fromarray((A[0]*255).astype(np.uint8)).resize((720,300),0).save(f'r{i}_f0.png')
    Image.fromarray((A.mean(0)*255).astype(np.uint8)).resize((720,300),0).save(f'r{i}_avg.png')
