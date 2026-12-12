#!/usr/bin/env python3
# Real install time = $FILE_NAME crtime of svchost_update.exe (MFT rec 71); $STANDARD_INFORMATION was stomped to 2019-05-01.
# Cross-check: USN_REASON_FILE_CREATE at 2026-11-30 02:13:57.482193Z. Key = sha256(decimal FILETIME); keystream = sha256(key || counter_u32_BE).
import hashlib,struct,sys,os
base=os.path.dirname(os.path.abspath(__file__))
d=open(os.path.join(base,'files/triage/MFT'),'rb').read()
rec=bytearray(d[71*1024:72*1024])
uo,uc=struct.unpack('<HH',rec[4:8])
for i in range(1,uc): rec[i*512-2:i*512]=rec[uo+2*i:uo+2*i+2]
p=struct.unpack('<H',rec[20:22])[0]; ft=None
while rec[p:p+4]!=b'\xff\xff\xff\xff':
    t,l=struct.unpack('<II',rec[p:p+8])
    if t==0x30: ft=struct.unpack('<Q',rec[p+24+8:p+24+16])[0]
    p+=l
assert ft==134404784374821930,ft
blob=bytes.fromhex("d52742f290b8a8a9a6b0cafa27383b5d54d5493a6c148a46767bc01e46c6bbff000aabff24fad08b473bf965b0f691588491beeba93d08182122")
key=hashlib.sha256(str(ft).encode()).digest()
ks=b''.join(hashlib.sha256(key+struct.pack('>I',i)).digest() for i in range(3))
pt=bytes(a^b for a,b in zip(blob,ks)).decode()
print(pt.strip())
