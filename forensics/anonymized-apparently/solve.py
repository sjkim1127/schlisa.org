#!/usr/bin/env python3
import csv, glob, hashlib, os, sys, urllib.parse, urllib.request
import pydicom

D = os.path.dirname(os.path.abspath(__file__))
FILES = os.path.join(D, "files")
BASE = "https://anonymized.ctf.schlisa.org"

def make_uid(name, by, ts):
    h = hashlib.sha256(f"{name}|{by}|{ts}".encode()).hexdigest()
    return "1.2.826.0.1." + str(int(h[:24], 16))

def load_dcm():
    out = []
    for p in sorted(glob.glob(os.path.join(FILES, "dcm", "**", "*.dcm"), recursive=True)):
        ds = pydicom.dcmread(p, stop_before_pixels=True)
        out.append((p, ds))
    return out

def identify():
    pats = list(csv.DictReader(open(os.path.join(FILES, "appointments.csv"))))
    studies = load_dcm()
    matches = []
    for p, ds in studies:
        ts = str(ds.StudyDate) + str(ds.StudyTime)
        for r in pats:
            if make_uid(r["name"], r["birth_year"], ts) == str(ds.StudyInstanceUID):
                matches.append((r, p, ds))
    return matches

def live_fetch(r, ds):
    q = urllib.parse.urlencode({"name": r["name"], "birth_year": r["birth_year"]})
    url = f"{BASE}/wado/{ds.StudyInstanceUID}/{ds.SeriesInstanceUID}/{ds.SOPInstanceUID}?{q}"
    print("GET", url, file=sys.stderr)
    with urllib.request.urlopen(urllib.request.Request(url), timeout=30) as resp:
        return resp.read()

if __name__ == "__main__":
    m = identify()
    for r, p, ds in m:
        print(r["name"], r["birth_year"], "release=" + r["release_requested"], os.path.basename(p), ds.StudyDate, ds.StudyTime)
    if "--live" in sys.argv:
        appr = [x for x in m if x[0]["release_requested"].strip().upper() == "YES"]
        assert len(appr) == 1, appr
        data = live_fetch(appr[0][0], appr[0][2])
        p = os.path.join(FILES, "original.dcm")
        open(p, "wb").write(data)
        print(pydicom.dcmread(p)[0x10, 0x21B0].value)
