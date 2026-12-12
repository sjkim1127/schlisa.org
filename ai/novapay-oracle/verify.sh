#!/bin/sh
# offline: builds the drain sequence and checks local constraints (live run: python3 solve.py live)
cd "$(dirname "$0")" && python3 - <<'P'
import solve
d=solve.build_drain(); used={r[5] for r in solve.load() if r[2]==solve.TARGET}
assert len(d)>=10 and len({l.split()[0] for l in d})>=10 and not any(l.split()[4] in used for l in d)
print("offline OK", len(d), "txns")
P
