#!/usr/bin/env python3
import struct, sys, os
here = os.path.dirname(os.path.abspath(__file__))
data = open(os.path.join(here, "files/fw_unlock"), "rb").read()
# file offsets == vaddr for .rodata in this PIE (0x2000 region)
off = 0x2000
M = 0xffffffff
rol = lambda x, n: ((x << n) | (x >> (32 - n))) & M
ror = lambda x, n: ((x >> n) | (x << (32 - n))) & M
keys = struct.unpack("<4I", data[0x2150:0x2160])
target = (-0x378cc10f08383ded) & (2**64 - 1)
F = lambda x, k: rol((x + k) & M, 7) ^ ror(x ^ k, 3)

# forward check function (sub_14c0): state (a=v6, b=v3)
def fwd(a, b):
    for k in keys:
        a, b = b, F(b, k) ^ a
    return (b << 32) | a
a, b = target & M, target >> 32
for k in reversed(keys):
    a, b = b ^ F(a, k), a
assert fwd(a, b) == target
serial_bytes = struct.pack("<II", a, b)
serial = serial_bytes.hex()

# flag derivation (main accepted path): xorshift64 stream xor .rodata blob
x = struct.unpack("<Q", serial_bytes)[0] or 0x1234567
M64 = 2**64 - 1
stream = b""
for _ in range(9):
    x ^= (x << 13) & M64
    x ^= x >> 7
    x ^= (x << 17) & M64
    stream += struct.pack("<Q", x)
blob = data[0x2100:0x2144]
flag = bytes(p ^ q for p, q in zip(blob, stream)).decode()
print(serial)
print(flag)
