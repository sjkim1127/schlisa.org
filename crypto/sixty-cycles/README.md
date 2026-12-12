# sixty-cycles

- 분야: crypto
- 상태: todo

## 관찰

## 시도

## 결론

## Writeup (Sixty Cycles)

**Flag:** `LISATHON{s1xty_cycl3s_0n_a_f1fty_h3rtz_gr1d_1s_publ1c_3ntr0py}`

### Idea
The "physical entropy" is not secret: it is the *grid frequency history* at the boot time, and that is published
(NESO, Great Britain, 1 s resolution, `fnew-2026-11.csv`). Clues that the site is GB, not Korea:
`ntp=uk.pool.ntp.org`, 239.6 V, and the factory profile `mains_hz=60` is wrong for the site (grid is 50 Hz).
That is the title trap: the tool counts **60 cycles per sample**, so on a 50 Hz grid each sample is ~1.2 s long
(64 samples = 3840 cycles; boot.log "harvest 76.91 s" = 3840 cycles at ~49.93 Hz, which matches the NESO data).

### Reversing se22-vault (Kuna)
- `main` (0x4018b0): reads `mains_hz` (default 60) from `charger.conf`; capture file = stream of u32 LE zero-cross
  timestamps (µs). Sample i = `floor(mains_hz*1e8 / (t[60(i+1)] - t[60 i]))` as 16 bit = frequency in 0.01 Hz
  (e.g. 4995). 64 samples; health test: 8 identical consecutive samples => fail.
- KDF (0x402ee0): `h = SHA256("SE22/zc-pool/v2")`; for i in 0..63: `h = SHA256(h || LE16(f_i) || byte(i))`;
  `k0 = SHA256(h || LE32(created) || "dk")`; `enc = SHA256(k0||"enc")`, `mac = SHA256(k0||"mac")`.
- Vault `ZCV2`: created(4) hz(1) 64(1) len(2) nonce(12) ciphertext mac(32); ChaCha20 (IETF, block counter starts at 1) with
  `enc`, MAC = HMAC-SHA256(`mac`, header||ciphertext) (the MAC is the oracle). `created` = 2026-11-16 17:00:30 UTC.
- Reimplemented in `solve.py` and cross-checked against the real binary (sealed a test capture in docker, reopened it with Python).

### Recovering the capture
Take NESO 1 s frequency for 2026-11-16 UTC (SQL datastore API, one small query, cached in `files/gb_freq_window.json`),
integrate phase (linear interpolation of f between seconds), start at ~16:59:13 (boot.log harvest start), take the times of
every 60th zero crossing, quantise with the vault's formula. Start offset is swept in 5 ms steps; samples within 0.06 cHz of a
quantisation edge are tried both ways (<= 8 of them) and the HMAC picks the right one. Hit at start = 16:59:13.095 UTC:
f = 4997, 4997, 4996, ... 4995, 4995, 4995 (see `recovered_capture.json`).

### Repro
```
python3 solve.py     # fetches NESO data if not cached, prints flag, writes flag.txt
./verify.sh          # builds a capture with those 64 quantised values and opens maint.zcv with the real se22-vault (docker, amd64, no network)
```
