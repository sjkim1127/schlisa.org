#!/usr/bin/env python3
"""NovaPay Oracle. offline: python3 solve.py ; live: python3 solve.py live"""
import socket, sys, time, collections
HOST, PORT, TARGET = 'ctf.schlisa.org', 32511, 'A0042'
STEP, OFF = 2_900_000_000_000, 2_000_000_000_000
N = 14

def load(path='files/recon.txns'):
    rows = [l.split() for l in open(path)]
    return [(int(r[0]), int(r[1]), r[2], int(r[3]), r[4], r[5], r[6], r[7]) for r in rows]

def build_drain():
    """10 txns that mimic victim's normal profile: CA, POS/ECOM, common MCCs,
    non-round amounts in 15k-35k, brand-new merchants, big time gaps."""
    rows = load()
    mine = [r for r in rows if r[2] == TARGET]
    used = {r[5] for r in mine}
    last = max(r[1] for r in mine)
    new_m = [m for m in (f'M{n}' for n in range(1100, 1300, 7)) if m not in used][:N]
    amts = [23417, 19873, 27106, 21654, 25391, 28742, 24068, 22915, 26233, 20587, 29311, 24876, 27654, 25190]
    mccs = [5912, 5814, 5411, 5412, 5912, 5814, 5411, 5912, 5814, 5411, 5912, 5814, 5412, 5912]
    chs = ['POS', 'ECOM'] * 7
    return [f"{STEP * (i + 1) + OFF} {TARGET} {amts[i]} {mccs[i]} {new_m[i]} CA {chs[i]}"
            for i in range(N)]

def live(lines):
    s = socket.create_connection((HOST, PORT), timeout=10)
    time.sleep(1.5); print(s.recv(8192).decode())
    s.sendall(("\n".join(lines) + "\n\n").encode())
    time.sleep(3); s.settimeout(5)
    try: print(s.recv(8192).decode())
    except Exception as e: print('err', e)

if __name__ == '__main__':
    d = build_drain(); print("\n".join(d))
    if len(sys.argv) > 1 and sys.argv[1] == 'live': live(d)
