Fraud Screening - Leaked Transaction Log
========================================

A financial company's AI-based fraud detection system was compromised, and its
full transaction log was leaked (Transactions_Logs.csv).

The engine scores every transaction from four fields and records the result in
the risk_score column, using this exact logic:

    h = hour % 24
    d = device_score % 100
    score  = ((3 * amount) ^ 0x82) + ((h // 4) % 3) + country * 16 + (d // 4) * 5
    score ^= (amount + d)
    score += h * country
    score += 17

The attacker slipped a single fraudulent transaction past review by TAMPERING
with its logged risk_score - editing the log so a high-risk transfer would show
a normal-looking score that blends in with the others.

Recompute every transaction's score with the formula above and compare it to the
risk_score recorded in the log. Exactly one transaction's recorded score does NOT
match its recomputed value - that is the fraudulent one.

Base64-decode that transaction's note field to recover the flag (LISATHON{...}).

Note: many transactions carry decoy flag-shaped notes; only the tampered
transaction's note is genuine.
