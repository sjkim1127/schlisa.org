import json, time, urllib.request
BASE="http://54.180.3.100:32503"
S=json.load(open("/tmp/gk/rp_session.json"))["session"]
def api(path, body=None):
    req=urllib.request.Request(BASE+path, method="POST" if body is not None else "GET")
    req.add_header("Content-Type","application/json")
    with urllib.request.urlopen(req, data=json.dumps(body).encode() if body is not None else None, timeout=20) as r:
        return json.loads(r.read())
def book():
    return api("/api/book?session="+S)
def reserve_above(b):
    names=[x["desk"] for x in b["book"]]
    return names.index("RESERVE") < names.index("you")   # sorted desc: RESERVE listed first => reserve > bid
lo, hi = 2251799813685249, 4503599627370494   # reserve in [lo,hi]
last=0
while True:
    b=book()
    if b.get("cleared"): print("CLEARED", b, flush=True); break
    mid=(lo+hi)//2
    wait=27.6-(time.time()-last)
    if wait>0: time.sleep(wait)
    r=api("/api/bid", {"session":S,"amount":mid}); last=time.time()
    time.sleep(1.5)
    b=book()
    if b.get("cleared"): print("CLEARED at", mid, b, flush=True); break
    names=[x["desk"] for x in b["book"]]
    amt=[x["amount"] for x in b["book"]]
    if reserve_above(b): lo=mid+1; d=">"
    else: hi=mid-1 if hi>mid else mid; d="<="
    print(time.strftime("%H:%M:%S"), "round", r.get("round"), "bid", mid, "reserve", d, "bid | range", lo, hi, "width", hi-lo, flush=True)
    if lo>hi: print("range collapsed", lo, hi, b, flush=True); break
