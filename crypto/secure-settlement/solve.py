#!/usr/bin/env python3
"""Recover AES-128 key from the table-based white-box in files/libwbaes.so by
fault injection (Piret-Quisquater DFA) directly on the tables (pure Python
re-implementation of settlement_encrypt_block, validated on public vectors),
then decrypt settlement.enc."""
import struct, json, os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda n: os.path.join(HERE, 'files', n)
d = open(F('libwbaes.so'), 'rb').read()
T3 = struct.unpack_from('<%dI' % (8*16*256), d, 0x3000)
T23 = struct.unpack_from('<%dI' % (16*256), d, 0x23000)
T28 = d[0x28000:0x28000+16*256]
TF = d[0x2000:0x2000+16*256]

def enc(pt, fault=None):
    """fault=(pos,val): overwrite one (encoded) state byte before the 9th round table stage"""
    w = [0]*4
    for i in range(16):
        w[((i >> 2) - i) & 3] ^= T23[i*256 + T28[i*256 + pt[i]]]
    v = b''.join(struct.pack('<I', a) for a in w)
    for r in range(8):
        if fault and r == 7:
            v = bytearray(v); v[fault[0]] = fault[1]; v = bytes(v)
        w = []
        for c in range(4):
            a = 0
            for j in range(4):
                a ^= T3[(j + (c + r*4)*4)*256 + v[j + ((c+j) & 3)*4]]
            w.append(a)
        v = b''.join(struct.pack('<I', a) for a in w)
    out = bytearray(16)
    for c in range(4):
        for j in range(4):
            out[4*c+j] = TF[(4*c+j)*256 + v[j + ((c+j) & 3)*4]]
    return bytes(out)

def xt(a): return ((a << 1) ^ 0x11b) & 0xff if a & 0x80 else a << 1
def gm(a, b):
    r = 0
    while b:
        if b & 1: r ^= a
        a = xt(a); b >>= 1
    return r
def mk_sbox():
    S = [0]*256; p = q = 1
    while True:
        p = p ^ ((p << 1) & 0xff) ^ (0x1b if p & 0x80 else 0)
        q ^= q << 1; q ^= q << 2; q ^= q << 4; q &= 0xff
        if q & 0x80: q ^= 9
        rl = lambda x, n: ((x << n) | (x >> (8-n))) & 0xff
        S[p] = q ^ rl(q,1) ^ rl(q,2) ^ rl(q,3) ^ rl(q,4) ^ 0x63
        if p == 1: break
    S[0] = 0x63
    return S
S = mk_sbox(); Si = [0]*256
for i, v in enumerate(S): Si[v] = i
MC = [[2,3,1,1],[1,2,3,1],[1,1,2,3],[3,1,1,2]]

def recover_k10():
    rnd = random.Random(1)
    cand = [set(range(256)) for _ in range(16)]
    # cand[pos] for ciphertext byte position pos
    for it in range(6):
        pt = bytes(rnd.randrange(256) for _ in range(16))
        base = enc(pt)
        # need encoded state before stage 9 is unknown, just try random replacement bytes
        for p in range(16):
            col, row = p >> 2, p & 3
            cp = (col - row) & 3  # affected column after SR in round 9
            pos = [4*((cp - j) & 3) + j for j in range(4)]
            for val in rnd.sample(range(256), 4):
                ct2 = enc(pt, (p, val))
                if ct2 == base: continue
                # sanity: only these 4 positions may differ
                if any(base[i] != ct2[i] for i in range(16) if i not in pos): continue
                union = [set() for _ in range(4)]
                for f in range(1, 256):
                    ks = []
                    for j in range(4):
                        t = gm(MC[j][row], f)
                        ks.append({k for k in range(256) if Si[base[pos[j]] ^ k] ^ Si[ct2[pos[j]] ^ k] == t})
                    if all(ks):
                        for j in range(4): union[j] |= ks[j]
                for j in range(4): cand[pos[j]] &= union[j]
    return cand

