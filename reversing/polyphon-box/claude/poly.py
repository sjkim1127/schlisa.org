import struct, sys
import numpy as np
M=0xffffffff
def rol(x,n): n&=31; return ((x<<n)|(x>>(32-n)))&M if n else x
def ror(x,n): n&=31; return ((x>>n)|(x<<(32-n)))&M if n else x
BIN=None
def load_tables(binpath):
    d=open(binpath,'rb').read(); b=0x400000
    sbox=d[0x47f320-b:0x47f420-b]
    stepT=struct.unpack('<8i',d[0x47f300-b:0x47f320-b])
    mulT=struct.unpack('<8i',d[0x47f2e0-b:0x47f300-b])
    return sbox,stepT,mulT
def run_vm(prog,t,sbox,trace=False):
    R=[0]*8
    R[0]=((t*0x9e3779b9)^0x50505832)&M
    R[1]=(t*0x85a308d3+0x243f6a88)&M
    R[2]=((t*0x3707344)^0x13198a2e)&M
    pc=0;steps=0
    while pc<16 and steps<256:
        op,a,b,c=prog[4*pc:4*pc+4]
        A=a&7;B=b&7
        npc=pc+1
        if trace: print(pc,op,a,b,c,[hex(x) for x in R])
        if op==0: break
        elif op==1: R[A]=((R[A]<<8)|c)&M
        elif op==2: R[A]=(R[A]+R[B]+c)&M
        elif op==3: R[A]=(R[A]-c-R[B])&M
        elif op==4: R[A]=R[A]^R[B]^(c*0x01010101)
        elif op==5: R[A]=rol(R[A],c)
        elif op==6: R[A]=ror(R[A],c)
        elif op==7: R[A]=((R[B]|1)*R[A]+c)&M
        elif op==8:
            x=R[A]; R[A]=sbox[x&0xff]|(sbox[(x>>8)&0xff]<<8)|(sbox[(x>>16)&0xff]<<16)|(sbox[x>>24]<<24)
        elif op==9:
            a1=(A+1)&7; b1=(B+1)&7
            edi=R[B]; r12=(R[A]+edi)&M
            r10=R[a1]; r8=R[b1]
            R[A]=r12
            r8=rol(r8^r12,13); r10=(r10+r8)&M; eax=rol(edi^r10,7)
            R[B]=eax; R[a1]=r10; R[b1]=r8
        elif op==10: R[A],R[B]=R[B],R[A]
        elif op==11:
            R[A]=(R[A]-1)&M
            if R[A]!=0: npc=c&0xf
        elif op==12:
            x=R[B]; R[A]=(sbox[(x+c)&0xff]<<8)|sbox[(x^c)&0xff]
        pc=npc;steps+=1
    return R
def perm(i,Rb):
    lo=i&31; hi=i>>5
    for k in range(4):
        byte=Rb[k]
        if k%2==0:
            hi^=((byte+13*lo)^(lo>>1))&0xf
        else:
            lo^=((byte+19*hi)^(hi>>1))&0x1f
    return (hi<<5)|lo
def keystream(edi,ecx,r8,eax):
    out=b''; esi=0x27d4eb2d
    for it in range(10):
        for _ in range(6):
            edi=(edi+ecx)&M; eax^=edi; eax=rol(eax,13); r8=(r8+eax)&M; edi=(edi+eax)&M
            ecx^=r8; ecx=rol(ecx,7); ecx^=edi; ecx=ror(ecx,15); r8=(r8+ecx)&M; eax^=r8; eax=rol(eax,5)
        out+=struct.pack('<4I',edi,ecx,r8,eax)
        edi^=esi; esi=(esi+0x27d4eb2d)&M
    return out
def render_track(data,prog,t,tables,R=None,hashinit=None,fixperm=False):
    sbox,stepT,mulT=tables
    if R is None: R=run_vm(prog,t,sbox)
    Rb=struct.pack('<I',R[0])
    c1=(R[5]&0x1f)+0x140
    c2=((0xffffff90-((R[5]>>8)&0x1f))&M)-(1<<32)
    step=(R[6]&0x3f)+0x28
    h=(R[4]^0x811c9dc5) if hashinit is None else hashinit
    R3=R[3]
    s1=0;s2=0
    out=np.zeros(512*320,dtype=np.int16)
    dec_all=[]
    P=[perm(i,Rb) for i in range(512)]; inv=[0]*512
    for i,p in enumerate(P): inv[p]=i
    for i in range(512):
        blk=inv[i] if fixperm else P[i]
        src=data[blk*160:(blk+1)*160]
        edi=((i*0x9e3779b9)^R[1])&M
        ecx=R[2]^h
        eax=rol(h,11)^R[4]
        ks=keystream(edi,ecx,R3,eax)
        dec=bytes(x^y for x,y in zip(src,ks))
        dec_all.append(dec)
        for x in dec:
            h=((h^x)*0x1000193)&M
        for n in range(320):
            byte=dec[n>>1]; nib=(byte>>4) if n&1 else byte&0xf
            pred=(s1*c1+s2*c2)>>8
            delta=(stepT[nib&7]*step)>>3
            v=pred-delta if nib&8 else pred+delta
            v=max(-32768,min(32767,v))
            out[i*320+n]=v
            step=(step*mulT[nib&7])>>8
            step=max(0x18,min(0x1000,step))
            s2=s1; s1=v
        R3=(R3-0x7a143595)&M
    return out,h,dec_all
def track_hash(data,R,nblocks=512,hinit=None):
    Rb=struct.pack('<I',R[0]); h=(R[4]^0x811c9dc5) if hinit is None else hinit; R3=R[3]
    decs=[]
    for i in range(nblocks):
        blk=perm(i,Rb); src=data[blk*160:(blk+1)*160]
        ks=keystream(((i*0x9e3779b9)^R[1])&M, R[2]^h, R3, rol(h,11)^R[4])
        dec=bytes(x^y for x,y in zip(src,ks)); decs.append(dec)
        for x in dec: h=((h^x)*0x1000193)&M
        R3=(R3-0x7a143595)&M
    return h,decs
