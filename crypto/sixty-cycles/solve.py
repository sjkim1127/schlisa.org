#!/usr/bin/env python3
"""Sixty Cycles: rebuild the zero-cross capture from public GB grid frequency (NESO 1 s data),
re-derive se22-vault's KDF (SHA-256 pool -> ChaCha20 + HMAC-SHA256) and open maint.zcv."""
import json, os, struct, hashlib, hmac, itertools, urllib.parse, urllib.request
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = os.path.join(HERE, "files")
RES = "3594668a-ef52-4286-aa34-c2b6e149f34e"   # NESO fnew-2026-11.csv datastore resource
WIN = os.path.join(FILES, "gb_freq_window.json")  # cache: 16:58:00..17:02:00 UTC

def sha(b): return hashlib.sha256(b).digest()
def rotl(x, n): return ((x << n) & 0xffffffff) | (x >> (32 - n))

def keys(freqs, created):                       # sub_402ee0
    h = sha(b"SE22/zc-pool/v2")
    for i, f in enumerate(freqs):
        h = sha(h + struct.pack("<H", f & 0xffff) + bytes([i]))
    k0 = sha(h + struct.pack("<I", created) + b"dk")
    return sha(k0 + b"enc"), sha(k0 + b"mac")

def chacha(key, nonce, data):                   # sub_402430: ChaCha20 IETF, block counter starts at 1
    out = bytearray()
    for blk in range(0, len(data), 64):
        st = list(struct.unpack("<4I", b"expand 32-byte k")) + list(struct.unpack("<8I", key)) \
             + [1 + blk // 64] + list(struct.unpack("<3I", nonce))
        x = st[:]
        def qr(a, b, c, d):
            x[a] = (x[a] + x[b]) & 0xffffffff; x[d] = rotl(x[d] ^ x[a], 16)
            x[c] = (x[c] + x[d]) & 0xffffffff; x[b] = rotl(x[b] ^ x[c], 12)
            x[a] = (x[a] + x[b]) & 0xffffffff; x[d] = rotl(x[d] ^ x[a], 8)
            x[c] = (x[c] + x[d]) & 0xffffffff; x[b] = rotl(x[b] ^ x[c], 7)
        for _ in range(10):
            qr(0,4,8,12); qr(1,5,9,13); qr(2,6,10,14); qr(3,7,11,15)
            qr(0,5,10,15); qr(1,6,11,12); qr(2,7,8,13); qr(3,4,9,14)
        ks = struct.pack("<16I", *[(x[i] + st[i]) & 0xffffffff for i in range(16)])
        out += bytes(a ^ b for a, b in zip(data[blk:blk+64], ks))
    return bytes(out)

def try_open(freqs, vault):                     # vault: "ZCV2" created(4) hz(1) 64(1) len(2) nonce(12) ct mac(32)
    assert vault[:4] == b"ZCV2"
    created = struct.unpack("<I", vault[4:8])[0]
    n = struct.unpack("<H", vault[10:12])[0]
    nonce, ct, mac, hdr = vault[12:24], vault[24:24+n], vault[24+n:56+n], vault[:24+n]
    enc, mk = keys(freqs, created)
    if hmac.compare_digest(hmac.new(mk, hdr, hashlib.sha256).digest(), mac):
        return chacha(enc, nonce, ct)

def load_freq():
    if not os.path.exists(WIN):
        sql = (f"SELECT dtm,f from \"{RES}\" WHERE dtm >= '2026-11-16 16:58:00' "
               f"AND dtm <= '2026-11-16 17:02:00' ORDER BY dtm")
        url = "https://api.neso.energy/api/3/action/datastore_search_sql?" + urllib.parse.urlencode({"sql": sql})
        open(WIN, "wb").write(urllib.request.urlopen(url, timeout=60).read())
    recs = json.load(open(WIN))["result"]["records"]
    return np.array([float(r["f"]) for r in recs])   # index = seconds after 16:58:00 UTC

def cycle_times(F, T0):
    """Times (s after 16:58:00) of zero-crossings 0,60,...,3840 starting at T0; f linearly interpolated
    between the 1 s samples, phase = integral of f."""
    cum = np.concatenate([[0], np.cumsum((F[:-1] + F[1:]) / 2)])
    s = int(T0); tau = T0 - s
    ph0 = cum[s] + F[s] * tau + (F[s+1] - F[s]) * tau * tau / 2
    tgt = ph0 + 60 * np.arange(65)
    idx = np.searchsorted(cum[:-1], tgt, side="right") - 1
    r = tgt - cum[idx]
    a = F[idx]; b = F[idx+1] - F[idx]
    with np.errstate(invalid="ignore", divide="ignore"):
        t = np.where(np.abs(b) < 1e-12, r / a, (-a + np.sqrt(a*a + 2*b*r)) / b)
    return idx + t

def solve(vault, F):
    # boot.log: harvest starts ~16:59:13 UTC (= 73 s after 16:58:00); sweep the sub-second start in 5 ms steps
    for k in range(0, 1000):
        T0 = 70 + 0.005 * k
        g = 6e9 / (np.diff(cycle_times(F, T0)) * 1e6)    # 60 cycles per sample, centi-Hz (timer in us)
        fl = np.floor(g); fr = g - fl
        amb = [i for i in range(64) if fr[i] < 0.06 or fr[i] > 0.94]   # samples near a quantisation edge
        if len(amb) > 8: continue
        base = [int(v) for v in fl]
        opts = [[base[i]-1, base[i]] if fr[i] < 0.5 else [base[i], base[i]+1] for i in amb]
        for combo in itertools.product(*opts):
            f = base[:]
            for i, v in zip(amb, combo): f[i] = v
            pt = try_open(f, vault)
            if pt: return T0, f, pt

if __name__ == "__main__":
    vault = open(os.path.join(FILES, "maint.zcv"), "rb").read()
    res = solve(vault, load_freq())
    assert res, "no candidate opened the vault"
    T0, f, pt = res
    print("start = 16:58:00 + %.3f s" % T0)
    print("freqs (cHz):", f)
    print(pt.decode())
    json.dump({"T0": T0, "freqs": f}, open(os.path.join(HERE, "recovered_capture.json"), "w"))
    open(os.path.join(HERE, "flag.txt"), "w").write(pt.decode() + "\n")
