import json, subprocess, sys, time, urllib.request, urllib.error

BASE = "https://gomoku.ctf.schlisa.org"
ENGINE = ["/tmp/gk/rapfi/pbrain-rapfi-macos-apple-silicon"]
THINK_MS = int(sys.argv[2]) if len(sys.argv) > 2 else 4000
gid = sys.argv[1]
LOG = open("/tmp/gk/play.log", "a")


def api(path, body=None):
    req = urllib.request.Request(BASE + path, method="POST" if body is not None else "GET")
    req.add_header("Content-Type", "application/json")
    data = json.dumps(body).encode() if body is not None else None
    try:
        with urllib.request.urlopen(req, data=data, timeout=15) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return {"_http": e.code, **json.loads(e.read() or b"{}")}


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.write(s + "\n"); LOG.flush()


def ask_engine(moves):
    inp = "START 15\nINFO thread_num 5\nINFO hash_size 1048576\nINFO timeout_turn %d\nINFO timeout_match 100000000\nINFO rule 0\nBOARD\n" % THINK_MS
    for m in moves:
        inp += "%d,%d,%d\n" % (m["x"], m["y"], 1 if m["color"] == 2 else 2)
    inp += "DONE\n"
    p = subprocess.run(ENGINE, input=inp, capture_output=True, text=True, timeout=60, cwd="/tmp/gk/rapfi")
    last = [l for l in p.stdout.splitlines() if l and not l.startswith("MESSAGE")]
    mv = [l for l in last if "," in l and l.replace(",", "").isdigit()]
    return tuple(int(v) for v in mv[-1].split(",")), "\n".join(l for l in p.stdout.splitlines() if l.startswith("MESSAGE"))[-300:]


def show(st):
    keys = {k: v for k, v in st.items() if k not in ("moves",)}
    log("STATE", json.dumps(keys), "moves=%d" % len(st.get("moves", [])))


if gid == "new":
    prev = json.load(open("/tmp/gk/prev.json"))
    st = api("/api/games", {"previous": prev["id"], "round": prev["round"]})
    gid = st["id"]
else:
    st = api("/api/games/" + gid)
show(st)
json.dump({"id": gid, "round": st.get("round")}, open("/tmp/gk/cur.json", "w"))
while True:
    if st.get("_http"):
        log("HTTP error", st); break
    status = st["status"]
    if status == "thinking":
        time.sleep(2); st = api("/api/games/" + gid); continue
    if status != "player_turn":
        log("END status", status); json.dump({"id": gid, "round": st.get("round")}, open("/tmp/gk/prev.json", "w")); log("moves", [(m["color"], m["x"], m["y"]) for m in st["moves"]]); break
    (x, y), msg = ask_engine(st["moves"])
    log("ply", st["ply"], "engine ->", (x, y), "| last black:", [(m["x"], m["y"]) for m in st["moves"] if m["color"] == 1][-1])
    time.sleep(3)
    st = api("/api/games/%s/moves" % gid, {"x": x, "y": y, "ply": st["ply"], "round": st["round"]})
    show(st)
    if st.get("_http"):
        break
    time.sleep(2)
