# Ghost Driver

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

## Writeup (SOLVED) — flag `LISATHON{bLfOiekE}`

1. **Real vs deepfake.** No metadata/chunks. The high-pass residual spectrum separates 12 smooth-spectrum "real" photos (6,7,10,23,24,34,45,46,47,54,71,78) from 68 band-limited/upsampled deepfakes (blocky/checkerboard residual, FFT lobes). `solve.py: spec_feat` (> -0.7 => real).
2. **Whose face.** ArcFace (insightface buffalo_l, face padded 400px so SCRFD detects it; `arcface_embed.py`) gives same-identity cosine 0.75-0.95 vs ~0.1 otherwise: 8 victims (each = one real photo + 5..12 deepfakes; real photos 47,78,54,7,46,45,24,10) and 4 customers with no deepfakes (6,23,34,71). Every deepfake's best real anchor is >0.79 vs <0.35 for the runner-up.
3. **Hiding channel.** Every image has an 8-aligned face rectangle (~580x800) whose LSB plane (all R,G,B) is a repeated 8-bit pattern, identical on every row; outside it the LSB is pure noise. Reading the rect LSBs x-major, channels R,G,B, MSB first gives ONE byte per image (all < 128; G = R rotl 3, B = R rotl 6 confirm the interleaving). Individually the bytes look random.
4. **Secret sharing.** For each victim, XOR of the bytes of its *passed* deepfakes (excluding the real photo and failed attempts) is one character; for all 8 victims it is a letter (chance ~0.07%), whereas other subsets (incl. failed fakes or the real photo) give garbage. Ordering victims by the time their first passed deepfake unlocked a car (unlocks.csv): b(47) L(78) f(54) O(7) i(46) e(45) k(24) E(10) => `bLfOiekE`.

Repro: `cd files && unzip ghost_driver.zip && cd .. && ./verify.sh` (solve.py has the ArcFace clusters hard-coded; `arcface_embed.py` regenerates embeddings).
Caveat: flag not submitted/confirmed against the platform (offline); confidence rests on the 8/8 letters XOR structure.
