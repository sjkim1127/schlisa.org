# Second Opinion

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

# Writeup

**Principle.** The decompiler/xrefs highlight `sub_11e0` (legacy license check, XOR 0xAA table → decoy `1a2bf...` flag),
but it only runs when env `ADAPT_COMPAT` is set (`main`: `getenv("ADAPT_COMPAT") ? sub_11e0 : sub_12b0`).
A normal start (no env) runs `sub_12b0(argv[1])`: needs a 22-byte key with `key[i] ^ (0x5a+i) == target[i]`
(target = rodata 0x20c0 bytes `29 3e 3f 32 30 3b 3f 0e 12 0a 0a 0c 09 09 37 00` + `19 34 0a 1f 0b 0a`; the last qword compare at rsp+0xe overlaps bytes 14..21).
Key = `second_opinion_is_free`. On success `sub_1260` prints rodata 0x2080[0..0x3a] `^ i ^ 0x3c`.

**Repro.** `python3 solve.py` (prints key to stderr, flag to stdout); `./verify.sh` runs the binary in amd64 Docker (`--network none`)
with the key and compares.

**Flag:** `LISATHON{d3ad_c0de_n3ver_runs_so_look_where_it_d035nt_4e91}`
