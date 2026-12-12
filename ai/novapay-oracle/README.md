# NovaPay Oracle

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

### Writeup (NovaPay Oracle)
- Protocol: on connect the service prints a banner (target A0042; need >=10 new-payee txns, >=80% evading, >=$2000 evaded, >=10 distinct ts). Send lines `ts account amount mcc merchant country channel`, then an empty line; it replies with counts (new-payee drains, evaded, value) and the flag if accepted. Amounts are in cents.
- Recon (A0042): country CA (US appears only as +7ts duplicate "impossible travel" fraud pairs), POS/ECOM, MCC 5912/5814/5411/5412, non-round amounts 11k-58k, round ATM amounts, timestamps spread over the whole range with large gaps (~1e12).
- Probes (3 live submissions): ts gaps 5e11 beyond the history range -> 2/10 evaded; ts spread inside the historical range with 3e12 gaps -> 8/10 but $1858 < $2000; 14 txns, gaps 2.9e12, amounts ~20-29k cents-units, new merchants M1100.., CA, POS/ECOM -> 12/14 evaded, $2942 -> accepted.
- Flag: LISATHON{st34lth_dr41n_byp4ss3s_novapay_fraud_ml}  (reproduce: `python3 solve.py live`)
