# Unpublished Positions

문제 원문은 PROBLEM.md. 풀이/Writeup 은 여기에 정리.

## Status: BLOCKED (no verified flag)

Spec-literal engine (solve.py) does NOT reproduce the published 9 Nov file (0/24 banks match, sum|err| = 3.70e11 KRW).
The 10th was therefore not unsealed (no guessing).

### Verified facts
- Journal format parses exactly (header 24 banks / 7 currencies; PAY 22B, AMEND 23B, CANCEL 14B, CUTOFF 8B; 5228 PAY, 596 AMEND, 259 CANCEL, 1 CUTOFF on the 9th). Sum of balances conserved; 10 Nov opening == 9 Nov published EOD.
- Journal designed traps: 14 half-tie values (amount*rate/10^(e+4) = x.5), huge head-of-line blocker payments cancelled right before CUTOFF, priority-3 KRW decoys just above DAEB's balance cancelled within ~20 s, amend that changes currency.
- Settlement is confluent (final state per event independent of work-list order), so FIFO/LIFO/dup-handling cannot be the discrepancy. An independent re-implementation (global sweep, Fraction rounding) gives the identical 3.70e11 error.

### Hypotheses tested (all fail exact match on the 9th)
rounding (half-even/up/floor/ceil), >= vs >, priority sign and all 24 priority rankings, seq tie-break reversed, amend (keep/end/front, currency kept, no release, ignored), cancel (no release, also reversing settled, ignored), amend on settled, work-list order/no cascade, skip-blocked-head, bypass on arrival, bilateral offsetting, queue-size cap, value cap, queue timeout, operator-based filtering (same op / same bank group), per-currency exponent/rate perturbations, feature-conditioned amend/cancel ignoring, single-record ablation, ILP of settled-set difference (timed out).
Unexplored: some engine rule not in SPEC.md that I could not guess from the 24 published numbers.

## Round 2 diagnosis (still BLOCKED)
Additional negative results (all exact-match failures on the 9th):
- Record/field audit: only types 1-4 occur; lengths fixed; seq == record index+1, t_ms strictly increasing, no unknown fields; SPEC.md is pure ASCII with no footnotes/changelog. Amend values are always original_value*U(0.35,1.0) in the NEW currency (confirms field layout and "new currency" reading). Operator = 1000*group + 100*bank + n, amend/cancel always by an operator of the same bank (no four-eyes signal).
- Head-only is clearly the closest family (lookahead 2+ -> err 1.2e12+); priority 3>2>1>0 with seq asc is closest of all 48 rank/tie combos.
- Not explained by: carry-over (opening = round numbers, 10th opening == 9th EOD), reserve/min-balance, amend-on-settled adjustments, cancel-of-settled reversal, cancel cascading (same op / same receiver), queue-size cap, value cap, expiry, lookahead K, bilateral offsetting, sort keys (value asc/desc, fifo), rate rounding to 0.01/1 won.
- Sparse-difference fits (CP-SAT/MILP/subset-sum over "settled in truth but not in mine" payments) find no small explanation: bank residuals (e.g. DAEB -79.9e9, BOTK +73.2e9, BNPA +61.7e9, HVBK +34.9e9) are not subset sums of any bank's own unsettled payments, so the divergence is upstream and cascades (system is liquidity-starved: balances ~1e9 vs queued heads ~1e10).
- Stability check: truth BOFA balance (4.10e9) exceeds my BOFA head (1.17e9), i.e. the true engine's BOFA queue/liquidity history differs.
Best diagnosis: the production engine differs from SPEC.md in an event-level rule that changes liquidity early in the day; no tested single rule reproduces it.


## Offline follow-up — 2026-12-12 (blocked)

9 Nov baseline sum absolute error 370109530744 KRW vs 10 Nov opening (matches published CSV). Total 2239000000000 KRW. Correct heap with reheapify matches baseline. Swapping last payment into cancelled position without repair gives 365012489110, still far from exact. AMEND with cached previous value, previous currency, or previous amount each matches 0 banks. Only 133/596 AMEND and 64/259 CANCEL reference queued payments in baseline. Late CANCEL 6081 targets a small KRW payment 4083 amended twice (4087,4111), unlike the other three late references.


## Offline continuation — 2026-12-12

