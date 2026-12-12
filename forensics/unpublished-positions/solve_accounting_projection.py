#!/usr/bin/env python3
import struct, sys, collections, pathlib
D = pathlib.Path(__file__).parent / "files"

def parse(path):
    b = pathlib.Path(path).read_bytes()
    assert b[:4] == b"RTGJ"
    ver, nb, day = struct.unpack_from("<HHI", b, 4); o = 12
    banks = []
    for _ in range(nb):
        c = b[o:o+8].rstrip(b"\0").decode(); bal, = struct.unpack_from("<q", b, o+8); banks.append((c, bal)); o += 16
    nc = b[o]; o += 1; curs = []
    for _ in range(nc):
        c = b[o:o+3].decode(); e = b[o+3]; r, = struct.unpack_from("<Q", b, o+4); curs.append((c, e, r)); o += 12
    recs = []
    while o < len(b):
        t, l = b[o], b[o+1]; p = b[o+2:o+2+l]; assert len(p) == l; o += 2 + l
        recs.append((t, p))
    return banks, curs, recs

def rhe(n, d):
    q, r = divmod(n, d)
    if 2*r > d or (2*r == d and q & 1): q += 1
    return q

def run(path, verbose=False):
    banks, curs, recs = parse(path)
    bal = [x[1] for x in banks]
    queues = [[] for _ in banks]   # list of [prio, seq, receiver, cur, amt, value]
    pays = {}
    def val(cur, amt):
        _, e, r = curs[cur]
        return rhe(amt * r, 10**e * 10**4)
    def release(b):
        wl = collections.deque([b])
        while wl:
            x = wl.popleft()
            q = queues[x]
            while q and bal[x] >= q[0]["v"]:
                p = q.pop(0)
                bal[x] -= p["v"]; bal[p["rcv"]] += p["v"]
                p["state"] = "settled"
                if p["rcv"] not in wl: wl.append(p["rcv"])
    stats = collections.Counter()
    for t, p in recs:
        stats[(t, len(p))] += 1
        if t == 1:
            seq, tm, s, r, c, pr, amt, op = struct.unpack("<IIBBBBQH", p)
            d = dict(seq=seq, snd=s, rcv=r, cur=c, pr=pr, amt=amt, v=val(c, amt), state="queued")
            pays[seq] = d
            q = queues[s]; q.append(d); q.sort(key=lambda z: (-z["pr"], z["seq"]))
            release(s)
        elif t == 2:
            seq, tm, ref, c, amt, op = struct.unpack("<IIIBQH", p)
            d = pays.get(ref)
            if d and d["state"] == "queued":
                d["cur"], d["amt"], d["v"] = c, amt, val(c, amt)
                release(d["snd"])
        elif t == 3:
            seq, tm, ref, op = struct.unpack("<IIIH", p)
            d = pays.get(ref)
            if d and d["state"] == "queued":
                queues[d["snd"]].remove(d); d["state"] = "cancelled"
                release(d["snd"])
        elif t == 4:
            for q in queues:
                for d in q: d["state"] = "rejected"
                q.clear()
        else:
            raise Exception("unknown type %d" % t)
    if verbose: print(stats, file=sys.stderr)
    return [(banks[i][0], bal[i]) for i in range(len(banks))]

def csv(res):
    return "bank,closing_balance_krw\n" + "".join(f"{c},{v}\n" for c, v in res)

if __name__ == "__main__":
    r9 = run(D/"journal_20261109.rtgj", True)
    exp = (D/"eod_positions_20261109.csv").read_text()
    ok = csv(r9) == exp
    print("9th matches:", ok)
    if not ok:
        for line in csv(r9).splitlines():
            if line not in exp.splitlines(): print("DIFF", line)
        sys.exit(1)
    r10 = run(D/"journal_20261110.rtgj", True)
    print(";".join(f"{c}={v}" for c, v in r10))
