#!/usr/bin/env python3
"""pwntools 템플릿 — ./ctf pwn pwn/exp.py --os ubuntu-22.04

CI 에는 tty 가 없으므로 io.interactive() 는 로컬 디버깅용입니다.
원격 문제는 아래처럼 '스크립트로' 끝까지 밀어야 합니다.
"""
import os
import sys

from pwn import *

BIN = os.environ.get("BIN", "./chall")
HOST = os.environ.get("HOST", "")
PORT = int(os.environ.get("PORT", "0") or 0)

context.log_level = os.environ.get("LOG", "info")
context.arch = os.environ.get("ARCH", "amd64")
if os.path.exists(BIN):
    context.binary = elf = ELF(BIN, checksec=False)


def start():
    if HOST and PORT:
        return remote(HOST, PORT)
    if os.path.exists(BIN):
        return process(BIN)
    raise SystemExit("BIN 파일이 없고 HOST/PORT 도 없습니다")


io = start()


def at(addr, size=8):
    return flat({0: addr}, length=size)


def main():
    # 예시: 프롬프트 읽고 페이로드 전송
    print(io.recvuntil(b"> ", timeout=2))
    io.sendline(b"0000")
    io.interactive()


if __name__ == "__main__":
    main()
