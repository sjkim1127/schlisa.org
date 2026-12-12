import hashlib, hmac, struct, os
d=os.path.dirname(os.path.abspath(__file__))
data=open(d+"/files/vault.enc","rb").read()
assert data[:5]==b"GECX\x01"
salt,ct_len=data[5:21],struct.unpack("<I",data[21:25])[0]
ct,tag=data[25:25+ct_len],data[25+ct_len:]
key="PRISM-UMBRA-GLYPH-CREST-4729-VAPOR"
dk=hashlib.pbkdf2_hmac("sha256",key.encode(),salt,200_000,dklen=32)
assert hmac.compare_digest(tag,hmac.new(dk,data[:25+ct_len],"sha256").digest()),"bad key"
ks=b"".join(hashlib.sha256(dk+struct.pack("<I",c)).digest() for c in range((ct_len+31)//32))
print(bytes(a^b for a,b in zip(ct,ks)).decode())
