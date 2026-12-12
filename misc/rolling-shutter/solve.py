#!/usr/bin/env python3
"""Rolling-shutter Manchester decode. Usage: python3 solve.py  (needs numpy scipy opencv)"""
import os, re, zipfile, numpy as np, cv2
from scipy.signal import butter, filtfilt
here = os.path.dirname(os.path.abspath(__file__))
vid = os.path.join(here, 'files/rolling_shutter/CAM07_20261120_031240.mp4')
if not os.path.exists(vid):
    zipfile.ZipFile(os.path.join(here, 'files/rolling_shutter.zip')).extractall(os.path.join(here, 'files'))

# 1. per-frame row profile of the back wall/floor (cols 300..700), flicker = value / temporal median - 1
cap = cv2.VideoCapture(vid); fr = []
while True:
    ok, f = cap.read()
    if not ok: break
    fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)[:, 300:700].mean(1))
W = np.array(fr, np.float32); N = len(W)
D = W / (np.median(W, 0) + 1) - 1
b, a = butter(3, 0.02 / 0.5, 'high')          # remove 120 Hz mains alias + scene
H = filtfilt(b, a, D, axis=1)
amp = np.convolve(np.median(np.abs(H), 0), np.ones(15) / 15, 'same')
# camera is mounted upside down (picture rotated 180 in ISP): sensor time runs bottom -> top
Hn = (H / np.maximum(amp, 1e-3))[:, ::-1]

# 2. chip length in rows per frame (RC oscillator drifts slowly), then smooth it
def edges(x):
    idx = np.where(np.diff(np.sign(x)) != 0)[0]
    return idx - x[idx] / (x[idx + 1] - x[idx])
Lraw = []
for k in range(N):
    t = edges(Hn[k]); n = np.concatenate([[0], np.cumsum(np.round(np.diff(t) / 6.3))])
    Lraw.append(np.polyfit(n, t, 1)[0])
Lf = np.polyval(np.polyfit(np.arange(N), Lraw, 4), np.arange(N))
T0 = np.array([(np.angle(np.exp(2j * np.pi * edges(Hn[k]) / Lf[k]).mean()) / 2 / np.pi % 1) * Lf[k] for k in range(N)])

# 3. stitch frames: frame period P rows (readout + blanking); chip grids must stay phase-locked
P = 612.2   # 33.37 ms / ~54.6 us per row (row time from the 120 Hz mains alias); fine-tuned so (P+dT0)/L is an integer
G = [0]
for k in range(N - 1):
    G.append(G[-1] + int(round((P + T0[k + 1] - T0[k]) / Lf[k])))
chips = np.full(G[-1] + 90, -1, int)
for k in range(N):
    x = Hn[k]; j = 0
    while True:
        c = T0[k] + Lf[k] * (j + .5)
        if c > len(x) - 1: break
        i = np.arange(int(round(c)) - 1, int(round(c)) + 2); i = i[(i >= 0) & (i < len(x))]
        chips[G[k] + j] = x[i].mean() > 0; j += 1

# 4. packet start (sync D3 91 Manchester) and message period (12 packets x 400 chips) by repeat-agreement
s = ''.join('?' if c < 0 else str(c) for c in chips)
man = lambda by: ''.join(('10' if int(bit) else '01') for byte in by for bit in f'{byte:08b}')
off = (re.search(man([0xD3, 0x91]), s).start() - 32) % 400
res = []
for T in range(1, 25):
    idx = (np.arange(len(chips)) - off) % (400 * T)
    o = np.bincount(idx[chips == 1], minlength=400 * T); z = np.bincount(idx[chips == 0], minlength=400 * T)
    res.append((np.maximum(o, z).sum() / (o + z).sum(), T))
agree = max(r[0] for r in res)
T = min(t for r, t in res if r > agree - 1e-3)       # smallest period reaching the max agreement
idx = (np.arange(len(chips)) - off) % (400 * T)
c = (np.bincount(idx[chips == 1], minlength=400 * T) > np.bincount(idx[chips == 0], minlength=400 * T)).astype(int)

def crc16(d):
    x = 0xFFFF
    for b in d:
        x ^= b << 8
        for _ in range(8): x = ((x << 1) ^ 0x1021) & 0xFFFF if x & 0x8000 else (x << 1) & 0xFFFF
    return x
pk = {}
for q in range(T):
    bits = ''.join(str(p) for p in c[q * 400:(q + 1) * 400:2])
    by = bytes(int(bits[i:i + 8], 2) for i in range(0, 200, 8))
    assert by[:4] == bytes([0x55, 0x55, 0xD3, 0x91]) and crc16(by[4:23]) == int.from_bytes(by[23:], 'big'), q
    pk[by[4]] = by[7:7 + by[6]]
msg = b''.join(pk[i] for i in sorted(pk))
# message loops: rotation starts at seq 0
print('packets', T, 'agreement', round(agree, 4)); print(msg)
flag = re.search(rb'LISATHON\{[^}]*\}', msg).group().decode()
print(flag)
open(os.path.join(here, 'flag.txt'), 'w').write(flag + '\n')
