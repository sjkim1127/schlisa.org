# Ghost in the Gantry

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

The flag is split into three DICOM sites.

1. Private tag (0009,1001), creator "STG 1.0", in the image: `LISATHON{d1c0m_`
2. LSB plane of the 16-bit PixelData (row-major, MSB-first bit packing), NUL-terminated: `gsps_pr1v4t3_t4g_`
3. Presentation-state text object, (0070,0008) > (0070,0006) Unformatted Text Value, on layer "MEASUREMENTS": `w1nd0w3d_p1x3ls}`

Repro: `python3 solve.py` (or `./verify.sh`).

Flag: `LISATHON{d1c0m_gsps_pr1v4t3_t4g_w1nd0w3d_p1x3ls}`
