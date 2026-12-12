#!/usr/bin/env python3
"""Ship of Theseus — 재현 스크립트.
1) tokens.log의 24개 연속 nonce(=LCG state)만으로 A,C,M 역산 (GCD attack)
2) firmware 안의 수정된 BLAKE2b(표준과 다른 파라미터 블록)로 MNT1CRED 복호화 테스트
"""
import hashlib, struct, itertools
from math import gcd

def load_tokens(path):
    toks = []
    for l in open(path):
        l = l.strip()
        if not l or l.startswith('#'):
            continue
        b = bytes.fromhex(l)
        ctr = int.from_bytes(b[0:4], 'little')
        nonce = int.from_bytes(b[4:12], 'little')
        toks.append((ctr, nonce))
    return toks

def recover_lcg(xs):
    t = [xs[i+1]-xs[i] for i in range(len(xs)-1)]
    z = [t[i+1]*t[i-1] - t[i]*t[i] for i in range(1, len(t)-1)]
    M = 0
    for v in z:
        M = gcd(M, abs(v))
    A = None
    for i in range(len(t)-1):
        ti, ti1 = t[i] % M, t[i+1] % M
        if gcd(ti, M) == 1:
            A = pow(ti, -1, M) * ti1 % M
            break
    C = (xs[1] - A*xs[0]) % M
    return A, C, M

if __name__ == "__main__":
    toks = load_tokens("files/69_tokens.log")
    xs = [n for c, n in toks]
    A, C, M = recover_lcg(xs)
    print("A,C,M =", A, C, M)
