# Dead Drop DNS

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

## Writeup (solved)

**Principle**: memory image holds the implant config (`C2CONFIG|XORKEY=5A5A5A5A|DGA_SEED=beacon-2026`, `md5(seed+YYYYMMDD+seq2)[:12].com`, `DNS_TXT_BASE32_XOR`). The PCAP spans 2026-11-28..30; only the 11-29 DGA domains (seq 00–07) got TXT answers of form `seq:BASE32`.

**Steps**
1. `strings 64_mem.raw` → config (key, seed, DGA algo).
2. Recompute md5(seed+date+seq) for each day/seq; match against queried domains → 20261129 seq 00..07 are the real chunks (other days' domains get no answer / decoys).
3. Concatenate chunks by seq, base32-decode, XOR with repeating 5A5A5A5A → plaintext report containing the flag.

**Repro**: `./verify.sh` (runs `solve.py`).

**Flag**: `LISATHON{dga_r3c0nstruct10n_dns_txt_3xf1l}`
