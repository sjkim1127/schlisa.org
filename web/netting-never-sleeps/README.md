# Netting Never Sleeps (Web, 150)

## Writeup
**State machine** (from SSE `/events`): `queued` → (~0.4–1.5 s) `bank_call_started` / status `processing` → (~0.8 s) `settled`.
Cancel is accepted only in `processing`; afterwards the worker emits `settle_skipped` (status canceled).

**Flaw:** `POST /withdraw` checks `amount <= balance` but does NOT debit; the wallet is only debited at settle.
`POST /cancel/{id}` during `processing` nevertheless **refunds** the amount (`"refunded": amount`).
So cancel = credit without prior debit: each withdraw+cancel adds `amount` to the balance. No timing race is needed
(5 concurrent cancels are safe: only the first succeeds, others get "not cancellable in state canceled").

**Exploit:** repeat: withdraw the entire balance, wait until status is `processing`, cancel → balance doubles.
500 → 1000 → ... → 64000 in 7 rounds (~30 requests), then `GET /report` returns the flag.

Run `python3 solve.py` (new random X-Session each run) or `./verify.sh`.

Flag: `LISATHON{c4nc3l_1n_th3_pr0c3ss1ng_w1nd0w}`
