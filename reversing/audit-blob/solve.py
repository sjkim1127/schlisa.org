#!/usr/bin/env python3
"""Audit Blob: audit_rule_0578 역산 (DFS). 사용: python3 solve.py [files/audit_blob.py]"""
import re, sys, subprocess

path = sys.argv[1] if len(sys.argv) > 1 else "files/audit_blob.py"
src = open(path).read()
body = re.search(r"def audit_rule_0578\(.*?(?=\ndef )", src, re.S).group(0)
base = [int(x) for x in re.search(r"baseline = \[([^\]]*)\]", body).group(1).split(",")]
N = int(re.search(r"len\(data\) != (\d+)", body).group(1))
e0 = int(re.search(r"exposure = (0x[0-9a-f]+|\d+)", body).group(1), 0)
final = int(re.search(r"exposure == (\d+)", body).group(1))
assert len(base) == N

sols = []
def dfs(i, e, acc):
    if i == N:
        if e == final: sols.append(bytes(acc))
        return
    for x in range(256):
        ne = ((e * 163) ^ x ^ i) & 255
        if ((x + ne + i * 23) & 255) == base[i]:
            dfs(i + 1, ne, acc + [x])
dfs(0, e0, [])
print(len(sols), "solutions")
for s in sols:
    print(s)
    print(subprocess.run([sys.executable, path, s.decode("latin1")], capture_output=True, text=True).stdout.strip())