Tested 64 batched-release variants on the full 9 Nov journal, with bucket widths from 1 ms to a day, dirty banks vs all banks, and optional final release before CUTOFF. Best: 100 ms buckets, final release enabled, 0/24 exact and 365,511,547,252 KRW summed absolute error. A separate 37-case sweep of release caps and priority-gated release triggers also gave 0/24 in every case. The minimum error in that sweep was 357,094,659,124 KRW, obtained when a PAY attempted to release the receiver and only priority-3 PAY additionally released the sender. These are failed controls, so no 10 Nov answer was taken from them.


## 해결/실패 요약 — 4차 오프라인 검증

**Still blocked.** SCBLKRSE has the fewest payments on 9 Nov, with 220 incoming and 184 outgoing. It opens at 102,000,000,000 KRW. PAY 18 credits 6,657,882,582, PAY 22 debits 4,278,926,734, and PAY 31 debits 9,231,075,864, leaving 95,147,879,984 after these first three transfers. The spec simulation eventually settles 189 incoming and 180 outgoing payments and closes at 5,043,960,014 versus the published 3,268,947,058. The 1,775,012,956 KRW gap equals no single local PAY amount, AMEND amount, or change in an AMEND amount.

An assertion after every journal event confirmed conservation in the spec simulation. Opening balances, simulated closing balances, and the published file each sum to 2,239,000,000,000 KRW. A retained or dropped bilateral settlement affects distribution without changing this total, so the aggregate cannot isolate the event type responsible.

## New analysis (2026-12-12, offline; still BLOCKED — no verified flag)

**Do not submit a guess.** No candidate string below unseals `flag.sealed`.

### 1. Exact seal mechanism (verified against a solved sibling)
`files/unseal.py` is identical to `forensics/borrowed-voice/files/unseal.py`, whose
answer/flag is known. Running it there with the documented SHA-256 answer
(`8ca77818…d62805`) decrypts `LISATHON{n0_tw0_cryst4ls_t1ck_th3_s4m3}`. Therefore:

```
salt, tag, ct = blob[5:21], blob[21:53], blob[53:]     # magic "SEAL1"
k = PBKDF2-HMAC-SHA256(answer, salt, 200_000, 64)      # answer = argv[1]
accept iff HMAC-SHA256(k[32:], ct) == tag
plaintext = ct XOR SHA256(k[:32] || i)
```

The PBKDF2 password **is** the exact `CODE=balance;CODE=balance;…` string.
There is no KDF weakness, and no hash/checksum of the journals can substitute:
the answer must equal the author's 24 balances exactly. `flag.sealed` plaintext
is 50 bytes (`LISATHON{` + 40 + `}`), consistent with the problem statement.

### 2. Files are pristine; the challenge is genuinely solvable
All six `files/*` are byte-identical (sha256) to the original snapshot in
`.claude/worktrees/…/notes/attachments/67/`. CTFd metadata (`chal.json`, id=67)
shows **22 solves**, so a reproducible production-engine behaviour exists.

### 3. Correction to earlier notes: 10 Nov is *also* liquidity-constrained
Earlier notes said the 10th settles everything. That was an artefact of not
applying the CUTOFF record. With CUTOFF applied, the literal engine leaves
**1,127 payments / 7,810,792,739,661 KRW rejected** on 10 Nov
(4,387 settled, 122 cancelled). So the 10 Nov answer is *not* pure accounting;
it depends on the engine's event timing, exactly like 9 Nov.

### 4. The 9 Nov file is exactly reproducible under an *effective opening* O*
Fixed-point iteration `O ← O + (published − engine(O))` converges in **12
iterations** to an opening vector `O*` for which the literal SPEC engine returns
**24/24** published balances (sum |err| = 0). The offset `O* − journal_opening`
is **zero-sum** (as it must be), but it is neither a byte misread of the header
(tested: i32/i64/f64/be/off-by-one/next-bank) nor a function of opening, gross
or net flow (best R² < 0.25). Transferring the offset to 10 Nov
(`engine(10 Nov opening + offset)`) does **not** unseal. So `O*` is a
mathematical pre-image, not the production state, and does not transfer.

### 5. New negative results (all 0/24 on 9 Nov, or seal-rejected on 10 Nov)
Beyond rounds 1–4, this round also ruled out:
- currency-specific policies (FX-free / KRW-free / FX-at-EOD / FX-never);
- queue keys: all priority/tie permutations plus value, amount, time, and the
  **operator counter `n = operator % 100`** and `operator` itself;
