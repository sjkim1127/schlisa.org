#!/usr/bin/env python3
# Long Division: s[k+1]=(A*s[k]+C) mod P, P=2^61-1; jump N steps by closed form; XOR-decrypt flag blobs.
import zipfile, io, sys, os
d = os.path.dirname(os.path.abspath(__file__))
P = (1 << 61) - 1
A = 0x14d2ab925e17f645
C = 0x0db4da5f44d20b4f
S0 = 0x0f93553db5428cbf
M = (1 << 64) - 1

def jump(n):
    an = pow(A, n, P)
    # s_n = A^n s0 + C (A^n-1)/(A-1)
    return (an * S0 + C * (an - 1) * pow(A - 1, -1, P)) % P

def keystream(seed, n):
    x = seed or 0x1234567
    out = b""
    while len(out) < n:
        x = (x ^ (x << 13)) & M
        x = (x ^ (x >> 7)) & M
        x = (x ^ (x << 17)) & M
        out += x.to_bytes(8, "little")
    return out[:n]

def read_blobs():
    data = open(os.path.join(d, "files", "machine"), "rb").read()
    # .rodata virtual addresses 0x20c0 / 0x2100 == file offsets for this binary
    return data[0x20c0:0x20c0 + 0x40], data[0x2100:0x2100 + 0x43]

def dec(state, blob):
    return bytes(a ^ b for a, b in zip(blob, keystream(state, len(blob))))

def ok(b):
    return b.startswith(b"LISATHON{") and b.endswith(b"}") and all(0x20 <= c <= 0x7e for c in b)

if __name__ == "__main__":
    # selftest sanity
    assert jump(1) == 303520658869764045 and jump(8) == 1016685623131086785
    N = 0x10000000539  # 2^40 + 1337
    for n in (N, 1 << 40):
        st = jump(n)
        for blob in read_blobs():
            f = dec(st, blob)
            if ok(f):
                print("N =", n, "state =", st, file=sys.stderr)
                print("state:", st, file=sys.stderr)
                print(f.decode())
                sys.exit(0)
    sys.exit(1)
