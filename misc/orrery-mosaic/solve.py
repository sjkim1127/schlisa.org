#!/usr/bin/env python3
"""Orrery Mosaic solver: repair the MZC1 decoder (CRC OK), rebuild the board, decrypt vault.enc.

Usage: python3 solve.py [--png out/board.png]
"""
import hashlib, struct, sys, zlib, os
HERE = os.path.dirname(os.path.abspath(__file__))
M = 0xFFFFFFFF
W = H = 96
N = 20
CB = W * H * 3

def xorshift_xor(src, seed, chain, k):
    st = (seed ^ chain ^ ((k * 0x9E3779B9) & M)) & M or 1
    out = bytearray(len(src))
    for i, b in enumerate(src):
        st ^= (st << 13) & M
        st ^= st >> 17
        st ^= (st << 5) & M
        out[i] = b ^ (st & 255)
    return bytes(out)

def fnv(buf, h):
    for b in buf:
        h = ((h ^ b) * 16777619) & M
    return h

def load_coins(path):
    d = open(path, 'rb').read()
    assert d[:4] == b'MZC1'
    w, h, n = struct.unpack('<HHH', d[4:10])
    seed, exp = struct.unpack('<II', d[12:20])
    assert (w, h, n) == (W, H, N)
    raw = d[20:]
    chain = (seed ^ 0x811C9DC5) & M
    coins = []
    for k in range(N):
        slot = (3 * k + 19) % N            # BUG 1: page used (7k+7)%20
        x = xorshift_xor(raw[slot * CB:(slot + 1) * CB], seed, chain, k)
        r = bytearray(CB)
        for y in range(H):
            sy = H - 1 - y if (k & 1) else y   # BUG 3: page flipped even k
            for xx in range(W):
                s = (sy * W + xx) * 3
                dst = (y * W + xx) * 3
                # BUG 2: page used (x[1],x[2],x[0])
                r[dst], r[dst + 1], r[dst + 2] = x[s + 2], x[s], x[s + 1]
        chain = fnv(r, chain)
        coins.append(bytes(r))
    crc = zlib.crc32(b''.join(coins))
    return coins, crc, exp

# Solved board (row-major, top->bottom, left->right): (coin id, rotation in 45deg CW steps)
BOARD = [
    [(1, 4), (15, 2), (11, 7), (18, 4), (9, 1)],
    [(8, 4), (2, 4), (6, 4), (12, 1), (10, 5)],
    [(4, 4), (19, 1), (3, 5), (7, 5), (13, 5)],
    [(16, 3), (14, 2), (5, 2), (17, 3), (0, 4)],
]
PASSPHRASE = 'QUARTZ-HELIX-AMBER'   # read off the finished map, gap 1/2/3 top to bottom

def render(coins, png):
    from PIL import Image
    im = Image.new('RGB', (W * 5, H * 4))
    for y, row in enumerate(BOARD):
        for x, (cid, rot) in enumerate(row):
            c = Image.frombytes('RGB', (W, H), coins[cid])
            c = c.rotate(-45 * rot, resample=Image.NEAREST, center=(48, 48))
            im.paste(c, (x * W, y * H))
    os.makedirs(os.path.dirname(png) or '.', exist_ok=True)
    im.resize((W * 10, H * 8), Image.NEAREST).save(png)

def decrypt(passphrase, path):
    lines = open(path).read().split('\n')
    salt = bytes.fromhex(lines[1].split('salt=')[1])
    iters = int(lines[1].split('iter=')[1].split(';')[0])
    ct = bytes.fromhex(dict(l.split('=', 1) for l in lines[2:] if '=' in l)['ciphertext_hex'])
    dk = hashlib.pbkdf2_hmac('sha256', passphrase.encode(), salt, iters)
    ks = b''.join(hashlib.sha256(dk + struct.pack('<I', i)).digest() for i in range(len(ct) // 32 + 1))
    return bytes(a ^ b for a, b in zip(ct, ks))

if __name__ == '__main__':
    coins, crc, exp = load_coins(os.path.join(HERE, 'files/coins.mzc'))
    print('CRC %s (%08x vs %08x)' % ('OK' if crc == exp else 'MISMATCH', crc, exp))
    assert crc == exp
    if '--png' in sys.argv:
        render(coins, sys.argv[sys.argv.index('--png') + 1])
    pt = decrypt(PASSPHRASE, os.path.join(HERE, 'files/vault.enc'))
    print(PASSPHRASE, pt.decode(errors='replace'))
    assert pt.startswith(b'LISATHON{') and pt.endswith(b'}')
    print(pt.decode())
