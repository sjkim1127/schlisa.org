# Plug & Charge — token & checker reference

All material is synthetic. This document is the full, fair specification you need
to *verify* an existing token and to *produce* one the checker will accept. It
does not describe how to recover anything — that is the challenge.

## Curve and signature

- Curve: **secp256r1** (NIST P-256) — the curve ISO 15118 mandates for V2G.
- Hash: **SHA-256**. ECDSA with the hash reduced mod the curve order `n` (the
  digest is 256 bits, equal to the bit length of `n`, so there is no truncation).
- A signature is the pair `(r, s)`, each a 256-bit integer.

## Token format

`tokens.jsonl` has one JSON object per line. Example shape:

```json
{"iss":"CPO-LEGACY-01","evse":"KR-SEL-DP-2903","emaid":"KR-TBE-C780252-0",
 "kwh":50,"exp":"2027-02-15T17:11:00Z","sid":"fd4526e13cd44c3b",
 "sig":"<128 hex chars>"}
```

Fields:

| field | meaning |
| --- | --- |
| `iss`   | issuing operator id (maps to a key in `cpo_pubkeys.json`) |
| `evse`  | charge-point (EVSE) id |
| `emaid` | e-mobility account id the grant is issued to |
| `kwh`   | energy grant, integer |
| `exp`   | expiry, RFC 3339 UTC |
| `sid`   | session id |
| `sig`   | signature, lowercase hex of `r` (32 bytes) `‖` `s` (32 bytes) = 128 chars |

## Canonical message (what the signature covers)

The signature is computed over this exact byte string (UTF-8, lines joined by a
single `\n`, **no trailing newline**), in this fixed field order:

```
v2g.auth.v1
iss=<iss>
evse=<evse>
emaid=<emaid>
kwh=<kwh>
exp=<exp>
sid=<sid>
```

So for the example above the signed bytes are:

```
v2g.auth.v1
iss=CPO-LEGACY-01
evse=KR-SEL-DP-2903
emaid=KR-TBE-C780252-0
kwh=50
exp=2027-02-15T17:11:00Z
sid=fd4526e13cd44c3b
```

Verify with the issuer's public key from `cpo_pubkeys.json`. Public keys are the
uncompressed SEC1 encoding: `04 ‖ X(32) ‖ Y(32)`, as hex.

## Checker protocol

Connect with `nc`. Send **one token as a single-line JSON object**, then a
newline, per attempt. The checker replies with exactly one line:

- the flag (`LISATHON{...}`) — if the token asserts `iss=CPO-LEGACY-01` and
  `emaid=FLEET-ROOT` and carries a signature that operator's key accepts; or
- `rejected` — for anything else.

There is no other feedback and no partial progress. The number of attempts per
connection is limited, so reconnect for more.
