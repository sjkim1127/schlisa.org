#!/usr/bin/env python3
"""hauscloud_client.py -- a tiny in-scope client for the HausCloud bug-bounty triage portal.

The scope is small on purpose: start a session, read your own 46-bit voucher one bit at a time,
then submit it. This client does exactly that and nothing else -- it never touches a path outside
/api/, sends no scanner User-Agent and no payloads. The portal sandboxes out-of-scope traffic, so
staying in scope is also how you avoid wasting rounds.

  python3 hauscloud_client.py http://HOST:PORT
"""
import json, sys, time, urllib.request, urllib.error

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:9314").rstrip("/")


def call(path, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(BASE + path, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def main():
    _, s = call("/api/session")
    sid, bits = s["session"], s["voucher_bits"]
    print(f"session {sid}, voucher is {bits} bits; one probe per {s['rules']['interval_s']} s")
    voucher = 0
    i = 0
    while i < bits:
        c, r = call("/api/probe", {"session": sid, "index": i})
        if c == 429:                                         # the deliberate cadence; wait it out
            time.sleep(r.get("retry_after_s", 1) + 0.2); continue
        voucher |= r["bit"] << i
        print(f"  round {r['round']}: bit[{i}] = {r['bit']}")
        i += 1
    while True:
        c, r = call("/api/unlock", {"session": sid, "voucher": voucher})
        if r.get("paid"):
            print("PAYOUT:", r["payout"]); return
        if "payouts clear only" in r.get("error", ""):
            time.sleep(1); continue
        print("unlock said:", r); return


if __name__ == "__main__":
    main()
