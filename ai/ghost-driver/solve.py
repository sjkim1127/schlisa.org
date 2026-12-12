#!/usr/bin/env python3
"""ghost-driver solver. Run from this dir after: cd files && unzip ghost_driver.zip
1) real vs deepfake: spectral feature (deepfakes are band-limited/upsampled)
2) victim identity: ArcFace clusters (arcface_embed.py -> arc.npy; hard-coded below as CLUSTERS, anchored on the real photo)
3) per-image byte: face-rect LSB plane = one byte repeated (stream x-major, R,G,B, MSB first)
4) per victim: XOR of the bytes of its PASSED deepfakes = one char; order victims by first passed deepfake time
"""
import csv, functools, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
D = 'files/ghost_driver/images/'
rows = {r['image']: r for r in csv.DictReader(open('files/ghost_driver/unlocks.csv'))}

# victim (real photo) -> all images of that identity (ArcFace cos-sim > ~0.75, other pairs ~0.1)
CLUSTERS = {
 47: [1,11,22,33,47,57], 78: [0,2,12,20,40,42,44,51,61,67,72,74,78], 54: [3,4,16,28,32,54,70,79],
 7: [7,13,25,26,38,52,59,63,64,66,75], 46: [8,19,21,27,31,36,37,39,46,58,62,76],
 45: [14,17,41,43,45,48,60,65,69,73], 24: [5,9,15,24,29,55,56,68], 10: [10,18,30,35,49,50,53,77]}

def spec_feat(n):
    a = np.array(Image.open(D + 'img_%03d.png' % n)).astype(float).mean(2)
    r = a - gaussian_filter(a, 1.5)
    w = np.hanning(1024)[:, None] * np.hanning(1024)[None]
    f = np.log(np.abs(np.fft.fftshift(np.fft.fft2(r * w))) + 1)
    y, x = np.mgrid[-512:512, -512:512]; rad = np.hypot(x, y)
    return f[(rad >= 200) & (rad < 300)].mean() - f[(rad >= 60) & (rad < 120)].mean()

def rect_byte(n):
    l = np.array(Image.open(D + 'img_%03d.png' % n)) & 1
    rep = (l[300:700] == l[301:701]).mean(0)
    x0 = np.where(rep.min(1) > 0.99)[0].min()
    bits = l[500, x0:x0 + 64, :].reshape(-1)
    return int(np.packbits(bits)[0])

if __name__ == '__main__':
    isreal = {n: spec_feat(n) > -0.7 for n in range(80)}
    reals = sorted(n for n in isreal if isreal[n])
    assert reals == sorted(CLUSTERS) + [6, 23, 34, 71] or set(CLUSTERS) <= set(reals), reals
    B = {n: rect_byte(n) for n in range(80)}
    out = []
    for victim, mem in CLUSTERS.items():
        fakes = [n for n in mem if not isreal[n] and rows['img_%03d.png' % n]['face_check'] == 'passed']
        t = min(rows['img_%03d.png' % n]['time'] for n in fakes)
        ch = functools.reduce(lambda a, b: a ^ b, (B[n] for n in fakes))
        out.append((t, victim, fakes, chr(ch)))
    out.sort()
    for o in out: print(o)
    print('LISATHON{%s}' % ''.join(o[3] for o in out))
