import hashlib,struct,re,sys
M=0xffffffff
rol=lambda x,r:((x<<r)|(x>>(32-r)))&M if r else x
log=open('files/63_candump.log').read()
fr=[(m[0],bytes.fromhex(m[1])) for m in re.findall(r'can0 ([0-9A-F]+)#([0-9A-F]+)',log)]
# legacy seed/key pair (level 1): seed 12345678 -> key 91A06110 ; level 0x11 seed 9E3D71C4 (key frame lost)
s1,k1=0x12345678,0x91A06110
s2=0x9E3D71C4
# reassemble 0x7E8 multi-frame
rsp=[d for i,d in fr if i=='7E8']
ff=[k for k,d in enumerate(rsp) if d[0]==0x10][0]
L=((rsp[ff][0]&0xf)<<8)|rsp[ff][1]
buf=rsp[ff][2:]
for d in rsp[ff+1:]:
    if d[0]>>4==2: buf+=d[1:]
buf=buf[:L]
assert buf[:3]==bytes([0x62,0xF1,0x90])
ct=buf[3:]
for r in range(32):
    # C = rol^-1(k1) ^ s1 ; key2 = rol(s2^C, r)
    C=rol(k1,(32-r)%32)^s1
    key=rol(s2^C,r)
    ks=b''.join(hashlib.sha256(struct.pack('>II',key,b)).digest() for b in range(4))
    pt=bytes(a^b for a,b in zip(ct,ks))
    if all(32<=c<127 for c in pt):
        print(r,hex(C),hex(key),pt.decode())
