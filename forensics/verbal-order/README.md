# verbal-order — Writeup

**Flag:** `LISATHON{WEEKEND_PRINTED}`

## What was done to the audio
`order_call.flac` (16 kHz mono, 44 s) is a fresh synthetic call into which the doctor's reply
(**23.6–30.0 s**, "40 milligrams. That dose is authorized, record it under my name.") was spliced from two
earlier calls on the same line:

| piece in disputed call | source | source time | evidence |
|---|---|---|---|
| "40 milligrams" (+ trailing silence), ~23.7–25.4 s | `call_29` ("40 milligrams" ~14.1 s) | 14.13 s | 60 Hz hum residual 0.0005 vs ≥0.0027 for every other call |
| "That dose is authorized, record it under my name", 26.2–30.0 s | `call_09` ("That dose is authorized…" ~13.0 s) | 12.74 s | hum residual 0.0005 vs ≥0.0022 for every other call |

## Evidence
1. **Noise floor step.** High-pass (>5.2 kHz) noise std is 17.4 everywhere except 16.69 inside 23.6–30.0 s
   (single change-point analysis, boundaries 23.6 / 30.0 s, log-lik gain ≈134; archive calls are homogeneous, gain ≈20).
   The 60 Hz hum amplitude (327) and phase are continuous across the edges, so a naive hum-continuity check sees nothing.
2. **Hum (ENF) fingerprint.** Every call has a hum with its own wandering frequency (±0.3 Hz). The complex 57–63 Hz
   analytic signal of a disputed-call window was cross-correlated against every archive call at all lags
   (residual = 1−|NCC|²). Outside the region nothing matches (residual ≥0.01 for 2.5 s windows = chance). Inside, the hum
   is a sample-accurate copy of the source call's hum at the same position as the words are in that call:
   `23.7–25.4 s → call_29 @14.13 s`, `26.2–30.0 s → call_09 @12.74 s`. (Beware: the hum inside a spoken phrase is
   similar across all calls that say that phrase — the same TTS clip — so only windows including the silence after
   the phrase discriminate the source; that is why the windows run into the following silence.)
   The synthesized speech itself is not a sample copy (every call is a separate rendering), so waveform/spectrogram
   matching of the words fails; hum/noise are the forensic link.
3. **Authorization code.** Each call ends with 7 DTMF tones (Goertzel, 697–941/1209–1633 Hz) = a T9 keypad word:
   call_29 `9335363` = **weekend**, call_09 `7746833` = **printed** (the disputed call's own `2432533` = "checked").
   Flag = the two source calls' words in the order the recording presents them (40 mg piece first).

## Reproduce
```
./verify.sh          # runs solve.py (unzips archive, ffmpeg decode, scans, DTMF decode) and compares with flag.txt
```
Needs python3 + numpy/scipy, ffmpeg, /usr/share/dict/words (T9 dictionary).
