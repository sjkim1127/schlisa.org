import csv, base64
def score(amount, hour, country, dev, mask=None):
    h = hour % 24; d = dev % 100
    s = ((3*amount) ^ 0x82) + ((h//4) % 3) + country*16 + (d//4)*5
    s ^= (amount + d)
    s += h*country
    s += 17
    return s & mask if mask else s
for name, mask in (("unbounded", None), ("u32", 0xffffffff)):
    bad = []
    for r in csv.DictReader(open("files/Transactions_Logs.csv")):
        a,h,c,d = int(r["amount"]),int(r["hour"]),int(r["country"]),int(r["device_score"])
        if score(a,h,c,d,mask) != int(r["risk_score"]):
            bad.append(r)
    print(name, "mismatches:", len(bad))
    if len(bad) == 1:
        r = bad[0]; print(r["transaction_id"], r["risk_score"], "->", score(int(r["amount"]),int(r["hour"]),int(r["country"]),int(r["device_score"]),mask))
        print(base64.b64decode(r["note"]).decode())
