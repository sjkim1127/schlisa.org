#!/usr/bin/env python3
# Normal path (no ADAPT_COMPAT): main -> sub_12b0(key) -> on success sub_1260 prints flag.
# ADAPT_COMPAT path (sub_11e0) is the decoy the decompiler highlights.
import struct, sys, pathlib
d = pathlib.Path(__file__).with_name('files').joinpath('secondopinion').read_bytes()
# rodata vaddr == file offset for this binary
tgt = bytes.fromhex('293e3f32303b3f0e120a0a0c09093700') + bytes.fromhex('19340a1f0b0a')
mask = d[0x2120:0x2130]
key = bytes((tgt[i] ^ (0x5a + i)) & 0xff for i in range(22))  # mask[i]==0x5a+i
assert all(mask[i] == 0x5a + i for i in range(16))
blob = d[0x2080:0x2080 + 0x3b]
flag = bytes(b ^ i ^ 0x3c for i, b in enumerate(blob)).decode()
print("key :", key.decode(), file=sys.stderr)
print(flag)
