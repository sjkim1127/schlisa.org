#!/usr/bin/env python3
"""pwn 툴체인 검증 — ./ctf pwn scripts/pwn-smoke.py

pwntools/z3 import, 보호기법 도구(checksec), ROPgadget, gef/pwndbg 존재를 확인합니다.
"""
import importlib.metadata as md
import os
import shutil
import subprocess
import sys

HOME = os.path.expanduser("~")
TOOLS = os.environ.get("CTF_TOOLS_DIR", f"{HOME}/.ctf-tools")

ok = True


def check(label: str, passed: bool, detail: str = "") -> None:
    global ok
    print(f"  {'ok  ' if passed else 'FAIL'} {label} {detail}".rstrip())
    if not passed:
        ok = False


def run(cmd: list[str]) -> str:
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        return (out.stdout or out.stderr).strip().splitlines()[0] if (out.stdout or out.stderr) else ""
    except Exception:  # noqa: BLE001
        return ""


for mod in ("pwn", "z3", "capstone", "unicorn"):
    try:
        __import__(mod)
        check(f"import {mod}", True)
    except Exception as exc:  # noqa: BLE001
        check(f"import {mod}", False, str(exc))

print("  pwntools", md.version("pwntools"))

check("checksec", bool(shutil.which("checksec")), run(["checksec", "--version"]))
check("ROPgadget", bool(shutil.which("ROPgadget")), run(["ROPgadget", "--version"]))
check("one_gadget", bool(shutil.which("one_gadget")), run(["one_gadget", "--version"]))

checksec_out = run(["checksec", "--file=/bin/ls"])
check("checksec /bin/ls", bool(checksec_out), checksec_out[:60])
rop_out = subprocess.run(["ROPgadget", "--binary", "/bin/ls", "--only", "pop|ret"],
                         capture_output=True, text=True).stdout if shutil.which("ROPgadget") else ""
check("ROPgadget /bin/ls", "0x" in rop_out)

check("gef.py", os.path.isfile(f"{TOOLS}/bin/gef.py"))
check("pwndbg 소스", os.path.isdir(f"{TOOLS}/pwndbg/.git"))
check("pwndbg venv", os.path.isdir(f"{TOOLS}/pwndbg-venv") or os.path.isdir(f"{HOME}/.pwndbg"))

print("result:", "OK" if ok else "FAIL")
sys.exit(0 if ok else 1)
