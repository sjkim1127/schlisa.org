#!/usr/bin/env python3
"""audit-blob: 규칙 TM-0578 만 길이(51)와 선택 조건(길이 mod 12 == 3)이 일치한다.

TM-0578 검사(바이트별):
    exposure = ((exposure * 163) ^ item ^ idx) & 255
    (item + exposure + idx * 23) & 255 == baseline[idx]
    마지막에 exposure == 175
exposure 를 먼저 정하면 item 은 (prev*163 ^ idx) ^ exposure 로 결정되므로
각 단계에서 가능한 exposure(0..255)를 전수 확인하며 DFS 한다.
"""
import re
import sys

sys.path.insert(0, "files")
import audit_blob as m

src = open("files/audit_blob.py").read()
mt = re.search(r"def audit_rule_0578\(instruction\):.*?baseline = \[([^\]]*)\]", src, re.S)
B = [int(x) for x in mt.group(1).split(",")]
N = len(B)
assert N == 51 and m._select_rule("A" * N) == m.AML_RULEBOOK.index(m.audit_rule_0578)


def solutions(printable_only=True, limit=50):
    out = []

    def dfs(idx, exp, acc):
        if len(out) >= limit:
            return
        if idx == N:
            if exp == 175:
                out.append(bytes(acc))
            return
        base = (exp * 163) & 255
        for e in range(256):
            item = (base ^ idx) ^ e
            if ((item + e + idx * 23) & 255) != B[idx]:
                continue
            if printable_only and not (32 <= item < 127):
                continue
            dfs(idx + 1, e, acc + [item])

    dfs(0, 0x2C, [])
    return out


if __name__ == "__main__":
    sols = solutions()
    print("후보 수(printable ASCII):", len(sols))
    for s in sols[:10]:
        text = s.decode()
        print(repr(text), "screen ->", m.screen(text))
