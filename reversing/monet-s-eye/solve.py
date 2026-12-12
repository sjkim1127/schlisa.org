#!/usr/bin/env python3
"""Monet's Eye: recover the Patron's 24 card choices with a CIE-2006 style physiological
observer (aphakic right eye, 10 deg field, 6.5 mm tinted spectacle glass).
usage: solve.py [--open]   (--open runs the vault tool; needs x86-64 Linux, ~10-20 min)"""
import os, struct, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = os.path.join(HERE, 'files', 'monets_eye')
DATA = os.path.join(HERE, 'data')
M32 = 0xffffffff

def parse_lum(path):
    d = open(path, 'rb').read()
    magic, ver, nb, start, step, nsets, ncards = struct.unpack_from('<IHHHHHH', d, 0)
    key = struct.unpack_from('<I', d, 0x10)[0]
    assert magic == 0x4e4d554c and ver == 3
    pos = 0x20; ill = None; pas = {}; cards = {}
    while pos + 8 <= len(d):
        t, b1, b2, b3, ln, crc = struct.unpack_from('<BBBBHH', d, pos)
        seed = (t << 24) | (b1 << 16) | (b2 << 8) | 0x5a
        v = 1 if key == seed else ((key ^ seed) * 0x9E3779B1) & M32
        buf = bytearray(d[pos + 8:pos + 8 + ln])
        for i in range(ln):               # xorshift32 keystream
            v ^= (v << 13) & M32; v ^= v >> 17; v ^= (v << 5) & M32
            buf[i] ^= (v >> 11) & 0xff
        vals = [struct.unpack_from('<H', buf, 0)[0]]; p = 2
        while len(vals) < nb:             # zigzag varint deltas
            r = 0; s = 0
            while True:
                c = buf[p]; p += 1
                r |= (c & 0x7f) << s; s += 7
                if c < 0x80: break
            vals.append(vals[-1] + ((-(r & 1)) ^ (r >> 1)))
        a = np.array(vals, float)
        if t == 1: ill = a / 1000.0                       # relative SPD
        elif t == 2: pas[b1] = 10 ** (-a / 4096.0)       # reflectance = 10^(-v/4096)
        elif t == 3: cards[(b1, b2)] = 10 ** (-a / 4096.0)
        pos += 8 + ln
    return ill, pas, cards, nb, nsets, ncards

WL = np.arange(390, 781, 5.0)

def _rows(f):
    t = open(os.path.join(DATA, f), 'rb').read().decode().replace('\r', '\n')
    return [l for l in t.split('\n') if l.strip()]

def load_data():
    a = []
    for l in _rows('cietc197_absorbances0_1nm.dat'):     # CIE TC1-97 log10 quantal absorbance
        r = l.split(','); w = float(r[0])
        if abs(w / 5 - round(w / 5)) < 1e-6 and 390 <= w <= 780:
            a.append([float(x) if x.strip() else -np.inf for x in r[2:5]])
    alms = np.array(a)
    mac = np.array([float(l.replace(',', ' ').split()[0]) for l in _rows('asano_cie2006_RelativeMacularDensity.dat')])
    return alms, mac

ALMS, MAC = load_data()

def cones(fs, aphakic=True):
    """quantal LMS sensitivities (absorptance x macular transmittance; no lens if aphakic)"""
    dmac = 0.485 * np.exp(-fs / 6.132) * MAC
    dlm = 0.38 + 0.54 * np.exp(-fs / 1.333); ds = 0.30 + 0.45 * np.exp(-fs / 1.333)
    assert aphakic
    return np.array([(1 - 10 ** (-dm * 10 ** ALMS[:, j])) * 10 ** (-dmac)
                     for j, dm in enumerate([dlm, dlm, ds])])

# solid curve ("teinte no 2") digitised from opticien_1924.jpg, % total transmission, 2.0 mm, 390..780 nm
SPEC_PCT = [6.0, 11.75, 18.67, 27.83, 39.39, 51.56, 62.66, 71.41, 77.26, 81.14, 83.42, 84.71, 85.32, 85.63, 85.7, 85.78, 85.86, 85.93, 86.12, 86.31, 86.54, 86.84, 86.96, 83.61, 74.18, 71.41, 66.58, 56.69, 62.13, 78.48, 87.79, 90.38, 90.34, 90.72, 90.87, 90.87, 87.41, 66.12, 36.35, 26.2, 45.93, 77.26, 90.19, 91.37, 91.48, 91.48, 91.48, 91.48, 91.48, 91.48, 91.48, 91.48, 91.48, 91.48, 91.48, 91.48, 91.48, 91.48, 91.48, 91.48, 91.48, 91.48, 91.48, 91.48, 91.48, 91.48, 91.44, 91.03, 88.94, 82.93, 74.07, 69.43, 73.38, 82.21, 87.98, 90.99, 91.44, 91.48, 91.48]

def spectacle(thick=6.5, ref=2.0):
    T = np.array(SPEC_PCT) / 100.0
    tp = 0.9148                                   # reflection-loss plateau (internal T ~ 1 at 600-720 nm)
    ti = np.clip(T / tp, 1e-4, 1.0)
    return tp * ti ** (thick / ref)               # Beer-Lambert thickness rescale

# card size 10 cm at 57 cm -> 2*atan(5/57) = 10.0 deg
FS = 2 * np.degrees(np.arctan(5 / 57.0))

def choices(files=FILES):
    ill, pas, cards, nb, nsets, ncards = parse_lum(os.path.join(files, 'swatches.lum'))
    S = cones(FS); spec = spectacle()
    resp = lambda R: S @ (ill * R * spec * WL)       # photon-weighted cone excitation
    out = ''; table = []
    for s in range(nsets):
        P = resp(pas[s])
        d = np.array([np.linalg.norm(resp(cards[(s, j)]) / P - 1) for j in range(ncards)])
        out += 'ABCDEFGH'[d.argmin()]
        o = np.sort(d); table.append((s + 1, out[-1], o[0], o[1]))
    return out, table

if __name__ == '__main__':
    ch, table = choices()
    for s, c, b, n in table:
        print(f'passage {s:02d}: {c}  best err {b:.4f}  runner-up {n:.4f}', file=sys.stderr)
    print(ch)
    if '--open' in sys.argv:
        subprocess.run([os.path.join(FILES, 'lumen-vault'), 'open', os.path.join(FILES, 'swatches.lum'),
                        os.path.join(FILES, 'label.vault'), ch])
