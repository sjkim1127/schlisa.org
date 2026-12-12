#!/usr/bin/env python3
"""break-glass solver (offline). Needs files/evidence/ (unzip files/67_evidence.zip into files/) and fpylll.
1 parse NBK journal + chunk store (torn tail record -> snapshot 3 is incomplete, current ledger not in backup)
2 recover the LCG multiplier A from truncated (top-16-bit) keystream via lattice
3 per-file state + common increment C from files whose plaintext is in the backup
4 ledger: chunks 1..11 of snapshot-2 ledger are still plaintext in the current ledger -> anchor state,
  run LCG back/forward -> decrypt whole current ledger."""
import os,sys,struct,zlib,hashlib,re
from fpylll import IntegerMatrix, LLL, BKZ
HERE=os.path.dirname(os.path.abspath(__file__))
EV=os.path.join(HERE,'files','evidence')
B=os.path.join(EV,'backup'); S=os.path.join(EV,'share')
M=1<<64; M62=1<<62

# ---------- NBK parsing ----------
def parse_wal():
    d=open(os.path.join(B,'journal.wal'),'rb').read()
    assert d[:8]==b'NBKWAL02'
    p=8; snaps={}; committed=set(); cur=None
    while p+6<=len(d):
        if d[p]!=0xB7: break
        t=d[p+1]; L=struct.unpack('<I',d[p+2:p+6])[0]
        if p+10+L>len(d): break              # torn final record (agent killed)
        pl=d[p+6:p+6+L]
        if zlib.crc32(pl)!=struct.unpack('<I',d[p+6+L:p+10+L])[0]: break
        p+=10+L
        if t==1: cur=struct.unpack('<II',pl)[0]; snaps[cur]={}
        elif t==3: committed.add(struct.unpack('<I',pl)[0])
        elif t==2:
            n=struct.unpack('<H',pl[:2])[0]; path=pl[2:2+n].decode(); q=2+n
            size,mt,cc=struct.unpack('<QII',pl[q:q+16]); q+=16
            snaps[cur][path]=(size,[pl[q+10*i:q+10*i+10].hex() for i in range(cc)])
    return snaps,committed
store={}
for r,_,fs in os.walk(os.path.join(B,'store')):
    for f in fs:
        c=zlib.decompress(open(os.path.join(r,f),'rb').read())
        assert hashlib.sha256(c).digest()[:10].hex()==f[:-4]
        store[f[:-4]]=c
snaps,committed=parse_wal()
def restore(s,p):
    size,ch=snaps[s][p]; d=b''.join(store[c] for c in ch); assert len(d)==size; return d
locked={}
for r,_,fs in os.walk(S):
    for f in fs:
        if f.endswith('.lk9'):
            p=os.path.join(r,f); d=open(p,'rb').read()
            assert d[:4]==b'LK9\x01' and struct.unpack('<Q',d[4:12])[0]==len(d)-12
            locked[os.path.relpath(p,S)[:-4]]=d[12:]

