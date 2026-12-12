import socket, hashlib, re, time
s=socket.create_connection(("54.180.3.100",32502),timeout=15); s.settimeout(5)
def rd():
    out=b""
    try:
        while True:
            d=s.recv(4096)
            if not d: break
            out+=d
            if out.endswith(b"\n") and (b"seed=" in out or b"OK" in out or b"LISATHON" in out or b"DENIED" in out or b"ERR" in out): 
                s.settimeout(1.0)
    except Exception: pass
    s.settimeout(5)
    return out.decode(errors="replace")
b=rd(); print("BANNER:",repr(b))
s.sendall(b"HELLO ADAPT/3 realm=production\n"); r=rd(); print("HELLO ->",repr(r))
seed=re.search(r"seed=([0-9a-f]{32})",r).group(1)
code=hashlib.sha256(bytes.fromhex(seed)+b"PROD").hexdigest()[:8]
print("realm line:", re.search(r"realm=\w+",r).group(0), "code", code)
if "realm=production" not in r: raise SystemExit("not production")
time.sleep(1); s.sendall(f"UNLOCK {code}\n".encode()); print("UNLOCK ->",repr(rd()))
time.sleep(1); s.sendall(b"GET flag\n"); print("FLAG ->",repr(rd()))
s.sendall(b"QUIT\n")
