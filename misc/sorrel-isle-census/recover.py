#!/usr/bin/env python3
"""Step 1: recover exact true tables from unrounded Laplace noise via MT19937 state recovery."""
import csv, math, random, json, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "files", "census")
TABS = ["P1","P2","P3","P4","P5","P6","H1"]
SCALE = {"P1":2,"P2":4,"P3":2,"P4":2,"P5":2,"P6":90,"H1":2}
rows = {}
order = []
for t in TABS:
    with open(f"{D}/tables/{t}.csv") as f:
        r = list(csv.reader(f)); rows[t] = r[1:]
        for x in r[1:]: order.append((t, x))
vals = [float(x[-1]) for _, x in order]
scales = [SCALE[t] for t, _ in order]

def inv_k(v, n, s):
    noise = v - n
    sign = 1.0 if noise > 0 else -1.0   # noise>0 <=> u>0
    w = math.exp(-abs(noise)/s)          # = 1-2|u|
    au = (1 - w)/2
    u = au if sign > 0 else -au
    return (u + 0.5) * 2**32

# Step A: find k for small-count cells (P1, counts 0..~30) by integrality
def cands(v, s, lo, hi):
    res = []
    for n in range(lo, hi):
        k = inv_k(v, n, s)
        if abs(k - round(k)) < 3e-6 and 0 <= round(k) < 2**32:
            res.append((n, int(round(k))))
    return res

# untemper
def unt_r(y, s): 
    x = y
    for _ in range(6): x = y ^ (x >> s)
    return x
def unt_l(y, s, m):
    x = y
    for _ in range(6): x = y ^ ((x << s) & m)
    return x
def untemper(y):
    y = unt_r(y, 18); y = unt_l(y, 15, 0xefc60000); y = unt_l(y, 7, 0x9d2c5680); y = unt_r(y, 11)
    return y & 0xffffffff

outs = []
for i in range(624):
    t, x = order[i]
    c = cands(vals[i], scales[i], 0, 40)
    assert len(c) == 1, (i, c)
    outs.append(c[0][1])
# getrandbits(32) returns the raw MT output (genrand_uint32)
st = [untemper(o) for o in outs]
r = random.Random(); r.setstate((3, tuple(st) + (624,), None))
# check: generated from state index 624 => next call regenerates; so the outputs *after* these 624 are predicted
pred = [r.getrandbits(32) for _ in range(len(vals) - 624)]
# verify with a few extra cells via integrality
truth = []
for i in range(624):
    truth.append(round(vals[i] - (-scales[i]*math.copysign(1.0, (outs[i]/2**32-0.5))*math.log(1-2*abs(outs[i]/2**32-0.5)))))
for j, kk in enumerate(pred):
    i = 624 + j
    u = kk/2**32 - 0.5
    noise = -scales[i]*math.copysign(1.0, u)*math.log(1-2*abs(u))
    n = vals[i] - noise
    assert abs(n - round(n)) < 1e-6, (i, n)
    truth.append(round(n))
out = {}
for (t, x), n in zip(order, truth):
    out.setdefault(t, []).append(x[:-1] + [n])
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "true_tables.json"), "w"))
print({t: len(v) for t, v in out.items()}, "total pop est", sum(int(x[-1]) for x in out["P4"]))
