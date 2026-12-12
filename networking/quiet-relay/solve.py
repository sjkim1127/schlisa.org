import json, sys, time, urllib.request, urllib.error
BASE="http://54.180.3.100:32522"
SID, UNIT, REG = "T94s6SVB5-Q8BbCRUJ203tYN", 102, 48550
def call(path, body=None):
    data=None if body is None else json.dumps(body).encode()
    req=urllib.request.Request(BASE+path,data=data,headers={"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(req,timeout=30) as r: return r.status,json.load(r)
    except urllib.error.HTTPError as e: return e.code,json.loads(e.read() or b"{}")
def log(*a): print(time.strftime("%H:%M:%S"),*a,flush=True)
log("session",SID,"unit",UNIT,"register",REG)
got={}
while len(got)<46:
    c,r=call("/api/poll",{"session":SID,"unit":UNIT,"register":REG})
    if c==429 or r.get("error")=="one round per interval":
        time.sleep(r.get("retry_after_s",1)+0.3); continue
    if "bit" not in r: log("poll 이상:",c,r); sys.exit(1)
    got[r["bit_index"]]=r["bit"]; log(f"round {r['round']}: bit[{r['bit_index']}] = {r['bit']}")
seal=sum(b<<i for i,b in got.items()); log("SEAL",seal)
json.dump({"session":SID,"seal":seal,"bits":got},open("/tmp/gk/relay2_state.json","w"))
while True:
    c,r=call("/api/commit",{"session":SID,"seal":seal})
    if r.get("committed"): log("TRIP LOG:",r["trip_log"]); open("/tmp/gk/relay2_commit.json","w").write(json.dumps(r)); break
    if "error" in r and ("interval" in r["error"] or "commits only" in r["error"]): time.sleep(r.get("retry_after_s",1)+0.5); continue
    log("commit said:",c,r); break
