#!/usr/bin/env python3
"""noise-archive: derived-frame / edited-region analysis (offline).

Pipeline
 1. every frame is a randomly jittered (scale/shift) crop -> affine ECC registration
    on the region OUTSIDE the face ellipse (hair/background/shoulders).
 2. frames of the same original have a residual ~noise floor outside the face
    (mean|diff| ~1-2 vs >=4 for other frames, clean gap) -> clusters.
    Clusters of size 1 = originals without derivatives; clusters >=3 = 1 original + >=2 derivatives.
 3. in a cluster, pairwise face-interior difference ('up' region above the mouth)
    separates mouth edits (tiny) from face swaps (large).  Original = node with
    smallest mean distance (tolerance), ties broken by (noise compensated) band energy:
    generated/edited faces are blurrier than the camera original.
 4. label of a derived frame: distance to its original in the upper face > 7 -> face else mouth.
usage: python3 solve.py [frames|practice/frames]   (writes forged.txt / analysis json)
"""
import os, sys, json, pickle
import numpy as np, cv2
from multiprocessing import Pool
import networkx as nx

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = os.path.join(HERE, 'files')
CACHE = os.environ.get('NAB_CACHE', os.path.join(HERE, '.cache'))
yy, xx = np.mgrid[:256, :256]
OUT = (((yy - 130) / 105.) ** 2 + ((xx - 128) / 80.) ** 2 > 1)
UP = (((yy - 140) / 70.) ** 2 + ((xx - 128) / 52.) ** 2 < 1) & (yy < 170)
UPE = (((yy - 130) / 60.) ** 2 + ((xx - 128) / 50.) ** 2 < 1) & (yy < 165)
FACEM = (((yy - 140) / 62.) ** 2 + ((xx - 128) / 48.) ** 2 < 1)
RING = (((yy - 150) / 95.) ** 2 + ((xx - 128) / 70.) ** 2 < 1) & ~(((yy - 140) / 62.) ** 2 + ((xx - 128) / 48.) ** 2 < 1)
RING_RATIO = 1.2
CLUSTER_RES = 3.0
FACE_THR = 7.0
TOL = 2.5


def load(split):
    d = os.path.join(FILES, split)
    ids = sorted(f[:-4] for f in os.listdir(d) if f.endswith('.png'))
    X = np.stack([cv2.cvtColor(cv2.imread(os.path.join(d, i + '.png')), cv2.COLOR_BGR2RGB) for i in ids]).astype(np.float32)
    return ids, X


def prep(X, s=2.0):
    return np.stack([cv2.GaussianBlur(x.mean(-1), (0, 0), s) for x in X]).astype(np.float32)


def ecc(a, b, mask, size=None):
    W = np.eye(2, 3, dtype=np.float32)
    if size:
        a = cv2.resize(a, (size, size), interpolation=cv2.INTER_AREA)
        b = cv2.resize(b, (size, size), interpolation=cv2.INTER_AREA)
        mask = cv2.resize(mask, (size, size), interpolation=cv2.INTER_NEAREST)
    try:
        cc, W = cv2.findTransformECC(a, b, W, cv2.MOTION_AFFINE,
                                     (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 100 if not size else 60, 1e-5 if not size else 1e-4), mask, 5)
    except cv2.error:
        return -1., W
    return cc, W


_G = None


def _init(G):
    global _G
    _G = G


def _lowres_row(i):
    cv2.setNumThreads(1)
    G = _G
    n = len(G)
    m = OUT.astype(np.uint8)
    r = np.full(n, -1.0, np.float32)
    for j in range(i + 1, n):
        r[j] = ecc(G[i], G[j], m, 128)[0]
    return r


def pair_table(split, ids, G):
    """low-res ECC correlation for all pairs, full-res ECC + outside residual for plausible pairs."""
    global _G
    os.makedirs(CACHE, exist_ok=True)
    cf = os.path.join(CACHE, split.replace('/', '_') + '.pkl')
    if os.path.exists(cf):
        return pickle.load(open(cf, 'rb'))
    with Pool(4, initializer=_init, initargs=(G,)) as p:
        R = np.array(p.map(_lowres_row, range(len(ids)), chunksize=2))
    R = np.maximum(R, R.T)
    cv2.setNumThreads(1)
    m = OUT.astype(np.uint8)
    T = {}
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            if R[i, j] > 0.75:
                cc, W = ecc(G[i], G[j], m)
                if cc < 0:
                    continue
                w = cv2.warpAffine(G[j], W, (256, 256), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP)
                wm = cv2.warpAffine(np.ones((256, 256), np.float32), W, (256, 256), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP) > 0.99
                mm = OUT & wm
                if mm.sum() < 2000:
                    continue
                T[(i, j)] = (W, float(np.abs(G[i] - w)[mm].mean()))
    pickle.dump(T, open(cf, 'wb'))
    return T


def clusters(n, T):
    g = nx.Graph()
    g.add_nodes_from(range(n))
    for (i, j), (W, r) in T.items():
        if r < CLUSTER_RES:
            g.add_edge(i, j)
    return [sorted(c) for c in nx.connected_components(g)]