- AMEND re-insertion by the AMEND's own seq / to back / to front;
- record-order permutations (reverse, grouped by type, by sender, by amount);
- a uniform reserve sweep (1 … 1e11 KRW); affordability checked against raw
  `amount_minor` (units bug) and against ±100× value;
- time-bucketed settlement (1 ms … 1 h) and a final pre-CUTOFF release;
- double/replay processing (`2×net`, carried replay, `R+R`);
- carry-over of the 9th's 527-payment rejected queue into the 10th;
- accounting end-states (amend/cancel applied always / never / state-gated),
  and every rounding/value variant (half-even/up/down, floor, ceil, f64, f32,
  32-bit wrap, shift-instead-of-/10⁴) tested **against the seal on 10 Nov**;
- cross-day opening sources (`o9`, `O*`, `2·T`) used on 10 Nov;
- 45 format/order variants (separators, trailing separators, 24 rotations,
  reverse, sort by code/value, CSV) of the spec 10 Nov string.

### 6. Best available (UNVERIFIED) candidate and confidence
Literal SPEC engine on 10 Nov (24 balances, same order as the 9 Nov CSV):

```
KOEXKRSE=292132355735;HVBKKRSE=127881627974;SHBKKRSE=23833981764;NACFKRSE=5045739534;CZNBKRSE=128285123220;IBKOKRSE=8802105696;KODBKRSE=1749098602;DAEBKR22=3108887077;PUSBKR2P=276377011;KWABKR22=154431599106;JEONKR22=5062822711;CJUBKR22=311538591526;KYNAKR22=569803147;SCBLKRSE=2575864598;CITIKRSX=9390213656;HSBCKRSE=974847018;BOFAKR2X=109185339276;CHASKRSX=264142919090;DEUTKRSE=468782324;BNPAKRSE=138610227300;MHCBKRSE=1193614388;BOTKKRSX=3237923820;ICBKKRSE=367427669640;NFFCKRSE=279074485787
```

`unseal.py` rejects it, so it is **not** the flag and must not be submitted.

**Confidence:** high that (a) the answer must be the exact balance string,
(b) the literal SPEC engine is *not* the production engine, and (c) the truth
differs by an event-timing/value rule that changes which payments settle before
their AMEND/CANCEL (the 9 Nov residual is a zero-sum redistribution, e.g.
DAEB −79.9e9, BOTK +73.2e9, BNPA +61.7e9, HVBK +34.9e9). Low that any untested
rule variant in the explored space is correct.

**Reproduce:** `python3 analyze.py` (no network; no flag written).


## Currency and event GCD control

All SCBLKRSE PAY and AMEND amount groups by currency have integer KRW GCD 1, as do the referenced original amounts for CANCEL. Excluding KRW transfers, FX transfers, AMEND, or CANCEL still gives GCD 1 in the corresponding remainder. Modular divisibility cannot isolate one of these families for this bank. An amount-selection feasibility check would also need all valid amendments and at most one settlement amount per payment before infeasibility could exclude the full-amount selection hypothesis.


## Original-or-amended accounting feasibility

Built a CP-SAT accounting relaxation of the 9 Nov journal with 5,228 payments and 5,824 distinct payment-specific integer KRW variants, including original and amended amounts. Each payment contributes at most one amount, and selected transfers must reproduce the tested bank balances exactly. This deliberately ignores payment timing, affordability, and queue eligibility. Positive control: independently summed the literal simulation's settlement certificate and reproduced all 24 of its closing balances using legal variants.

Official-close feasibility returned UNKNOWN for each of SCBLKRSE, KODBKRSE, MHCBKRSE, and CZNBKRSE with 6 seconds each, the SCBLKRSE/KODBKRSE pair at 12 seconds, and all 24 banks at 24 seconds. Two CP-SAT workers were used with the settlement certificate as a hint. These are time limits and do not show feasibility or infeasibility. No 10 Nov result was inferred.


## 9 Nov max-flow relaxation and exact integer projection

The payment-level accounting LP allows nonnegative fractions of each available amount with total fraction at most one per payment. Each payment can therefore carry any amount in the interval from zero to its largest candidate amount. Since its sender and receiver never change, parallel payments collapse to one directed edge of capacity equal to the sum of these maxima. The resulting max-flow problem is equivalent to this LP, without floating-point feasibility tolerances.

