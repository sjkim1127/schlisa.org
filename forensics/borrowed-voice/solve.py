#!/usr/bin/env python3
"""borrowed-voice: find CAN frames spoofed by the telematics unit (clock-skew fingerprint).
usage: python3 solve.py [files/drive.tlg]   -> prints sha256 of the answer text (and the line count)"""
import struct, sys, hashlib, pathlib
import numpy as np, warnings
warnings.filterwarnings('ignore')

path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).parent / "files/drive.tlg")
d = open(path, "rb").read()
magic, tick_ns, bitrate, _ = struct.unpack("<4sIIQ", d[:20])
bit_us = 1e6 / bitrate
p = 20; R = []
while p < len(d):
    t, i, dl = struct.unpack("<HHB", d[p:p+5]); p += 5
    R.append((t, i, d[p:p+dl])); p += dl

T = []; off = 0; prev = R[0][0]
for r in R:
    if r[0] < prev: off += 65536
    prev = r[0]; T.append(r[0] + off)
T = np.array(T, float); ids = np.array([r[1] for r in R])
cnt = np.array([r[2][6] & 15 for r in R])
# sanity: every frame has a valid check byte
assert all((lambda x: x == r[2][7])(__import__("functools").reduce(lambda a, b: a ^ b, r[2][:7]) ^ (r[1] & 0xFF)) for r in R)

def crc15(bits):
    crc = 0
    for b in bits:
        nx = ((crc >> 14) & 1) ^ b; crc = (crc << 1) & 0x7fff
        if nx: crc ^= 0x4599
    return crc
def flen(i, data):
    bits = [0] + [(i >> k) & 1 for k in range(10, -1, -1)] + [0, 0, 0] + [(len(data) >> k) & 1 for k in range(3, -1, -1)]
    for byte in data: bits += [(byte >> k) & 1 for k in range(7, -1, -1)]
    c = crc15(bits); bits += [(c >> k) & 1 for k in range(14, -1, -1)]
    out = []; run = 0; last = None
    for b in bits:
        out.append(b)
        if b == last: run += 1
        else: run = 1; last = b
        if run == 5: sb = 1 - b; out.append(sb); last = sb; run = 1
    return len(out) + 10
L = np.array([flen(r[1], r[2]) for r in R])
tus = T * tick_ns / 1000 + tick_ns / 2000
start = tus - L * bit_us
gap = np.r_[1e9, start[1:] - tus[:-1]]
free = gap > 150          # frame did not wait behind another frame -> timestamp reflects the sender's own timer

# nominal periods (ticks)
idset = sorted(set(ids))
P = {i: round(float(np.median(np.diff(T[ids == i])))) for i in idset}

base = {}      # i -> (idx, residual, seg, free, skew_ppm)
for i in idset:
    m = np.where(ids == i)[0]; t = T[m]; n = np.arange(len(m)); f = free[m]
    seg = np.r_[0, np.cumsum(np.diff(t) > P[i] * 1.02)]   # ECU restart (phase jump)
    r = np.zeros(len(m)); sk = []
    for sg in np.unique(seg):
        q = seg == sg; w = q & f
        for _ in range(12):                                 # robust line fit, spoof ramps/queue delays trimmed
            pf = np.polyfit(n[w] - n[q][0], t[w] - t[q][0], 1)
            rr = t - t[q][0] - np.polyval(pf, n - n[q][0]); w = q & f & (abs(rr) < 3)
        r[q] = rr[q]; sk.append((pf[0] / P[i] - 1) * 1e6)
    base[i] = (m, r, seg, f, sk[0])

# the telematics unit (owner of 0x7A1) is the only talker besides the owners: its clock skew is the spoofer's skew
SP = base[0x7A1][4]
sel = []
for i in idset:
    if i == 0x7A1: continue
    m, r, seg, f, sk = base[i]
    s = (SP - sk) * 1e-6 * P[i]          # ramp slope (ticks/frame) of a spoofed run relative to the owner's timer
    c = cnt[m]
    if abs(s) < 0.03: continue
    # run END: owner takes over again -> residual falls back by the accumulated ramp, always at counter 0
    ends = [k for k in range(1, len(m)) if c[k] == 0 and seg[k] == seg[k-1] and f[k] and f[k-1]
            and r[k-1] - r[k] > 3 and r[k-1] > 4]
    runs = []
    for sg in np.unique(seg):          # run already active when the capture (or an ECU restart segment) began
        a0 = int(np.where(seg == sg)[0][0])
        if r[a0] > 3 and f[a0]:
            e0 = next(e for e in ends if e > a0); runs.append((a0, e0)); ends.remove(e0)
    for e in ends:
        best = None
        for k0 in range(max(0, e - 800), e):
            if c[k0] != 0 or seg[k0] != seg[e-1]: continue
            q = np.arange(max(0, k0 - 80), e); q = q[f[q]]
            pre = q[q < k0]; post = q[q >= k0]
            # a spoofed run starts in phase with the owner (r=0) and drifts with slope s
            sse = np.sum(r[pre] ** 2) + np.sum((r[post] - s * (post - k0)) ** 2)
            if best is None or sse < best[0]: best = (sse, k0)
        runs.append((best[1], e))
    print("0x%X skew %+.0fppm slope %.3f runs %s" % (i, sk, s, runs), file=sys.stderr)
    for a, b in runs: sel += list(m[a:b])

sel.sort()
txt = "\n".join("%X#%s" % (R[j][1], R[j][2].hex().upper()) for j in sel)
print(len(sel), file=sys.stderr)
print(hashlib.sha256(txt.encode()).hexdigest())
