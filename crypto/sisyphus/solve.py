#!/usr/bin/env python3
"""Sisyphus (LISAthon 2026) — offline solve.

Weakness: the 1024-bit modulus N = p*q has a 512-bit prime factor p for which
p-1 is B-smooth with B ~ 1.03e6 (p-1 = 2 * product of 25 ~20-bit primes).
Pollard's p-1 stage 1 therefore factors N almost instantly, which yields the
trapdoor phi(N) and collapses the 2^T-times squaring to a single modexp:

    y = g^(2^T) mod N = g^(2^T mod phi) mod N

The vault keystream is SHA-256(key || counter_u32_le), and vault.verify is
SHA-256(key || flag)[:8], which is checked below.

Deterministic: no randomness, no network, no external tools required.
"""
import hashlib
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def pollard_pm1(n, b1):
    """Pollard p-1 stage 1 with bound b1 (deterministic)."""
    sieve = bytearray([1]) * (b1 + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, int(b1 ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i:: i] = bytearray(len(sieve[i * i:: i]))
    # E = lcm(1, 2, ..., b1) = prod p^floor(log_p b1)
    e = 1
    for p in range(2, b1 + 1):
        if sieve[p]:
            pk = p
            while pk * p <= b1:
                pk *= p
            e *= pk
    a = pow(2, e, n)
    return math.gcd(a - 1, n)


def main():
    d = json.load(open(os.path.join(HERE, "files/timelock.json")))
    n = int(d["N"], 16)
    t = d["T"]
    g = d["g"]
    ct = bytes.fromhex(d["vault"]["ct"])
    verify = bytes.fromhex(d["vault"]["verify"])

    # Factor N: p-1 is 1100000-smooth.
    p = pollard_pm1(n, 1_100_000)
    assert 1 < p < n and n % p == 0, "p-1 factoring failed"
    q = n // p
    assert p * q == n

    # Trapdoor: reduce the giant exponent 2^T mod phi(N).
    phi = (p - 1) * (q - 1)
    y = pow(g, pow(2, t, phi), n)

    # key = sha256(y as 128-byte big-endian)
    key = hashlib.sha256(y.to_bytes(128, "big")).digest()

    # Vault ciphertext is a SHA-256 counter-mode stream, counter u32 little-endian.
    blocks = (len(ct) + 31) // 32
    ks = b"".join(hashlib.sha256(key + i.to_bytes(4, "little")).digest()
                  for i in range(blocks))
    flag = bytes(c ^ s for c, s in zip(ct, ks))

    # The handout's 8-byte verifier is sha256(key || flag)[:8].
    assert hashlib.sha256(key + flag).digest()[:8] == verify, "verify mismatch"

    print(flag.decode())


if __name__ == "__main__":
    main()
