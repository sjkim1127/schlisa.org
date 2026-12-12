# Rolling Shutter (Misc, 190)

## Writeup
**Principle.** The lamp's light (indirectly lit wall/floor) is Manchester-modulated at ~3 kHz chip rate — far too fast to see, but a rolling-shutter CMOS samples each row at a different instant (~54.6 µs/row), so each frame's row-brightness profile is a ~29 ms slice of the waveform. 720 frames = 24 s of slices.

**Steps** (`solve.py`)
1. Per frame, mean over cols 300–700 per row; divide by temporal median (removes scene) and high-pass (removes the 120 Hz mains-flicker bands). Row axis is reversed (camera upside down, ISP rotates 180°) → sensor time runs bottom→top.
2. Chip = ~6.3 rows (runs of 1 or 2 chips only → Manchester). The RC-oscillator chip length drifts 6.345→6.31 rows over the clip; fit per frame, smooth.
3. Frame period 33.37 ms ≈ 612.2 rows (540 readout + ~72 blanking ≈ 11 unseen chips/frame). Stitch frames by chip-grid phase continuity: (P + ΔT0)/L must be an integer; P from the mains alias (≈610.6) and refined to 612.2; 4 frames = 386 chips, consistent with sync (D3 91) recurring every 400 chips.
4. Fold the global chip stream by packet phase (sync positions) and by message period; repeat-agreement peaks at 12 packets (0.999). Fill blanking gaps with the repeats, Manchester-decode, check CRC16 (all 12 pass), order by seq.

Message: `GLINT/2.3 node=HSM-B2-07 site=Byeolbit Savings Bank DC-2 | ceremony 2026-11-19 ZMK KCV 4C1F0A | courier token LISATHON{...} | next window 2026-12-01 02:00 | EOT`

**Repro:** `python3 solve.py` / `./verify.sh`

**Flag:** `LISATHON{th3_str1p35_4r3_t1m3_n0t_sp4c3}`