def warp_to(T, X, a, b):
    if (a, b) in T:
        W = T[(a, b)][0]
    else:
        W = cv2.invertAffineTransform(T[(b, a)][0])
    return W


def updist(T, X, a, b):
    W = warp_to(T, X, a, b)
    Bw = cv2.warpAffine(X[b].mean(-1), W, (256, 256), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
    d = np.abs(cv2.GaussianBlur(X[a].mean(-1), (0, 0), 2.5) - cv2.GaussianBlur(Bw, (0, 0), 2.5))
    return float(d[UP].mean()), d


def _imp_energy(f):
    imp = np.zeros((129, 129), np.float32)
    imp[64, 64] = 1
    return float((f(imp) ** 2).sum())


BANDS = []
for s1, s2 in ((0.7, 1.4), (1.0, 2.0)):
    f = (lambda im, s1=s1, s2=s2: cv2.GaussianBlur(im, (0, 0), s1) - cv2.GaussianBlur(im, (0, 0), s2))
    BANDS.append((f, _imp_energy(f)))


def noise_var(g):
    w = np.outer(np.hanning(256), np.hanning(256)).astype(np.float32)
    F = np.abs(np.fft.fft2((g - g.mean()) * w)) ** 2 / (w ** 2).sum()
    r = np.hypot(np.fft.fftfreq(256)[:, None], np.fft.fftfreq(256)[None, :])
    return F[r > 0.38].mean()


def band_energy(g, mask):
    nv = noise_var(g)
    return np.array([max((f(g)[mask] ** 2).mean() - nv * ie, 1e-3) for f, ie in BANDS])


def sharp_cmp(T, X, a, b, region=UPE):
    """>0 when a has more (noise-compensated) fine detail than b in the shared face region."""
    W = warp_to(T, X, a, b)
    mb = cv2.warpAffine(region.astype(np.uint8), W, (256, 256), flags=cv2.INTER_NEAREST) > 0
    ea = band_energy(X[a].mean(-1), region)
    eb = band_energy(X[b].mean(-1), mb)
    return float(np.log(ea / eb).sum())


def analyse(split):
    ids, X = load(split)
    G = prep(X)
    T = pair_table(split, ids, G)
    cl = clusters(len(ids), T)
    res = {'ids': ids, 'groups': [], 'originals': [], 'derived': {}}
    for c in cl:
        if len(c) == 1:
            res['originals'].append(ids[c[0]])
            continue
        D = {}
        for a in c:
            for b in c:
                if a < b:
                    D[(a, b)] = D[(b, a)] = updist(T, X, a, b)[0]
        S = {a: np.mean([D[(a, b)] for b in c if b != a]) for a in c}
        cand = [a for a in c if S[a] <= min(S.values()) + TOL]
        swaps = [a for a in c if a not in cand]
        ring = None
        if len(cand) == 2 and swaps and D[(cand[0], cand[1])] < 6 and min(S[a] for a in swaps) > min(S.values()) + 4:
            # face swaps are pasted on the ORIGINAL frame: the jaw/forehead ring around the swapped
            # face matches the original, but not the mouth-edited frame
            v = [np.mean([updist(T, X, sw, a)[1][RING].mean() for sw in swaps]) for a in cand]
            if max(v) / min(v) >= RING_RATIO:
                ring = cand[int(np.argmin(v))]
        if ring is not None:
            o = ring
            margin = 50.
        elif len(cand) > 1:
            sc = {a: np.mean([sharp_cmp(T, X, a, b) for b in cand if b != a]) for a in cand}
            o = max(cand, key=lambda a: sc[a])
            margin = sorted(sc.values())[-1] - sorted(sc.values())[-2]
        else:
            o = cand[0]
            margin = 99.
        res['originals'].append(ids[o])
        info = {'members': [ids[a] for a in c], 'original': ids[o], 'ncand': len(cand), 'sharp_margin': margin, 'by_ring': ring is not None, 'S': {ids[a]: S[a] for a in c}}
        for a in c:
            if a == o:
                continue
            res['derived'][ids[a]] = {'orig': ids[o], 'up': D[(o, a)], 'label': 'face' if D[(o, a)] > FACE_THR else 'mouth'}
        res['groups'].append(info)
    return res


if __name__ == '__main__':
    split = sys.argv[1] if len(sys.argv) > 1 else 'frames'
    res = analyse(split)
    tag = split.replace('/', '_')
    json.dump(res, open(os.path.join(CACHE, 'analysis_%s.json' % tag), 'w'), indent=1)
    if split == 'frames':
        open(os.path.join(HERE, 'forged.txt'), 'w').write('\n'.join(sorted(res['derived'])) + '\n')
    print(split, 'frames', len(res['ids']), 'groups', len(res['groups']), 'derived', len(res['derived']),
          'face', sum(v['label'] == 'face' for v in res['derived'].values()),
          'mouth', sum(v['label'] == 'mouth' for v in res['derived'].values()))
