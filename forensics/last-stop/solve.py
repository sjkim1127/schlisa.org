#!/usr/bin/env python3
import sys, re, hashlib, hmac, zlib, os
here = os.path.dirname(os.path.abspath(__file__))
LOG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "files/last-stop/depot_capture.log")
M = 0xFFFFFFFF
rol = lambda v, c: ((v << c) | (v >> (32 - c))) & M
def mkey(s):
    m = (rol(s ^ 0xA3C59AC3, 7) + 0x6D2B79F5) & M
    return m ^ rol(s, 13) ^ 0x1F123BB5

class Re:
    def __init__(s): s.buf = None; s.n = 0; s.nxt = 1
    def feed(s, d):
        t = d[0] >> 4
        if t == 0:
            L = d[0] & 15; s.buf = None
            return d[1:1+L]
        if t == 1:
            s.n = ((d[0] & 15) << 8) | d[1]; s.buf = bytearray(d[2:8]); s.nxt = 1
        elif t == 2 and s.buf is not None:
            if d[0] & 15 != s.nxt % 16: s.buf = None; return None
            s.nxt += 1; s.buf += d[1:8]
        else: return None
        if s.buf is not None and len(s.buf) >= s.n:
            p = bytes(s.buf[:s.n]); s.buf = None; return p
        return None

def decrypt(seed, key, env):
    if env[0] != 1 or len(env) < 29: return None
    nonce, ct, tag = env[1:13], env[13:-16], env[-16:]
    mk = hashlib.sha256(b"TransitEDR/v1\x00" + seed.to_bytes(4,'big') + key.to_bytes(4,'big')).digest()
    if not hmac.compare_digest(hmac.new(mk, env[:1]+nonce+ct, hashlib.sha256).digest()[:16], tag):
        return None
    ks = b"".join(hashlib.sha256(mk + nonce + i.to_bytes(4,'big')).digest() for i in range(len(ct)//32+1))
    return zlib.decompress(bytes(a ^ b for a, b in zip(ct, ks)))

def main():
    r = {0x7E0: Re(), 0x7E8: Re()}
    seed = key = None; unlocked = False; sess = 0; out = []
    for ln in open(LOG):
        m = re.match(r"\(([\d.]+)\) \S+ ([0-9A-Fa-f]+)#([0-9A-Fa-f]*)", ln)
        if not m: continue
        cid = int(m[2], 16)
        if cid not in r: continue
        p = r[cid].feed(bytes.fromhex(m[3]).ljust(8, b"\0"))
        if p is None: continue
        t = m[1]
        if cid == 0x7E0:
            if p[:2] == b"\x10\x03": sess += 1; seed = key = None; unlocked = False; print(t, "session", sess)
            elif p[:2] == b"\x27\x02": key = int.from_bytes(p[2:6], 'big'); print(t, "key sent", hex(key))
            print(t, "REQ", p.hex())
        else:
            print(t, "RSP", p[:12].hex(), "len", len(p))
            if p[:2] == b"\x67\x01": seed = int.from_bytes(p[2:6], 'big'); print("  seed", hex(seed))
            elif p[:2] == b"\x67\x02":
                unlocked = key is not None and key == mkey(seed); print("  unlocked", unlocked, "expected", hex(mkey(seed)))
            elif p[:3] == b"\x62\xf1\xa0":
                if not unlocked: print("  record in locked session"); continue
                try: d = decrypt(seed, key, p[3:])
                except Exception as e: d = None; print("  err", e)
                print("  record:", d if d is not None else "TAG/format FAIL")
                if d: out.append(d.decode())
    print("\n== valid records ==")
    for d in out: print(d)
    fl = set(re.findall(r"LISATHON\{[^}]*\}", "\n".join(out)))
    print("FLAGS", fl)
main()