# ---------- LCG attack ----------
def hvals(ks): return [(ks[2*i]<<8)|ks[2*i+1] for i in range(len(ks)//2)]   # top16(x_{i+1})
def cen(v,m=M):
    v%=m; return v-m if v>=m//2 else v

def find_A(h,d=8,m=80):
    """lattice of small c with sum c_i*z_{n+i} ~ 0 mod 2^16 (z=diff of top16); then Hensel-lift sum c_i A^i = 0 mod 2^64"""
    Z=[(h[i+1]-h[i])%65536 for i in range(len(h)-1)]
    L=IntegerMatrix(d+m,d+m)
    for i in range(d):
        L[i,i]=1
        for n in range(m): L[i,d+n]=cen(Z[n+i],1<<16)
    for n in range(m): L[d+n,d+n]=1<<16
    LLL.reduction(L)
    cs=[[L[r,j] for j in range(d)] for r in range(d)]
    cands=[0]
    for k in range(1,65):
        nc=[]
        for a in cands:
            for b in (0,1):
                a2=a|(b<<(k-1))
                if all(sum(ci*pow(a2,i,1<<k) for i,ci in enumerate(c))%(1<<k)==0 for c in cs): nc.append(a2)
        cands=nc
        assert cands and len(cands)<5000
    return cands

def recover_z1(h,A,m=14):
    """z1 = x2-x1 (exact) via hidden-number-problem lattice: A^k z1 ~ Z_k (+-2^48)"""
    Z=[(((h[k+1]-h[k])%65536)<<48) for k in range(m)]
    W=1<<48; dim=m+2; L=IntegerMatrix(dim,dim)
    for k in range(m): L[k,k]=M
    for k in range(m): L[m,k]=pow(A,k,M)
    for k in range(m): L[m+1,k]=-cen(Z[k])
    L[m+1,m+1]=W; L[m,m]=0
    LLL.reduction(L)
    for r in range(dim):
        row=[L[r,j] for j in range(dim)]
        if abs(row[m+1])==W:
            s=1 if row[m+1]==W else -1
            e=[s*x for x in row[:m]]
            for sg in (1,-1):
                t=(cen(Z[0])+sg*e[0])%M
                if all(abs(cen(pow(A,k,M)*t-Z[k]))<=W for k in range(m)): return t
    raise Exception('z1 recovery failed')

def x1_range(h,A,z1):
    """interval of x1 (state producing h[0]) consistent with all top16 values (z exact)"""
    lo=h[0]<<48; hi=lo+(1<<48)-1; S_=0; z=z1
    for k in range(1,len(h)):
        S_=(S_+z)%M; z=(z*A)%M
        a=((h[k]<<48)-S_)%M; b=a+(1<<48)-1; best=None
        for sh in (-M,0,M):
            l=max(lo,a+sh); r=min(hi,b+sh)
            if l<=r: best=(l,r)
        assert best, 'inconsistent keystream'
        lo,hi=best
    return lo,hi

def main():
    # --- A from a known-plaintext file (mr_spine.pdf, same in snapshots 1-3) ---
    p0='radiology/protocols/mr_spine.pdf'
    ks=bytes(a^b for a,b in zip(restore(3,p0),locked[p0]))
    cands=find_A(hvals(ks))
    assert len(cands)==1 and cands[0]%4==1
    A=cands[0]; print('A =',hex(A))
    Am1=(A-1)%M; assert Am1%4==0 and Am1%8!=0
    Binv=pow(Am1>>2,-1,M62)
    # --- per-file z1 and x1 interval for every file we have plaintext for (latest snapshot with same size) ---
    info={}
    for p,ct in sorted(locked.items()):
        if 'ledger' in p: continue
        for s in sorted(snaps,reverse=True):
            if p in snaps[s] and snaps[s][p][0]==len(ct):
                h=hvals(bytes(a^b for a,b in zip(restore(s,p),ct)))
                z1=recover_z1(h,A); info[p]=(z1,x1_range(h,A,z1)); break
    print(len(info),'files with exact states')
    # --- common C.  z = (A-1)x + C  =>  x_g - x_f = (z_f-z_g)/(1-A) (mod 2^62); intersect intervals ---
    files=list(info); f0=files[0]; U=list(info[f0][1])
    for g in files[1:]:
        d=(info[f0][0]-info[g][0])%M; assert d%4==0
        r=((-(d>>2))*Binv)%M62          # z_f-z_g=(A-1)(x_f-x_g)  =>  x_g = x_f0 + r
        lg,hg=info[g][1]; a=(lg-r)%M62; b=a+(hg-lg); Ulo=U[0]%M62; Uhi=Ulo+(U[1]-U[0]); best=None
        for sh in (-2*M62,-M62,0,M62,2*M62):
            l=max(Ulo,a+sh); h_=min(Uhi,b+sh)
            if l<=h_: best=(l,h_)
        assert best, 'files inconsistent'
        U=[U[0]+(best[0]-Ulo),U[0]+(best[1]-Ulo)]
    x0=(U[0]+U[1])//2     # x of f0 (up to a global shift < 2^34 that cannot be resolved; harmless)
    C=(info[f0][0]-(A-1)*x0)%M
    print('C =',hex(C),'x0 uncertainty',U[1]-U[0])
    # --- ledger ---
    p='ward7/breakglass_ledger.log'; ct=locked[p]; v2=restore(2,p)
    print('current ledger bytes',len(ct),'| snapshot2 ledger',len(v2),'| snapshot 3 committed?',3 in committed,'| ledger in snap3?',p in snaps[3])
    kn=slice(2048,24576)                  # chunks 1..11 unchanged since snapshot 2
    h=hvals(bytes(a^b for a,b in zip(v2[kn],ct[kn])))
    z=recover_z1(h,A); lo,hi=x1_range(h,A,z)
    x62=(((z-C)%M)>>2)*Binv%M62
    xs=[x62+k*M62 for k in range(4)]
    xs=[c for c in xs if lo-(1<<35)<=c<=hi+(1<<35)]; assert len(xs)==1; xs=xs[0]
    N=(len(ct)+1)//2; x=[0]*(N+2); x[1025]=xs; Ainv=pow(A,-1,M)
    for k in range(1026,N+1): x[k]=(A*x[k-1]+C)%M
    for k in range(1024,0,-1): x[k]=((x[k+1]-C)*Ainv)%M
    ksl=bytearray()
    for k in range(1,N+1): ksl+=bytes([x[k]>>56,(x[k]>>48)&255])
    dec=bytes(a^b for a,b in zip(ct,ksl))
    assert dec[kn]==v2[kn]
    open(os.path.join(HERE,'ledger_current.log'),'wb').write(dec)
    txt=dec.decode()
    hdr=txt.split('\n')[0]; print(hdr)
    assert int(re.search(r'entries=(\d+)',hdr).group(1))==txt.count('\n')-1   # header entry count matches
    flags=re.findall(r'LISATHON\{[^}]*\}',txt)
    last=[l for l in txt.split('\n') if 'phrase' in l]
    print(last)
    assert len(flags)==1
    print('FLAG',flags[0])
if __name__=='__main__': main()
