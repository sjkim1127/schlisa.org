#!/usr/bin/env python3
"""polyphon-box: restore the 4 tracks of roll.dat (no x86 player needed).
Findings: the shipped player (a) derives the Feistel block-shuffle with s0 bytes in the
wrong order/start half, (b) applies a 1137 Hz sin ring-mod, reverses odd tracks, mixes 4
tracks to one and writes the WAV header at rate/2. Here: fixed shuffle, plain ADPCM decode,
16 kHz mono WAV per track.   usage: solve.py [roll.dat] [outdir]
"""
import struct, sys
M=0xffffffff
def rol(x,n): n&=31; return ((x<<n)|(x>>(32-n)))&M if n else x
def ror(x,n): return rol(x,32-(n&31))
def s32(x): x&=M; return x-(1<<32) if x>>31 else x
SB=bytes.fromhex("5aff20a29bbc09216c321dfb3112d50af21c5c92f4d45581af082f74002c6a35aa18ac483e669eb3d8dfb2fca0cfe13db8403b82b47ed128f55894fe877f0b3872a85b37e74d6715e488771960a5eed9c3e924fa7d33498b0eab479c78cdf70d91b5715303d0e5db10bffde804be652922dcda1fc942c744ec2ec086971b8d935945b1750170905f983fc261cc3046792796a98573c83ad7548f43f0f6a6c4e2b6e639119f76ba4c25a46217562b524bcab98ce09d4a6ea363aeb7992d9a05021e346826dd7bf87cbdde1a6489366fa76db0145d5113ed07bbc106a14e84834150c57a958ef98a2af33c80f10f164f57ea69c66bce5eeb23e3d6ad0cd3cbd2ef")
T1=[1,3,6,10,15,22,32,46]
T2=[224,232,240,256,276,304,344,400]

def run_vm(prog,t,ops_hook=None):
    s=[((t*-0x61c88647)&M)^0x50505832,(t*-0x7a5cf72d+0x243f6a88)&M,((t*0x3707344)&M)^0x13198a2e,0,0,0,0,0]
    pc=0;n=0
    while True:
        op,a,b,c=prog[pc*4:pc*4+4]
        A=a&7;B=b&7
        if op==0: break
        elif op==1: s[A]=((s[A]<<8)|c)&M
        elif op==2: s[A]=(s[B]+s[A]+c)&M
        elif op==3: s[A]=(s[A]-c-s[B])&M
        elif op==4: s[A]=s[A]^s[B]^(c*0x1010101)
        elif op==5: s[A]=rol(s[A],c&31)
        elif op==6: s[A]=ror(s[A],c&31)
        elif op==7: s[A]=(((s[B]|1)*s[A])+c)&M
        elif op==8:
            v=s[A]; s[A]=SB[v&255]|SB[(v>>8)&255]<<8|SB[(v>>16)&255]<<16|SB[v>>24]<<24
        elif op==9:
            # per asm/decompile
            v39=s[B]; i1=(A+1)&7; j1=(B+1)&7
            v20=s[i1]; v77=s[j1]
            v88=(s[A]+v39)&M; s[A]=v88
            v77^=v88; v78=rol(v77,13)
            v82=(v20+v78)&M
            v39^=v82
            s[B]=rol(v39,7); s[i1]=v82; s[j1]=v78
        elif op==10: s[A],s[B]=s[B],s[A]
        elif op==11:
            s[A]=(s[A]-1)&M
            if s[A]!=0:
                pc=c&0xf; n+=1
                if pc==16 or n==256: break
                continue
        elif op==12:
            v=s[B]
            s[A]=SB[(v+c)&255]<<8|SB[(v^c)&255]   # CONCAT11(hi=SB[v+c], lo=SB[v^c])
        pc+=1;n+=1
        if pc==16 or n==256: break
    return s

def perm(b,s0):
    by=struct.pack('<I',s0)
    r8=b>>5; ebx=b&31
    for i in range(4):
        x=by[3-i]
        if i%2==1:
            r8^=((x+ebx*13)^(ebx>>1))&0xf
        else:
            ebx^=((x+r8*19)^(r8>>1))&0x1f
    return r8<<5|ebx

def decode_track(roll,t,verbose=False,prog=None,nblk=512):
    prog=prog or roll[0x28+t*64:0x28+t*64+64]
    data=roll[0x128+t*0x14000:0x128+(t+1)*0x14000]
    s=run_vm(prog,t)
    h=(s[4]^0x811c9dc5)&M
    c1=0x140+(s[5]&0x1f); c2=-0x70-((s[5]>>8)&0x1f)
    step=(s[6]&0x3f)+0x28
    D0=s[3]
    p1=p2=0
    out=[];adp=bytearray()
    for blk in range(nblk):
        idx=perm(blk,s[0])
        enc=data[idx*160:idx*160+160]
        A=rol(h,11)^s[4]; B=s[2]^h; C=((blk*0x9e3779b9)&M)^s[1]; D=(D0-blk*0x7a143595)&M
        esi=0x27d4eb2d
        ks=b''
        while esi!=0xb6261aef:
            edi=C
            for _ in range(6):
                edi=(edi+B)&M; A^=edi; A=rol(A,13); D=(D+A)&M; edi=(edi+A)&M
                B^=D; B=rol(B,7); B^=edi; B=ror(B,15); D=(D+B)&M; A^=D; A=rol(A,5)
            ks+=struct.pack('<4I',edi,B,D,A)
            C=edi^esi; esi=(esi+0x27d4eb2d)&M
        dec=bytes(x^y for x,y in zip(enc,ks))
        for x in dec: h=((h^x)*0x1000193)&M
        adp+=dec
        for n in range(320):
            byte=dec[n>>1]; nib=byte>>4 if n&1 else byte&15
            pred=(p1*c1+p2*c2)>>8
            d=(T1[nib&7]*step)>>3
            v=pred-d if nib&8 else pred+d
            v=max(-32768,min(32767,v))
            out.append(v)
            step=(step*T2[nib&7])>>8
            step=max(0x18,min(0x1000,step))
            p2=p1;p1=v
    return h,out,bytes(adp),s


if __name__=='__main__':
    import wave,os
    rp=sys.argv[1] if len(sys.argv)>1 else 'files/roll.dat'
    od=sys.argv[2] if len(sys.argv)>2 else 'out'
    os.makedirs(od,exist_ok=True)
    roll=open(rp,'rb').read()
    want=struct.unpack('<4I',roll[0x18:0x28])
    rate=struct.unpack('<I',roll[0x10:0x14])[0]
    ok=True
    for t in range(4):
        h,out,adp,s=decode_track(roll,t)
        good=(h==want[t]);ok&=good
        print('track',t+1,'digest %08x expected %08x'%(h,want[t]),'OK' if good else 'MISMATCH')
        w=wave.open(os.path.join(od,'track%d.wav'%(t+1)),'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate)
        w.writeframes(struct.pack('<%dh'%len(out),*out));w.close()
    sys.exit(0 if ok else 1)
