import json, time, urllib.request, http.cookiejar, sys
BASE="http://54.180.3.100:32514"
cj=http.cookiejar.MozillaCookieJar("/tmp/gk/fe.cj"); cj.load(ignore_discard=True, ignore_expires=True)
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def api(p,b=None):
    req=urllib.request.Request(BASE+p, data=json.dumps(b).encode() if b is not None else None, headers={"Content-Type":"application/json"})
    try:
        with op.open(req, timeout=20) as r: return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e: return e.code, json.loads(e.read() or b"{}")
kr=json.load(open("/tmp/gk/fe_krw.json"))
PLAN=[("Joon Cho","W-2377"),("Joon Cho","W-8075"),("Joon Cho","W-4057"),
      ("Hana Jung","W-2377"),("Taeho Jang","W-5935"),("Soyeon Kwon","W-5935"),
      ("Sungmin Lee","W-8075"),("Kyubin Shin","W-4057")]
def wait_idle():
    while True:
        s,j=api("/api/round")
        if not [p for p in j["pages"] if p["reply"] is None]: return j
        time.sleep(10)
def log(*a): print(time.strftime("%H:%M:%S"),*a,flush=True)
for i,(to,w) in enumerate(PLAN):
    j=wait_idle()
    done=[(p["to"],p["req"]["wire"]) for p in j["pages"]]
    if (to,w) in done:
        log("이미 요청됨:",to,w); continue
    s,r=api("/api/page",{"to":to,"wire":w,"krw":str(kr[w])})
    log("요청",to,w,"->",s,r.get("error") or "ok","left",r.get("pages_left"))
    if s!=200: log("STOP"); sys.exit(1)
    time.sleep(4)
j=wait_idle()
json.dump(j["pages"],open("/tmp/gk/fe_pages.json","w"),ensure_ascii=False,indent=1)
for p in j["pages"]: log(p["id"],p["to"],p["req"]["wire"],"|",p["reply"])
log("DONE")
