#!/usr/bin/env python3
"""Sixty Cycles — 영국(50Hz) 공개 계통주파수로 zero-cross 캡처 재구성 후 vault 복호화.

se22-vault 키 유도 (역공학 결과):
  pool0  = SHA256("SE22/zc-pool/v2")
  pool_i+1 = SHA256(pool_i || u16le(reading_i) || u8(i))      i=0..63
  dk     = SHA256(pool || u32le(created) || "dk")
  enc    = SHA256(dk || "enc"),  mac = SHA256(dk || "mac")
  vault  = "ZCV2" created cycles(1) 0x40(1) len(2) nonce(12) ct(len) HMAC-SHA256(mac, hdr||ct)
  reading = floor(cycles*1e8 / dt_us)   (60 사이클 구간의 zero-cross 간격 -> 0.01Hz 단위)
"""
import hashlib, hmac, struct, sys, csv, itertools, datetime as dt
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms

HERE = __file__.rsplit('/', 1)[0]
V = open(f'{HERE}/files/maint.zcv', 'rb').read()
created = struct.unpack('<I', V[4:8])[0]
cycles = V[8]
ln = struct.unpack('<H', V[10:12])[0]
nonce = V[12:24]
ct = V[24:24 + ln]
tag = V[24 + ln:]
assert len(tag) == 32


def sha(b): return hashlib.sha256(b).digest()


def keys(vals):
    pool = sha(b'SE22/zc-pool/v2')
    for i, v in enumerate(vals):
        pool = sha(pool + struct.pack('<HB', v & 0xffff, i))
    dk = sha(pool + struct.pack('<I', created) + b'dk')
    return sha(dk + b'enc'), sha(dk + b'mac')


def check(vals):
    enc, mac = keys(vals)
    return hmac.new(mac, V[:24 + ln], 'sha256').digest() == tag, enc


def decrypt(enc):
    for ctr in (1, 0):
        c = Cipher(algorithms.ChaCha20(enc, struct.pack('<I', ctr) + nonce), mode=None).decryptor()
        pt = c.update(ct)
        if pt.startswith(b'LISATHON{'):
            return pt
    return None


# --- NESO 1Hz 주파수 ---
T, F = [], []
for r in csv.DictReader(open(f'{HERE}/neso_excerpt_2026-11-16.csv')):
    t = dt.datetime.strptime(r['dtm'], '%Y-%m-%d %H:%M:%S').replace(tzinfo=dt.timezone.utc).timestamp()
    T.append(t); F.append(float(r['f']))
T0 = T[0]


def f_at(t, mode):
    x = t - T0
    i = int(x // 1)
    i = max(0, min(i, len(F) - 2))
    if mode == 'step':
        return F[i]
    if mode == 'stepback':   # 값이 직전 1초의 평균/종료값
        return F[min(i + 1, len(F) - 1)]
    a = x - i
    return F[i] * (1 - a) + F[i + 1] * a


def readings(start, mode):
    t = start
    out = []
    for k in range(64):
        t_beg = t
        for _ in range(cycles):
            t += 1.0 / f_at(t, mode)
        out.append(cycles * 1e8 / ((t - t_beg) * 1e6))
    return out, t - start


def try_start(start, mode, eps):
    xs, total = readings(start, mode)
    base = [int(x) for x in xs]
    amb = []
    for k, x in enumerate(xs):
        fr = x - int(x)
        if fr < eps: amb.append((k, -1))
        elif fr > 1 - eps: amb.append((k, +1))
    if len(amb) > 14:
        return None, len(amb)
    for mask in itertools.product((0, 1), repeat=len(amb)):
        vals = base[:]
        for m, (k, d) in zip(mask, amb):
            if m: vals[k] += d
        ok, enc = check(vals)
        if ok:
            return (vals, enc, total), len(amb)
    return None, len(amb)


if __name__ == '__main__':
    base_t = dt.datetime(2026, 11, 16, 16, 59, 13, tzinfo=dt.timezone.utc).timestamp()
    eps = float(sys.argv[1]) if len(sys.argv) > 1 else 0.12
    for mode in ('linear', 'step', 'stepback'):
        for ms in range(-1500, 3000, 5):
            start = base_t + ms / 1000
            res, n = try_start(start, mode, eps)
            if res:
                vals, enc, total = res
                print('FOUND', mode, ms, 'total=%.3f' % total, vals)
                pt = decrypt(enc)
                print(pt)
                sys.exit(0)
        print('no', mode, file=sys.stderr)
