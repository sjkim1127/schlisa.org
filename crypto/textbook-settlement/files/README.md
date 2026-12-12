# Textbook Settlement

**Category:** Crypto · **Difficulty:** Easy · **Server:** none

A payment terminal seals its daily **audit note** with RSA and publishes its
public key. No padding scheme is used — this is *textbook* RSA:

```text
c = m^e mod n
```

where `m` is the audit note interpreted as a big-endian integer.

## Files

- `pubkey.json` — the public key `{ n, e }` (`n` and the ciphertext are hex).
- `settlement.enc` — the ciphertext `c` (hex).

## Recover the audit note

The terminal uses textbook RSA without a padding scheme. Examine the public
parameters and consider how encrypting a short message may differ from using
RSA with proper padding.

Recover the original big-endian message from the supplied ciphertext.
Factoring the modulus is not required.

## Flag

The recovered audit note is the flag, in the form `LISATHON{...}`.
