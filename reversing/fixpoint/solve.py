#!/usr/bin/env python3
# fixpoint solver: invert self-patching XOR machine, then replay flag derivation.
import struct, sys, os
M=0xFFFFFFFFFFFFFFFF
here=os.path.dirname(os.path.abspath(__file__))
data=open(os.path.join(here,'files','fixpoint'),'rb').read()
ro=lambda off:data[off:off+0xc4] # .rodata file offset == VA 0x2000
rod=data[0x2000:0x2000+0xc4]
TARGET=0x153ddcca958d024f
CPATCH=0x3b
out=list(struct.pack('<Q',TARGET))
k=0x5a; ser=[]
for o in out:
    ser.append(o^k)            # ACC = in ^ key ; out = ACC
    k=(k+o+CPATCH)&0xFF        # PATCH rewrites the key byte inside the code
serial=bytes(ser)
def flag(serial):
    s=struct.unpack('<Q',serial)[0] or 0x1234567
    v=[]
    for _ in range(9):
        s^=(s<<13)&M; s^=s>>7; s^=(s<<17)&M; v.append(s)
    b=b''.join(struct.pack('<Q',x) for x in v[:8])
    b=bytes(x^y for x,y in zip(b,rod[0x80:0xc0]))
    b+=bytes(x^y for x,y in zip(rod[4:8],struct.pack('<Q',v[8])[:4]))
    return b.decode()
print(serial.hex()); print(flag(serial))
