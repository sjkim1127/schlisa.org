import json, sys, time, random, urllib.request, urllib.error
BASE = "http://54.180.3.100:32507"
def bits_from(oracle, n, c, e, known_bits, nbits=52, on_bit=None):
    """known_bits: list of already known low bits (LSB first). oracle(record_int)->parity (0 if frame bit clear)"""
    inv2 = pow(2, -1, n)
    ninv = pow(n, -1, 1 << nbits)
    m_low = sum(b << i for i, b in enumerate(known_bits))
    for j in range(len(known_bits), nbits):
        t = (-m_low * ninv) % (1 << j) if j else 0
        p = ((m_low + t * n) >> j) & 1
        rec = (c * pow(pow(inv2, j, n), e, n)) % n
        par = oracle(rec)
        b = par ^ p
        m_low |= b << j
        if on_bit: on_bit(j, b, m_low)
    return m_low

def sim():
    random.seed(7)
    from sympy import randprime
    p = randprime(2**1023, 2**1024); q = randprime(2**1023, 2**1024); n = p*q; e = 65537
    for trial in range(3):
        m = random.getrandbits(1996) << 52 | random.getrandbits(52)
        c = pow(m, e, n)
        d = pow(e, -1, (p-1)*(q-1))
        calls = [0]
        def oracle(rec):
            calls[0] += 1
            return pow(rec, d, n) & 1
        v = bits_from(oracle, n, c, e, [], 52)
        print("sim ok" if v == m % (1 << 52) else "SIM FAIL", calls[0])

def api(path, body=None):
    req = urllib.request.Request(BASE + path, method="POST" if body is not None else "GET")
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, data=json.dumps(body).encode() if body is not None else None, timeout=20) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as ex:
        try: return {"_http": ex.code, **json.loads(ex.read() or b"{}")}
        except Exception: return {"_http": ex.code}

def live():
    s = json.load(open("/tmp/gk/oddframe_session.json"))
    n = int(s["n"], 16); e = s["e"]; c = int(s["escrow_record"], 16); sess = s["session"]
    known = json.load(open("/tmp/gk/oddframe_known.json")) if len(sys.argv) > 2 else [0]
    last = [time.time()]
    def oracle(rec):
        while True:
            wait = 27.6 - (time.time() - last[0])
            if wait > 0: time.sleep(wait)
            r = api("/api/verify", {"session": sess, "record": hex(rec)})
            last[0] = time.time()
            print(time.strftime("%H:%M:%S"), r, flush=True)
            if "_http" in r:
                time.sleep(5)
                if r["_http"] in (429, 503): continue
                raise SystemExit("http error " + str(r))
            return 0 if r.get("frame") == "ok" else 1
    def on_bit(j, b, m_low):
        json.dump([(m_low >> i) & 1 for i in range(j + 1)], open("/tmp/gk/oddframe_known.json", "w"))
    v = bits_from(oracle, n, c, e, known, 52, on_bit)
    print("CODE", v, hex(v), flush=True)
    time.sleep(max(0, 27.6 - (time.time() - last[0])))
    r = api("/api/unlock", {"session": sess, "code": v})
    print("UNLOCK", r, flush=True)
    open("/tmp/gk/oddframe_unlock.json", "w").write(json.dumps(r))

if __name__ == "__main__":
    {"sim": sim, "live": live}[sys.argv[1]]()
