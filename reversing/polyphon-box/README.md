# polyphon-box

- 분야: reversing
- 상태: todo

## 관찰

## 시도

## 결론

### Status: PARTIAL — audio restored & digest-verified, music identification NOT done

**Part 1 — restoring the tracks (done, reproducible: `python3 solve.py` / `./verify.sh`)**

`polyphon_box` is a static x86-64 ELF. Decompiled (kuna/r2) pipeline per track `t` (header 0x28 B: `PPX2`, 4 tracks, 512 blocks, 320 samples/block, rate=16000, 64, 4 x u32 digests; then 4 x 64 B VM programs; then 4 x 0x14000 B ciphertext = 512 blocks x 160 B of 4-bit ADPCM):

1. A 13-opcode register VM (8 x u32 regs, init `r0=t*0x9e3779b9^'PPX2'`, `r1=t*0x85a308d3+0x243f6a88`, `r2=t*0x03707344^0x13198a2e`) runs the 16-instruction program; the result regs are the key material (`r0` shuffle key, `r1..r4` cipher seed, `r5` predictor taps, `r6` initial step).
2. Each block is XORed with an ARX keystream (6 rounds x 10 x 16 B, seeded from FNV-style running hash of the decrypted bytes), the block is taken from a **Feistel-shuffled position** `perm(block, r0)`, and the FNV-1a over all decrypted bytes is the "integrity digest".
3. ADPCM (4-bit, 2-tap predictor `(c1*y1+c2*y2)>>8`, step table) -> 16-bit samples.

The shipped player had one real bug (found by black-box checking: my Python port reproduced its *wrong* digests exactly; then I used the fact that block 0 only decrypts to valid-looking ADPCM at a different shuffle position -> `q(0)=167` instead of `144`): **the shuffle Feistel must consume the key bytes of `r0` from the most-significant byte down and start with the 5-bit half**; the player used LSB-first and the other half first. With that fix all four FNV digests match (`64eaf69d f7f8f134 9cdea7f9 19cd44a4`).

The player's *output stage* is additionally "garbling" on purpose and must NOT be replicated: it multiplies every sample by `sin(2*pi*1137*n/rate)` (ring modulation), time-reverses the odd tracks, sums the 4 tracks to one mono channel and writes the WAV header with `rate/2` (8 kHz). `solve.py` just writes each track as 16 kHz mono PCM (`out/track1..4.wav`, 10.24 s each).

**Part 2 — naming the pieces (NOT solved)**
Observations only (A4=440 Hz equal temperament reference):
- Each track is polyphonic (sawtooth/harmonic-rich voices, sustained chords) with a **per-note vibrato of ~+-5 % at 4.83 Hz whose phase restarts at every note onset** (so partials look like "W" shapes in a spectrogram; a plain pitch tracker is smeared).
- Track 1: tuning ~ +49 cents sharp (A~452 Hz); slow (~0.92 s/beat) chord sequence F | C | F | F | C | Bb | F | C | F (bass F2,C3,F2,F2,C3,A#2,F2,C3,F2) over a soprano A5/C6/A5 ..., one-beat pickup F5.
- Track 2: tuning ~ -48 cents; 0.24 s grid; notes E/B/E/B/E/B/E/G#, B, A, F#, A ... (E-major-ish), bass E2.
- Track 3: ~A440; sustained bass F2 -> G2/G#2 -> E2 (long) with chords above; ~0.24 s/step at 4.2-9 s.
- Track 4: a repeated pedal note ~611 Hz (and 1212 Hz) throughout, rising glissando-like runs at 1.3-2.3 s, bass E2/F2/A2.
No confident identification was reached, so `answer.txt` / `flag.txt` do not exist. `vault.py "<passphrase>"` implements the vault (PBKDF2-HMAC-SHA256 200000 it, SHA256(dk||u32le(ctr)) CTR) and prints the plaintext when it starts with `LISATHON{`; `verify.sh` will use `answer.txt` once the 4 names are known.

Files: `solve.py` (restore tracks), `vault.py`, `verify.sh`, `fast.c` (C re-implementation used for brute-force checks), `analysis/` (spectral helper scripts, not needed for solving).

### Naming attempts (no match, work stopped)
Vault oracle search (`brute.py`, PBKDF2 first-9-byte check, ~350-600 candidates/s) over family pools (BWV/K/RV/L), a ~220 famous-piece pool and full catalog ranges (BWV1-1130, K1-626, RV1-810, L1-150, D1-965, HWV1-620, S1-1000, OP<n>[N<m>] for ~20 composers) never matched.
Hints from the player (not verified): out/track1 (wav0) = Vivaldi Spring RV269; out/track2 (wav1) = Tchaikovsky Waltz of the Flowers (OP71/OP71A/N13/N8 variants tried); out/track3 maybe Beethoven 5th OP67; out/track4 maybe Für Elise WoO59 (tried as WOO59/OP173 only in the pool). My own audio reading had track 2 as Spring/EKN-like. All placements/permutations of the three known pieces with an unknown fourth were tried; nothing opened the vault. `.status` = blocked.

## 해결 (최종 — 위의 BLOCKED 메모보다 우선)

트랙 복원은 위 Part 1 로 완료(다이제스트 4개 일치). 곡 식별은 오디오 분석 + 사용자 힌트 + 금고 전수 검증으로 확정했다.

| 트랙 | 곡 | 비고 |
|---|---|---|
| 1 | VIVALDI:RV269 (봄 1악장) | 사용자 힌트(wav0) 적중 |
| 2 | MOZART:K525 (아이네 클라이네 나흐트무지크 1악장) | 크로마 매칭 z≈3.9 (꽃의 왈츠 힌트는 틀렸음) |
| 3 | BEETHOVEN:OP67 (교향곡 5번) | 사용자 추정 적중 |
| 4 | TCHAIKOVSKY:OP20 (백조의 호수) | 엘리제 추정은 틀렸고 전수 검색에서 발견 |

- 1, 2, 3 을 고정한 뒤 트랙 4 를 곡 풀(793개) 전체에서 훑어 찾았다. 금고는 유일한 오라클이며 한 글자만 달라도 열리지 않음(`OP20`→`OP21` 실패 확인).
- 답안: `VIVALDI:RV269|MOZART:K525|BEETHOVEN:OP67|TCHAIKOVSKY:OP20`, 재현: `./verify.sh`.
- 교훈: 일부 트랙의 육감 식별은 틀릴 수 있으므로 일치 확인이 가능한 트랙부터 고정하고 나머지를 전수 탐색하는 편이 안전하다.
