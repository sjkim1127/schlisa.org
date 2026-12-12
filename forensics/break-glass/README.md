# Break Glass (forensics, 385)

Flag: `LISATHON{0ld_b4ckups_m4k3_g00d_kn0wn_pl41nt3xt}` (in `flag.txt`; reproduced by `./verify.sh`)

## Writeup

### Situation
- Share: 14 files `*.lk9` = `"LK9\x01" | u64 len | body`, body = file XOR keystream.
- Keystream: per-file 64-bit LCG `x = A*x + C mod 2^64`, 2 bytes per step: `x>>56`, `(x>>48)&255`
  (top 16 bits). A, C unknown, initial state per file unknown.
- Backup: `journal.wal` (NBKWAL02) + zlib chunk store (2048-byte chunks, id = sha256[:10]).

### Backup traps
- WAL parses cleanly (CRC ok) through snapshot 1 (committed), snapshot 2 (committed), snapshot 3 (BEGIN, 6 FILE
  records, then a **torn record** at EOF, no COMMIT). Snapshot 3 does not contain the ledger, and no chunk is
  orphaned: the **current ledger (27462 bytes, rotated yesterday) is NOT in the backup**. Only v1 (25550 B) and
  v2 (25923 B, `entries=0207`) exist; they are older and carry no current phrase (decoys if used as the answer).
- But the ledger is append-only: chunks 1..11 (bytes 2048..24575) are identical in v1 and v2, and (verified below)
  in the current ledger too. Files unchanged since the backup (11 of them, sizes equal to the lk9 sizes) are fully known plaintext.

### Locker weakness (known plaintext on a truncated LCG)
1. Known keystream = ct XOR backup plaintext. Per step we see `h_n = top16(x_n)`.
2. **Recover A** (unknown, 64 bit): `z_n = x_{n+1}-x_n` obeys `z_{n+1} = A z_n` (kills C). Small integer vectors
   `c` with `sum c_i z_{n+i} = 0 (mod 2^64)` exist (|c| ~ 2^8 for d=8). Using only the 16-bit leaks, LLL on the lattice
   `{(c, sum c_i dh_{n+i} mod 2^16)}` gives 8 short independent vectors `c` (residual ~ |c| since error per term
   <1 unit of 2^48). Each gives a polynomial `sum c_i A^i = 0 mod 2^64`; Hensel-lifting bit by bit over all 8
   leaves one root: **A = 0x4a22025dad23b855**.
3. **Exact z1 = x2-x1 per file**: hidden-number problem, `A^k z1 ~ Z_k (+-2^48)` for 14 values, LLL/embedding. Then
   `x_{k+1} = x1 + sum z`, intersecting `top16(x_k) = h_k` over thousands of steps narrows x1 to a ~2^36 window
   (a constant shift of all states + `C += (1-A)*shift` is an undetectable symmetry, harmless).
4. **Common C**: `z = (A-1)x + C` with `A-1 = 4*odd` gives `x_g - x_f` mod 2^62 from the z's of any two files;
   11 files intersect consistently to a 2^33.5-wide window (sanity check: they all agree) -> C fixed up to that shift.
5. **Current ledger**: its chunks 2048..24575 XOR v2 plaintext give keystream; z1 and an anchor state at step 1025
   (`x = (z-C)/(A-1)` mod 2^62, top 2 bits fixed by the window). Run the LCG backward (A odd, invertible) to byte 0
   and forward to the end -> keystream for the whole file -> decrypt. Everything unknown (header chunk 0 and the
   new tail, 1539 bytes of new entries) now decrypts. Checks: known middle matches v2 exactly, no non-printable
   bytes, header `entries=0219` equals the 219 lines, last line timestamp = header `last=`.

### Result
Entry `2026-11-15T14:09:15+09:00 | dr.lee.mk | ... | master override phrase rotated to LISATHON{...}`
(only phrase line in the current ledger; yesterday afternoon relative to the 11-16 attack).

## Repro
```
cd forensics/break-glass/files && unzip -o 67_evidence.zip   # -> files/evidence
cd .. && ./verify.sh        # needs python3 + fpylll; ~ <1 min; writes ledger_current.log
```
Flag: `LISATHON{0ld_b4ckups_m4k3_g00d_kn0wn_pl41nt3xt}`