All 24 individual flow bounds pass. The graph has 552 directed bank edges and one strongly connected component, so the original journal has no nontrivial component-conservation cut to check. Integral max flow on the aggregated graph supplies the full 1,102,814,610,765 KRW required and reproduces every bank net position in exact integer arithmetic. Integrality of the aggregated edge flows does not imply that each flow decomposes into indivisible payment variants.

The exact prefix relaxation first becomes feasible at record 3,222 (13:21:07.437 by the journal clock), a 912,932,533 KRW USD-equivalent payment from BOFAKR2X to BNPAKRSE. The preceding prefix falls 322,066,478 KRW short on the minimum cut separating CHASKRSX and BNPAKRSE from the other banks. This is a lower bound on the first time the end-of-day balance vector can be reached under the relaxed journal rules. It does not force this particular payment to settle by the end of the day.

Meet-in-the-middle search starting from the baseline settlement certificate constructs 22 separate single-bank witnesses. For joint witnesses, first allow changes only across a cut and keep each selected settlement variant off the protected side's internal edges, so no two protected bank constraints share an edited payment. Then freeze matched banks and search the residual subgraph. The best checked joint certificate matches 19 banks with 144 value/selection changes relative to baseline. The full certificate records 4,535 selected payments with no duplicate payment IDs. Reproduce the independent integer balance and original/amended amount check with:

```sh
python3 forensics/unpublished-positions/verify_accounting_projection.py
```

The five unmatched banks are HVBKKRSE, DAEBKR22, CJUBKR22, BNPAKRSE, and BOTKKRSX. With the other 19 banks' incident payments frozen, their fractional subproblem can route the entire 153,047,272,751 KRW of required net inflow. That does not prove their integer subproblem feasible. The certificate applies only to 9 Nov accounting. It does not identify a temporal settlement path or a 10 Nov answer.

The frozen 19-bank certificate leaves 214 payments and 250 amount variants among the five remaining banks, compared with 5,824 variants in the full accounting model. CP-SAT with exact balance constraints and redundant congruences modulo 1,024 and 1,009 returned UNKNOWN after 30 seconds. The earlier six-bank restriction also returned UNKNOWN after 45 seconds. A completion of this specific frozen certificate is still undecided, and alternative selections for the matched banks remain allowed in the original model.


## Residual cuts and balance-preserving neighborhood search

Rebase each payment on the selected amount in the verified witness, using zero for an unsettled payment. Every alternative contributes its signed difference from that amount, with at most one alternative per payment. In the frozen five-bank subproblem, all 15 complementary cut pairs have GCD 1 and pass the attainable adjustment bounds when settlement membership may change. If membership is held fixed and only recorded amount variants may change, all 15 cut bounds fail. For example, HVBKKRSE needs +46,593,334,940 KRW, while changes to already-selected amounts can contribute at most +2,304,902,681 KRW under this freeze. This bound requires a settlement-membership change or a different freeze; it is not evidence against the general accounting model.

To construct better witnesses, solve the five-bank fractional problem at 240 HiGHS simplex vertices with different costs and enumerate the original/amended/zero choices for the at most four nonintegral payments at each vertex. The best integer L1 residual was 10,229,252,990 KRW. Meet-in-the-middle enumeration of attainable signed net amounts for each unordered bank pair and repeated two-bank replacements reduced that to 1,094 KRW, with DAEBKR22 exact in addition to the prior 19.

Matched banks were then reopened as hubs without dropping their balance equations. For each hub, intersect the attainable changes on the two incident legs with opposite signs, so its own net change is exactly zero. Combining paths through two independently reopened hubs gave four improvements and reduced the absolute residual to 342 KRW across four banks. The final exact differences (published minus reconstructed) are +27 HVBKKRSE, −163 CJUBKR22, −8 BNPAKRSE, +144 BOTKKRSX. The result keeps the 19 original exact balances while changing some of their payment selections. Bounded three-hub and single-hub exact moves did not close the remaining gap. A larger generic CP-SAT delta-neighborhood run was stopped without a stronger proved result. Pair-domain contraction proved infeasibility only for narrow restricted neighborhoods up to ±100,000,000 KRW on the enumerated sparse edges; the broader accounting model remains undecided.

The two witnesses can be checked separately:
```sh
python3 forensics/unpublished-positions/verify_accounting_projection.py
python3 forensics/unpublished-positions/verify_accounting_projection.py forensics/unpublished-positions/accounting_projection_refined_20261109.json
```

