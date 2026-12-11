#!/usr/bin/env python3
"""angr 템플릿 — ./ctf rev rev/angr_template.py

사용 예 (타깃은 out/ 에 두고 아티팩트로 받아옴):
  ./ctf rev --cmd "python3 rev/angr_template.py ./out/chall 0x401136"
"""
import sys

import angr

try:  # angr 10+ 는 claripy 를 angr 안으로 합쳤습니다
    from angr import claripy
except ImportError:
    import claripy

BIN = sys.argv[1] if len(sys.argv) > 1 else "./out/chall"
FIND = int(sys.argv[2], 0) if len(sys.argv) > 2 else None

proj = angr.Project(BIN, auto_load_libs=False)
print("arch:", proj.arch, "entry:", hex(proj.entry))

# stdin 32바이트를 심볼릭으로
flag = claripy.BVS("flag", 8 * 32)
state = proj.factory.entry_state(
    add_options={angr.options.ZERO_FILL_UNCONSTRAINED_MEMORY, angr.options.ZERO_FILL_UNCONSTRAINED_REGISTERS},
)
state.posix.stdin = angr.SimFile("stdin", content=flag, has_end=True)

simgr = proj.factory.simgr(state)
if FIND is not None:
    simgr.explore(find=FIND, avoid=lambda s: False, num_find=1)
    if simgr.found:
        s = simgr.found[0]
        out = s.solver.eval(flag, cast_to=bytes)
        print("FOUND:", out)
        print("FLAG?:", s.posix.dumps(1))
    else:
        print("not found — find 주소/조건 확인")
else:
    print("usage: angr_template.py <binary> <find_addr>")
