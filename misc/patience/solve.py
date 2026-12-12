import socket, hashlib, re, itertools, time
s=socket.create_connection(("54.180.3.100",32501),timeout=15); s.settimeout(6)
buf=b""
while b"pow_prefix=" not in buf:
    buf+=s.recv(4096)
t=buf.decode()
seed=re.search(r"session_seed=([0-9a-f]{32})",t).group(1)
bits=int(re.search(r"pow_bits=(\d+)",t).group(1))
pre=re.search(r"pow_prefix=([0-9a-f]+)",t).group(1)
pin="%06d"%(int.from_bytes(hashlib.sha256(bytes.fromhex(seed)+b"ADAPT-UNLOCK-v1").digest(),"big")%1000000)
print("seed",seed,"bits",bits,"prefix",pre,"pin",pin)
def ok(h,b):
    v=int.from_bytes(h,"big"); return v>>(256-b)==0
t0=time.time()
for i in itertools.count():
    n=str(i)
    if ok(hashlib.sha256((pre+n).encode()).digest(),bits): break
print("nonce",n,"tries",i,"%.1fs"%(time.time()-t0))
s.sendall(f"{n} {pin}\n".encode())
out=b""
try:
    while True:
        d=s.recv(4096)
        if not d: break
        out+=d
except Exception: pass
print(out.decode(errors="replace"))
