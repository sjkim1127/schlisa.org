#!/usr/bin/env python3
"""verbal-order: find which archive calls the disputed doctor's reply was lifted from, via the 60 Hz hum
(ENF) phase copied into the splice, then read those calls' DTMF authorization codes as T9 keypad words."""
import glob, os, subprocess, sys, tempfile, zipfile
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, hilbert, fftconvolve

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'files')
R = 16000
if not glob.glob(D + '/archive/call_*.flac'):
    zipfile.ZipFile(D + '/archive.zip').extractall(D)
    os.chmod(D + '/archive', 0o755)
    for f in glob.glob(D + '/archive/*'): os.chmod(f, 0o644)

def load(p):
    t = tempfile.mktemp(suffix='.wav')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', p, t], check=True)
    r, x = wavfile.read(t); os.remove(t)
    assert r == R
    return x.astype(float)

SOS = butter(4, [57, 63], 'bp', fs=R, output='sos')
hum = lambda x: hilbert(sosfiltfilt(SOS, x))

def scan(o, A, a, b):
    """Residual (1-|NCC|^2) of the complex 60 Hz hum of order[a:b] vs every archive call at every lag."""
    q = o[int(a * R):int(b * R)]
    out = []
    for k, x in A.items():
        c = fftconvolve(x, np.conj(q[::-1]), 'valid')
        e = np.sqrt(np.convolve(np.abs(x) ** 2, np.ones(len(q)), 'valid') * np.sum(np.abs(q) ** 2))
        nc = np.abs(c) / e
        out.append((1 - nc.max() ** 2, k, nc.argmax() / R))
    return sorted(out)

L = [697, 770, 852, 941]; H = [1209, 1336, 1477, 1633]; K = ['123A', '456B', '789C', '*0#D']
def dtmf(x):
    n = int(.02 * R); t = np.arange(n) / R; res = ''; prev = None
    for i in range(0, len(x) - n, n):
        s = x[i:i + n]; e = (s ** 2).sum()
        if e < 1 or np.sqrt(e / n) < 4000: prev = None; continue
        p = lambda f: abs((s * np.exp(-2j * np.pi * f * t)).sum()) ** 2
        pl = [p(f) for f in L]; ph = [p(f) for f in H]
        if (max(pl) + max(ph)) / (e * n / 2) < .8: prev = None; continue
        c = K[int(np.argmax(pl))][int(np.argmax(ph))]
        if c != prev: res += c
        prev = c
    return res

T9 = {c: k for k, v in {'2': 'abc', '3': 'def', '4': 'ghi', '5': 'jkl', '6': 'mno', '7': 'pqrs', '8': 'tuv', '9': 'wxyz'}.items() for c in v}
def words(code):
    W = [l.strip().lower() for l in open('/usr/share/dict/words')]
    return [w for w in W if w.isalpha() and len(w) == len(code) and ''.join(T9[c] for c in w) == code]

if __name__ == '__main__':
    o = hum(load(D + '/order_call.flac'))
    A = {os.path.basename(f)[5:7]: hum(load(f)) for f in sorted(glob.glob(D + '/archive/call_*.flac'))}
    pieces = [('"40 milligrams" piece', 23.7, 25.4), ('"That dose is authorized..." piece', 26.2, 30.0)]
    flag = []
    for name, a, b in pieces:
        r = scan(o, A, a, b)
        print(f'{name}: order {a}-{b}s  best calls (residual, call, src time):',
              [(round(v, 4), k, round(t, 2)) for v, k, t in r[:3]])
        src = r[0][1]
        code = dtmf(load(f'{D}/archive/call_{src}.flac'))[-7:]
        w = words(code)
        print(f'  -> source call_{src}, DTMF {code} -> {w}')
        flag.append(w[0].upper())
    print('order call own code:', dtmf(load(D + '/order_call.flac'))[-7:])
    print('FLAG: LISATHON{%s}' % '_'.join(flag))
