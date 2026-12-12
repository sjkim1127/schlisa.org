#!/usr/bin/env python3
"""Dead Drop DNS: rebuild DGA from memory config, decode TXT answers (base32 + XOR 5A)."""
import base64, hashlib, re, sys, os, logging
logging.getLogger("scapy.runtime").setLevel(logging.ERROR)
from scapy.all import rdpcap, DNS
here = os.path.dirname(os.path.abspath(__file__))
mem = open(f"{here}/files/64_mem.raw", "rb").read()
cfg = re.search(rb"C2CONFIG\|XORKEY=([0-9A-F]+)\|DGA_SEED=([^\r\n\x00]+)", mem)
key = bytes.fromhex(cfg.group(1).decode()); seed = cfg.group(2).decode()
chunks = {}
for p in rdpcap(f"{here}/files/64_capture.pcap"):
    d = p[DNS]
    if not d.qr or not d.an or d.an.type != 16: continue
    dom = d.qd.qname.decode().rstrip(".")
    txt = b"".join(d.an.rdata).decode()
    m = re.match(r"(\d\d):([A-Z2-7=]+)$", txt)
    if not m: continue
    seq = m.group(1)
    for day in ("20261128", "20261129", "20261130"):
        if hashlib.md5((seed + day + seq).encode()).hexdigest()[:12] + ".com" == dom:
            chunks[int(seq)] = m.group(2); break
raw = b""
for s in sorted(chunks):
    c = chunks[s]; c += "=" * (-len(c) % 8)
    raw += base64.b32decode(c)
doc = bytes(b ^ key[i % len(key)] for i, b in enumerate(raw))
sys.stdout.write(doc.decode(errors="replace") + "\n")
