# Timestomp Tango — Writeup
Flag: `LISATHON{si_vs_fn_usn_j0urn4l_4ds_r3c0v3ry}`

## Principle
Malware `C:\ProgramData\Updater\svchost_update.exe` has `$STANDARD_INFORMATION` times stomped to 2019-05-01, but `$FILE_NAME` (MFT) times and the USN journal keep the real time: 2026-11-30 02:13:57.482193Z (FILETIME 134404784374821930), before the EDR's 02:14:03 process start. USN also shows BASIC_INFO_CHANGE (0x8000) at 02:14:44 = the stomp.
Persistence: Startup\updater.bat (launches the exe). The config is hidden in an alternate data stream `Q4_bonus_letter.docx:conf` (not visible in normal listings; USN reason 0x20 EXTEND/STREAM change at 02:14:31).

## Steps
1. disk.vhd is a dynamic VHD: flatten via BAT (see session), `fls -o 2048 -r`; `icat -o 2048 d.raw 64-128-4` gives the UPDCFG note: `seal=xor(sha256-ctr(key=sha256(ascii_decimal(install_filetime))))` + hex blob.
2. install_filetime = $FN crtime of MFT record 71 = 134404784374821930 (SI was stomped).
3. key = sha256("134404784374821930"); keystream = sha256(key || uint32_be(counter)); XOR the blob -> `incident_flag=LISATHON{...}` (counter encoding found by trying variants; BE32 gives clean plaintext).

Repro: `./verify.sh` (reads the blob and MFT directly via solve.py).
