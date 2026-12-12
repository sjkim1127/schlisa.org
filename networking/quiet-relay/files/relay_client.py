#!/usr/bin/env python3
"""relay_client.py -- a tiny in-lease client for the NordGrid historian relay.

Your lease names exactly one unit_id and one holding register. This client reads the lease and then
polls ONLY that unit/register, one bit of the 46-bit setpoint seal per cycle, and commits the seal.
It never enumerates other units or registers, sends no scanner User-Agent and no payloads. The relay
sandboxes out-of-lease polling, so polling only your own register is also how you avoid wasting cycles.

  python3 relay_client.py http://HOST:PORT
"""
import json, sys, time, urllib.request, urllib.error

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:9315").rstrip("/")


def call(path, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(BASE + path, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def main():
    _, s = call("/api/lease")
    sid, unit, reg, bits = s["session"], s["unit_id"], s["register"], s["seal_bits"]
    print(f"lease: unit {unit}, register {reg}; seal is {bits} bits; one poll per {s['rules']['interval_s']} s")
    got = {}
    while len(got) < bits:
        c, r = call("/api/poll", {"session": sid, "unit": unit, "register": reg})
        if c == 429:
            time.sleep(r.get("retry_after_s", 1) + 0.2); continue
        got[r["bit_index"]] = r["bit"]
        print(f"  round {r['round']}: bit[{r['bit_index']}] = {r['bit']}")
    seal = sum(b << i for i, b in got.items())
    while True:
        c, r = call("/api/commit", {"session": sid, "seal": seal})
        if r.get("committed"):
            print("TRIP LOG:", r["trip_log"]); return
        if "commits only" in r.get("error", ""):
            time.sleep(1); continue
        print("commit said:", r); return


if __name__ == "__main__":
    main()