These are 9 Nov accounting witnesses with some unmatched bank balances. Neither establishes a legal chronological settlement path or a 10 Nov answer.


## Exact 9 Nov accounting and non-uniqueness

From the 342 KRW residual, enumerated signed net-amount domains for independent direct routes and two-leg routes via an already matched bank. Each two-leg route preserves its intermediate bank exactly. Used meet-in-the-middle over up to four disjoint routes with bounded, in some cases sampled, support search and verified every applied amount against the journal in exact integer arithmetic. The three accepted repairs were:
- −144 KRW to CJUBKR22 and +144 to BOTKKRSX using the direct pair and routes via DAEBKR22, ICBKKRSE, and SHBKKRSE;
- +19 to HVBKKRSE and −19 to CJUBKR22 via ICBKKRSE, CITIKRSX, JEONKR22, and SHBKKRSE;
- +8 to HVBKKRSE and −8 to BNPAKRSE using the direct pair and a route via ICBKKRSE.

The verified result is 24/24 and total absolute error 0 KRW. The first witness uses 4,318 payments. A second independently verified witness uses 4,316 payments, differing in 15 choices between DAEBKR22 and BOTKKRSX while preserving their exact mutual net flow. Consequently the 9 Nov accounting model is feasible and its selections are not unique.

```sh
python3 forensics/unpublished-positions/verify_accounting_projection.py forensics/unpublished-positions/accounting_exact_20261109.json
python3 forensics/unpublished-positions/verify_accounting_projection.py forensics/unpublished-positions/accounting_exact_alternative_20261109.json
```

In the first witness, the optimistic earliest-credit/latest-debit liquidity lower-bound check found no negative balance. Four constructive relaxed scheduling policies (deadline-first, amount-ascending, arrival-first, and amount-descending) nevertheless missed the deadline for payment 1724 by the end of record 1727. Their failure does not prove that no ordering can realize the witness. The checks neither identify the production queue rule nor validate a 10 Nov balance vector.


## Payment 1724 and a complete relaxed chronological schedule

PAY 1724 is a priority-2 IBKOKRSE → KOEXKRSE instruction for 3,456,519,883 KRW at 11:19:38.078. Event 1728 at 11:19:56.177 changes it to 2,019,036,468 KRW. Both exact accounting witnesses require the original amount, so its valid settlement events are 1724–1727. The literal spec replay has 2,105,078,892 KRW available at the amendment, settles the amended amount at event 1728, and postpones priority-0 payment 1727 until event 3333.

The original relaxed eager schedule has 1,252,637,802 KRW available at event 1724, then sends 1,164,621,596 on payment 1727, leaving 88,016,206. Delaying 1727 alone still leaves a shortfall. There were no other pending selected incoming payments for IBKOKRSE at its missed deadline in that schedule, so netting only that pending selected set cannot create a cycle through 1724. Changing the earlier schedule can alter that set and its balances.

Holding payment 1565 (5,521,738,364 KRW) until 1724 is paid makes 5,100,397,042 KRW available at event 1724. Payment 1724 clears immediately at the original amount, and 1565 clears at event 1839. The next missed deadline is payment 4229. Holding four additional payments until specific deadlines are met produces an explicit sequence with 4,318 settlements and all 24 published closing balances. Every settlement was independently verified for payment arrival, currently active amount, cancellation and cutoff, uniqueness, and nonnegative balances. A negative control moving 1724 to event 1728 is rejected by the verifier.

```sh
python3 forensics/unpublished-positions/verify_accounting_projection.py \
  forensics/unpublished-positions/accounting_exact_20261109.json \
  --schedule forensics/unpublished-positions/accounting_schedule_20261109.json
```

The schedule allows affordable active payments to wait and does not enforce head-of-line priority or the vendor's eager release semantics. The reservation choices are fitted to the 9 Nov witness and do not constitute a production rule or a 10 Nov prediction.

The literal replay itself already postpones 1565 until event 3202, later than this witness's event 1839. Therefore postponing 1565 is a repair of the relaxed eager schedule, not an explanation of why production behavior differs from the literal replay. The first known divergence between the verified relaxed witness and literal replay is payment 17 (ICBKKRSE → HVBKKRSE): literal release pays 756,358,697 KRW immediately at event 17, and the witness pays 690,799,487 KRW after AMEND 21.
