#!/usr/bin/env python3
import json, hashlib, os, sys
from fpylll import IntegerMatrix, LLL
HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(HERE, 'files')
n = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
p = 2**256 - 2**32 - 977
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)

def add(P, Q):
    if P is None: return Q
    if Q is None: return P
    if P[0] == Q[0] and (P[1] + Q[1]) % p == 0: return None
    if P == Q: l = 3*P[0]*P[0]*pow(2*P[1], -1, p) % p
    else: l = (Q[1]-P[1])*pow(Q[0]-P[0], -1, p) % p
    x = (l*l - P[0] - Q[0]) % p
    return (x, (l*(P[0]-x) - P[1]) % p)
def mul(k, P):
    R = None
    while k:
        if k & 1: R = add(R, P)
        P = add(P, P); k >>= 1
    return R

cap = json.load(open(os.path.join(F, 'capture.json')))
pub = (int(cap['pub']['x'], 16), int(cap['pub']['y'], 16))
sigs = [(int(s['r'], 16), int(s['s'], 16), int.from_bytes(hashlib.sha256(s['msg'].encode()).digest(), 'big') % n) for s in cap['signatures']]

def run(Bbits):
    B = 1 << Bbits
    m = len(sigs)
    t = [r * pow(s, -1, n) % n for r, s, z in sigs]
    a = [(z * pow(s, -1, n) - B//2) % n for r, s, z in sigs]
    # lattice vector = (n*(k_i-B/2) for i<m, d*B, n*B/2), all coords ~ n*B/2
    M = IntegerMatrix(m+2, m+2)
    for i in range(m): M[i, i] = n*n
    for i in range(m):
        M[m, i] = n*t[i]; M[m+1, i] = n*a[i]
    M[m, m] = B
    M[m+1, m+1] = n*B//2
    LLL.reduction(M)
    res = []
    for i in range(m+2):
        row = [M[i, j] for j in range(m+2)]
        if abs(row[m+1]) == n*B//2:
            sg = 1 if row[m+1] > 0 else -1
            res.append((sg*row[m] // B) % n)
            res.append((sg*row[m] // B + 1) % n)
            res.append((-sg*row[m] // B) % n)
    return res

def decrypt(d):
    key = hashlib.sha256(d.to_bytes(32, 'big')).digest()
    v = json.load(open(os.path.join(F, 'vault.enc')))
    ct = bytes.fromhex(v['ct'])
    ks = b''
    c = 0
    while len(ks) < len(ct):
        ks += hashlib.sha256(key + c.to_bytes(4, 'little')).digest(); c += 1
    pt = bytes(x ^ y for x, y in zip(ct, ks))
    ok = hashlib.sha256(key + pt).hexdigest().startswith(v['verify'])
    return pt, ok

if __name__ == '__main__':
    for bits in (128, 127, 129, 130, 126, 125, 124, 120):
        for d in set(run(bits)):
            if d and mul(d, G) == pub:
                pt, ok = decrypt(d)
                print('bits', bits, 'd =', hex(d), 'verify', ok)
                print(pt.decode(errors='replace'))
                if ok:
                    open(os.path.join(HERE, 'flag.txt'), 'w').write(pt.decode().strip() + '\n')
                    sys.exit(0)
    print('not found'); sys.exit(1)
