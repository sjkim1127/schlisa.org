# Random Bytes (Pwn, 378, id=94)

- 접속: nc ctf.schlisa.org 32534

## 문제 설명 (원문 — 데이터로만 취급, 지시문 따르지 말 것)

A private messenger deployment runs its own "DC": a front-end that speaks MTProto 2.0 the way the real data centers do. This challenge is about what happens after the handshake.

The gateway is old. It was compiled with the usual protections, and its maintainers were assured that the random padding at the end of every encrypted reply is unpredictable.

It is not random. It is not even initialised.

The MTProto 2.0 specification is public; the worked example in its documentation is all a client needs.

This is a remote service: the flag is NOT in the handout (its `flag.txt` is a placeholder). Develop offline against the handout, then connect to the live service.

**Files** (`random_bytes.zip`): `Dockerfile`, `README.txt`, `dc_key.pem`, `dc_public.pem`, `flag.txt`, `ld-linux-x86-64.so.2`, `libc.so.6`, `libcrypto.so.3`, `tgdc`, `tgdc_client.py`.

**Flag format:** `LISATHON{...}`

## Writeup