def inv_schedule(k10):
    rc = [1,2,4,8,16,32,64,128,27,54]
    w = [list(k10[4*i:4*i+4]) for i in range(4)]
    # w holds words 40..43; walk back to 0..3
    for r in range(9, -1, -1):
        prev = [None]*4
        prev[3] = [a ^ b for a, b in zip(w[3], w[2])]
        prev[2] = [a ^ b for a, b in zip(w[2], w[1])]
        prev[1] = [a ^ b for a, b in zip(w[1], w[0])]
        t = prev[3][1:] + prev[3][:1]
        t = [S[x] for x in t]; t[0] ^= rc[r]
        prev[0] = [a ^ b for a, b in zip(w[0], t)]
        w = prev
    return bytes(sum(w, []))

def aes_ref_encrypt(key, pt):
    # tiny reference AES-128 for validation
    rc = [1,2,4,8,16,32,64,128,27,54]
    w = [list(key[4*i:4*i+4]) for i in range(4)]
    for i in range(4, 44):
        t = list(w[i-1])
        if i % 4 == 0:
            t = [S[x] for x in t[1:]+t[:1]]; t[0] ^= rc[i//4-1]
        w.append([a ^ b for a, b in zip(w[i-4], t)])
    rk = [bytes(sum(w[4*r:4*r+4], [])) for r in range(11)]
    s = [a ^ b for a, b in zip(pt, rk[0])]
    for r in range(1, 11):
        s = [S[x] for x in s]
        s = [s[4*((c+j) & 3)+j] for c in range(4) for j in range(4)]
        if r < 10:
            n = []
            for c in range(4):
                col = s[4*c:4*c+4]
                for j in range(4):
                    n.append(gm(MC[j][0],col[0]) ^ gm(MC[j][1],col[1]) ^ gm(MC[j][2],col[2]) ^ gm(MC[j][3],col[3]))
            s = n
        s = [a ^ b for a, b in zip(s, rk[r])]
    return bytes(s)

def aes_dec_block(key, ct):
    # decrypt via inverse ops
    rc = [1,2,4,8,16,32,64,128,27,54]
    w = [list(key[4*i:4*i+4]) for i in range(4)]
    for i in range(4, 44):
        t = list(w[i-1])
        if i % 4 == 0:
            t = [S[x] for x in t[1:]+t[:1]]; t[0] ^= rc[i//4-1]
        w.append([a ^ b for a, b in zip(w[i-4], t)])
    rk = [bytes(sum(w[4*r:4*r+4], [])) for r in range(11)]
    IMC = [[14,11,13,9],[9,14,11,13],[13,9,14,11],[11,13,9,14]]
    s = [a ^ b for a, b in zip(ct, rk[10])]
    for r in range(9, -1, -1):
        # inv shiftrows
        n = [0]*16
        for c in range(4):
            for j in range(4):
                n[4*((c+j) & 3)+j] = s[4*c+j]
        s = [Si[x] for x in n]
        s = [a ^ b for a, b in zip(s, rk[r])]
        if r > 0:
            n = []
            for c in range(4):
                col = s[4*c:4*c+4]
                for j in range(4):
                    n.append(gm(IMC[j][0],col[0]) ^ gm(IMC[j][1],col[1]) ^ gm(IMC[j][2],col[2]) ^ gm(IMC[j][3],col[3]))
            s = n
    return bytes(s)

def main():
    vecs = json.load(open(F('public_vectors.json')))['vectors']
    for v in vecs:
        assert enc(bytes.fromhex(v['pt'])).hex() == v['ct'], 'emulation mismatch'
    cand = recover_k10()
    print('candidates per byte:', [len(c) for c in cand], file=sys.stderr)
    assert all(len(c) == 1 for c in cand)
    k10 = bytes(next(iter(c)) for c in cand)
    key = inv_schedule(k10)
    print('key =', key.hex())
    for v in vecs:
        assert aes_ref_encrypt(key, bytes.fromhex(v['pt'])).hex() == v['ct']
    print('key matches public vectors')
    blob = open(F('settlement.enc'), 'rb').read()
    iv, ct = blob[:16], blob[16:]
    pl = b''; prev = iv
    for i in range(0, len(ct), 16):
        blk = ct[i:i+16]
        pl += bytes(a ^ b for a, b in zip(aes_dec_block(key, blk), prev)); prev = blk
    pad = pl[-1]; assert 1 <= pad <= 16 and pl.endswith(bytes([pad])*pad)
    pl = pl[:-pad]
    print(pl.decode())
    j = json.loads(pl)
    print('audit_note =', j.get('audit_note'))
main()
