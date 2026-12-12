#!/usr/bin/env python3
"""Rebuild the confidential CEF from the noisy tables.
1) recover.py: published Laplace draws are unrounded -> each noise value encodes a 32-bit MT19937 output;
   first 624 give the full state, the rest is predicted => exact true cell values.
2) CP-SAT: find person-count vector consistent with all 7 exact tables; enumerate until SHA-256 == seal.
"""
import sys, os, json, hashlib, subprocess, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "files", "census"))
import dp_release as dp
from ortools.sat.python import cp_model

if not os.path.exists(f"{HERE}/true_tables.json"):
    subprocess.check_call([sys.executable, f"{HERE}/recover.py"])
T = json.load(open(f"{HERE}/true_tables.json"))
seal = open(f"{HERE}/files/census/integrity_seal.txt").read().split("=")[1].strip()

m = cp_model.CpModel()
X = {}
for b in dp.BLOCKS:
    for r in dp.RELATIONSHIPS:
        if (r == "GQ") != (b == 1005) and r == "GQ": continue
        for s in dp.SEXES:
            for a in dp.AGES:
                for bp in dp.BIRTHPLACES:
                    X[b, r, s, a, bp] = m.NewIntVar(0, 20, f"x{b}{r}{s}{a}{bp}")
print("vars", len(X))

def tab(tid, dims, universe=lambda k: True, stat="count"):
    cells = {}
    for k, v in X.items():
        if not universe(k): continue
        key = tuple(d(k) for d in dims)
        cells.setdefault(key, []).append(v if stat == "count" else k[3] * v)
    return cells
def S(l): return sum(l) if l else 0

blk = lambda k: str(k[0]); rel = lambda k: k[1]; sex = lambda k: k[2]; age = lambda k: k[3]; bpl = lambda k: k[4]
g1 = lambda k: dp.group_of(k[3], dp.P1_AGE_GROUPS)
g10 = lambda k: dp.group_of(k[3], dp.TEN_YEAR_GROUPS)
specs = {
 "P1": ((blk, sex, g1), lambda k: True, "count"),
 "P2": ((blk, sex, lambda k: str(k[3])), lambda k: k[3] < 20, "count"),
 "P3": ((sex, lambda k: str(k[3]), bpl), lambda k: True, "count"),
 "P4": ((blk, bpl, sex), lambda k: True, "count"),
 "P5": ((rel, sex, g10), lambda k: True, "count"),
 "P6": ((blk, rel, sex), lambda k: True, "age"),
 "H1": ((blk, sex, bpl), lambda k: k[1] == "HH", "count"),
}
for tid, (dims, uni, stat) in specs.items():
    cells = tab(tid, dims, uni, stat)
    n = 0
    for row in T[tid]:
        key = tuple(row[:-1]); val = row[-1]
        m.Add(S(cells.get(key, [])) == val); n += 1
    print(tid, n, "constraints")

class CB(cp_model.CpSolverSolutionCallback):
    def __init__(self):
        super().__init__(); self.n = 0; self.found = None
    def on_solution_callback(self):
        persons = []
        for k, v in X.items():
            c = self.Value(v)
            for _ in range(c):
                persons.append(dp.Person(dict(block=k[0], relationship=k[1], sex=k[2], age=k[3], birthplace=k[4])))
        self.n += 1
        c = dp.canonical_cef(persons)
        if hashlib.sha256(c).hexdigest() == seal:
            self.found = c; self.StopSearch()
solver = cp_model.CpSolver()
solver.parameters.enumerate_all_solutions = True
solver.parameters.num_workers = 1
solver.parameters.max_time_in_seconds = 1500
cb = CB()
st = solver.Solve(m, cb)
print("status", solver.StatusName(st), "solutions seen", cb.n)
if cb.found:
    open(f"{HERE}/cef_rebuilt.csv", "wb").write(cb.found)
    flag = "LISATHON{" + hashlib.sha256(b"LISATHON-CENSUS|" + cb.found).hexdigest()[:32] + "}"
    print(flag)
    open(f"{HERE}/flag.txt", "w").write(flag + "\n")
else:
    sys.exit("no seal match")
