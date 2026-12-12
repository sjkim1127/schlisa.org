#!/usr/bin/env python3
"""kinetic-vault: 릴 3개에서 읽은 단어 PRISM-ORBIT-GLIDE 로 vault.enc 를 복호한다.
릴 복원/단어 읽기는 fix.py(프레임 디코드), an9.py(lag-32 곱 몽타주) 참고."""
import hashlib, struct, sys, pathlib
base = pathlib.Path(__file__).parent
t = (base / "files" / "vault.enc").read_text().split("\n")
d = dict(x.split("=", 1) for x in t[1].split(";"))
salt = bytes.fromhex(d["salt"]); ct = bytes.fromhex(t[3].split("=")[1])
pw = sys.argv[1] if len(sys.argv) > 1 else "PRISM-ORBIT-GLIDE"
dk = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 200000, 32)
ks = b"".join(hashlib.sha256(dk + struct.pack("<I", i)).digest() for i in range((len(ct) + 31) // 32))
print(bytes(a ^ b for a, b in zip(ct, ks)).decode(errors="replace"))
