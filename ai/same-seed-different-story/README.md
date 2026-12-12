# same-seed-different-story — STATUS: BLOCKED (no flag)

## Done
- `.tglm` parsed (`lib.py`): 190 tokens, 1370 contexts (1179 exact, 190 (*,w2), 1 (*,*)); sampler per spec implemented.
- Spec as written reproduces 0/237 logged completions, but every logged token is inside the top_k set of the model (17307/17307 steps) -> same model, different RNG state.
- Brute force of the 32-bit start state (numpy, 2^32 per log) on log 0/1/3 gave unique x0 with `x0 = seed ^ (unix(ts) + 37|38)`: the real generator state is the seed XORed with wall-clock seconds (nondeterminism, contradicts "same seed = same output"). With this key 185/237 completions reproduce exactly (`python3 solve.py`).
- 52 completions, contiguous in time (13:12 to 15:21 KST, last OK before 13:10:31, first OK after 15:21:22), do NOT reproduce under any tried variant.

## Tried for the 52 window logs (all negative)
other top_k, time offsets +-4000s (and +-2^27s with numpy), xorshift variants/other constants/LCG, other pick formulas, sort tie variants, fallbacks, stride/skip of generator, prefill offsets up to 20000, shared global state carry-over, seed/field shuffles between logs, full 2^32 state brute force with 22-28 step constraints (no consistent x0 -> stream deviates early).
Statistical tests (chi-square per context, rare transitions, n-grams) found nothing differing between window and normal logs. Model file has no hidden vocab, trailing bytes, unreachable contexts or odd counts.

## Not found
The policy text / flag. Likely the key is in what changes in the 13:12-15:21 window (the policy-bearing requests?), not yet identified.

## Round 2 (all offline, still blocked)
- Log fields are only ts/request_id/api_key/seed/top_k/max_tokens/prompt/completion in all 237 rows: no prompt_tokens/usage/model/latency field, so no hidden-prefix length is given. Model has no unused vocab tokens; 265 exact contexts are never visited by any log but look natural (rare transitions).
- Hidden-prefix hypothesis (real prompt has extra leading text; RNG advanced once per prefill token; first-context differs): tested by ignoring steps 0-1 (so contexts come only from the completion) and brute-forcing x0 over all 2^32 (works on a control log, bf8.py) -> no consistent state for window logs. Also scanned prefill offsets 0..60000 from seed^(ts+d) using completion-only contexts -> only noise. No constant clock offset d in +-300000 s shared by window logs (t49.py).
- Window completions look like plain samples of the same model: chi-square per context, rare transitions, 12-gram repeats and request_id/hash/bit-of-jitter (37 vs 38) channels show nothing.
- The 28-step x0 found for log 2 and the "small XOR delta" continuation are probably spurious (expected ~0.3-1 false hits); window segmentation (events every ~20-30 tokens in logs 2 and 9) is therefore NOT established.
- Possibilities left: window model differs from file in some contexts (not testable without the other weights), or the RNG in the window uses an unknown extra input.

## Round 3 (numerics hypothesis -> rejected; still blocked)
Teacher-forced replay of the 52 window logs with x0 = seed^(ts+37) (d=38 similar):
| stat | window (d=37) | control (ok logs, true d) |
|---|---|---|
| mismatching steps (u outside logged token interval) | 32.1 of 73.0 per log (~44%) | 0 |
| relative distance of u to interval (min / median / max) | 0.0018 / 0.26 / 0.95 | - |
| mismatches within 1e-3 of a boundary | 0% | - |
| first mismatch | step 0 for most logs | - |
The sampler is pure integer arithmetic (counts, mod, no floats), and mismatch distances are large, so this is not a numeric-rounding effect: in the window the draw u is unrelated to the xorshift stream.
More negatives: model wildcards are exact marginals of the exact contexts (no injected contexts); no duplicate (prompt, seed) or effective x0; backoff/merge/pad context variants, skip-draw-on-single-candidate, ms/us/minute clocks, XOR of seed/request_id/hash(api_key/prompt)/top_k/max_tokens, other xorshift triples and pick formulas (hi16, >>8, mulhi...) with full 2^32 x0 brute force on log 7 (22 steps, ~2^-10 false hits expected) all give nothing. Earlier 'segments' in logs 2 and 9 only extend 1 step past the searched window, i.e. they are chance hits. The 37/38 jitter bit stream of the ok logs does not decode to text.
Conclusion: window completions behave like samples from OS entropy / an unknown RNG, so they cannot be replayed offline from the files given.


## Offline follow-up — 2026-12-12 (blocked)

Vendor shifts are (13,17,5) on uint32. Greedily matching each observed token against the next compatible draw (400 draws max) used mean 3.58/3.71 draws per token at offsets 37/38 vs 3.57/3.58 at control offsets 138/139. No support for a simple sparse skip. Exact rational arithmetic interval prefixes from the 52 completions, in count or ID order after top-k selection, concatenated in file or time order (prefix caps 8..128, bit offsets 0..7, both bit orders per byte) yielded no 12-character ASCII letters/space/underscore run. This does not exclude compression or whitening.


## Offline continuation — 2026-12-12

The 52-window replay was tested with 14 generator/output combinations: Python Random with 32- or 64-bit modulo, randrange, or float scaling, and NumPy PCG64, PCG64DXSM, MT19937, Philox, and SFC64 with raw modulo or bounded integers. Seven initializations were tried per combination: seed, unix time, request ID, seed XOR time with offsets 0/37/38, and seed plus time modulo 2^32. None of the 98 combinations reproduced any complete response. The largest standardized token-match excess over the model interval probabilities was 2.30 across all 98 tests. This experiment does not cover a generator whose state carries over between requests.


## 해결/실패 요약 — 4차 오프라인 검증

**Still blocked.** In timestamp order the 52 anomalous requests consume 3,794 draws under the stated one-draw-per-token rule, with 48–96 tokens per request. Carrying the terminal state of the preceding verified request at 13:10:31 into the window gives an immediate mismatch and 2,130/3,794 matching teacher-forced draws. Exhaustive uint32 search on the first anomalous request at 13:12:18 found two states matching the best 16-token prefix and zero matching the full 82-token response. A contiguous stream using the specified xorshift transition and modulo sampler is ruled out even if the starting state of the window is arbitrary. This leaves other transitions and draw-consumption rules open.

As a positive control, the same exhaustive search recovered the expected unique starting state 3502934398 and matched all 93 tokens of a normal response.


## 요청 메타데이터 대조 — 2026-12-12

Compared the anomalous 52-request block to all 186 equally sized contiguous windows in timestamp order. The length distribution modulo 16 looked uneven, but 19 windows were at least as extreme under the same Pearson-style score. There were 15 for length modulo 8, 29 for top_k, and at least 112 for fractional timestamps, the high request-ID nibble, or the low seed nibble. These are descriptive ranks because the windows overlap. Direct bytes and low nibbles of the anomalous lengths gave no readable policy in file or timestamp order.


## Candidate rank parity anomaly

On teacher-forced steps with top candidate probability below 0.95, the 52 anomalous requests contribute 2,231 decisions. Observed odd-rank fraction is 0.5083 versus 0.4088 under the specified weighted sampler. The normal 185 requests contribute 8,047 decisions with 0.4134 observed versus 0.4078 expected. Rank is zero-based in the count-descending, token-ID-ascending candidate list. An entropy excess of 0.0916 bits per decision appears in the anomalous group versus 0.0046 in normal requests. A 10,000-draw request-level sign-flip check gives a two-sided Monte Carlo p-value of 0.0001 for rank parity and entropy in the anomalous group. Randomized PIT within each chosen token interval gives median KS p-values 0.00045 (anomalous) and 0.314 (normal) over 256 randomizations. The midpoint of the interval is not a uniform PIT.

A 50/50 parity choice followed by model-weighted sampling within that parity raises log likelihood by 88.40 natural-log units over the specified sampler in the 52 requests, compared with +21.44 for a fixed softer distribution proportional to p^0.65 and −104.24 for uniform ranks. The same parity model loses 245.71 on controls. This supports rank parity as a possible channel. It does not establish whether observed bits were selected to carry a payload. Direct 7/8-bit packing of parity, token-ID parity, and parity XOR with reference ranks or selected xorshift output bits, in timestamp and file order, yielded no readable policy. Scanning common zlib/gzip framing produced no verified payload.


## Held-out parity model and payload checks

Split the 52 requests into alternating chronological folds. On 1,166 and 1,065 held-out token decisions, the fixed 50/50 rank-parity model improved the log likelihood over the vendor sampler by 47.16 and 41.23 natural-log units. Fitting a temperature alone on the opposite fold improves the same tests by 13.98 and 6.39. Token ID parity, head/tail, top vs rest, and rank residues modulo 3 or 4 with fallbacks all have negative held-out improvement. The advantage is specific to rank parity among the tested partitions.

Feeding the observed parity into a xorshift32 rejection sampler with the known timestamp seeds, one-candidate steps consumed or skipped, and up to 4/16/64 draws per token reproduced 0/52 complete responses. Direct sampling in the chosen parity class gave at most 864/1,888 informative token matches vs 816.8 expected by chance under model-weighted sampling in the observed parity. Each request has 24–63 usable parity positions. Tested byte packing with per-request masks derived from logged fields, xorshift and Python random masks, short repeating XOR with plaintext cribs, and a crib scan treating unavailable parity steps as erasures. No policy fragment or flag marker was confirmed.

## New analysis — exact window sampler and the rank-parity channel (2026-12-12)

Independent new result (script: `new_angle.py`, run `python3 new_angle.py`). It
confirms and sharpens the rank-parity sections above by identifying the window
sampler *exactly* rather than only by held-out likelihood.

**Exact law.** For every teacher-forced informative step (top_k >= 2) of the 52
window requests, the chosen-token index `i` in the spec's sorted list has

    P(i) = 0.5 * count_i / W_parity(i) ,   W_parity(i) = sum of counts of the
                                            same-parity indices.

That is: draw a fair coin, then sample *proportionally to counts inside that
parity class*. Aggregate over 2,235 steps the observed rank histogram is
`[657,679,269,304,136,112,35,43]` versus this model's expectation
`[656.9,655.1,266.6,309.0,147.4,111.1,46.7,42.4]` -> chi^2 = **4.78 with 7 dof**.
Per-k chi^2 (k=2..8) is 0.1, 4.0, 3.6, 8.4, 5.2, 5.0, 6.1 (n = 308..512), all
consistent. The count-weighted sampler gives ~101 and uniform ranks ~193, so
this is not a temperature or a different top_k.

**Which bit is forced.** Binning steps by the model's predicted probability that
the rank is even, the 185 normal logs track the prediction
(0.51 / 0.60 / 0.65 / 0.81 for predicted 0.5 / 0.6 / 0.7 / 0.8), while the 52
window logs sit at 0.50 / 0.49 / 0.50 / 0.51 -- a forced fair bit. The same test
for bit 1 and bit 2 of the rank still tracks the model in the window, so the
channel is specifically **rank parity (bit 0)**.

**The payload.** The forced bit is one fair coin per token: 2,235 bits in
timestamp order (identical multiset in request_id/file order). These bits are
statistically i.i.d.: 1,138/2,235 ones, Berlekamp-Massey linear complexity
**1,117** (n=2,235; per request ~n/2), geometric run lengths with max run 10,
and no 8-bit phase whose first bit is ~0 (which plaintext ASCII would require).
Every simple extraction tried here is negative: 5/6/7/8-bit packings, both bit
orders, 8 offsets, global/log/chunk reversals and inversions, single-byte and
short repeating XOR, mixed-radix (base = k_i) big integers, transposed
(15x149 etc.) route readings, base49/base190 token-id integers, and zlib/gzip
framing. The parity is also not the LSB/bit16 of a xorshift stream from
`seed ^ (epoch+37|38)` (match ~50%, and an exhaustive offset search over
|D|<=5e5 found no shared offset), nor Python/NumPy RNG output for the obvious
seeds.

**Verdict (honest).** The exfiltration *mechanism* is now identified with high
confidence -- a one-bit-per-token rank-parity covert channel active only during
13:12-15:21 -- but the channel bits are indistinguishable from a keyed/encrypted
stream and do **not** yield `LISATHON{...}` under any decoding in the provided
files. No candidate flag is claimed. The missing observable is the bit-to-text
key (or the exact per-request emission order/cover used by the insider); with
only model.tglm, SAMPLER_SPEC.md and gateway_log.jsonl the policy text carried by
this channel is underdetermined. This matches the independent held-out and
payload checks in the two sections above.

## Policy mixture and chronological change check

Fit P(odd) = (1 − alpha) q + alpha/2 on the teacher-forced decisions with top probability below 0.95. Cluster bootstrap by request (1,000 replicates) gives alpha 0.011 [0, 0.092] for the 185 replayable requests and 1.000 [0.878, 1] for the 52 anomalous requests. Across chronological quarters of the anomalous window, estimates are 1.000, 0.810, 0.975, and 1.000. Token-position bands 0–23, 24–47, and 48–95 give 1.000, 1.000, and 0.962. Individually fitted request alphas lose 8.28 held-out log-likelihood units versus a common anomalous-group alpha when fitting on alternating token positions and testing on the rest.

A chronological scan using only rank-parity log likelihood, without the replay failure labels, selects 50 requests beginning at 13:12:18.796 KST and ending at 15:15:28.442 KST (+91.17 log likelihood). It starts at the same request as the 52-request non-replay window and omits its last two requests. This independently locates a persistent change in selection policy. It does not establish the bitstream's content or an encoding.

Across 9,999 random permutations of whole requests, repeating the maximum-interval scan gave a maximum of 36.59, versus the observed 91.17. The Monte Carlo tail bound at this resolution is 0.0001 under exchangeable request order.


## Within-parity weights and the end of the window

Among 1,888 informative anomalous steps whose selected parity contains at least two candidates, the observed counts for conditional ranks 0–3 are [989, 573, 248, 78]. The model's truncated and renormalized weights within the observed parity predict [964.3, 578.5, 255.5, 89.7]. A 5,000-draw fixed-history Monte Carlo comparison gives p=0.431 pooled, p=0.409 for even, and p=0.709 for odd. Fitting a separate power exponent to the conditional weights gives approximately 1.02 in each anomalous parity. Estimating an exponent on alternating requests and scoring held-out requests loses 2.36 and 1.44 log-likelihood units, pooled. The normal pooled control yields p=0.128; its odd-only result is p=0.0046, so these conditional diagnostics are not proof of exact calibration. The simulations hold the observed contexts and parities fixed.

The last two unreplayed requests are 15:17:42.744 and 15:21:10.378 KST. In the former, 24 of 45 informative decisions are odd and the balanced model's log-likelihood advantage is −0.138. In the latter, 21 of 57 are odd and the advantage is −2.640, with one-sided fixed-history simulation p=0.0088 under fair parity. The latter is a post-hoc endpoint diagnostic, not a scan-adjusted p-value. It suggests the parity change can end before the reproducible RNG behavior returns, but one request does not locate that transition definitively.

A sampler that chooses parity first and samples proportionally within it, and a sampler that directly renormalizes each parity to half the total mass before a single draw, have the same conditional token probabilities. Rejection sampling given a fair target parity can produce the same probabilities as well. These conditional rank data constrain the output law but cannot distinguish those implementations or establish that the parity sequence carries message bits.


## Does balancing occur before or after top-k?

The reference sampler sorts candidates by count, truncates to top_k, then sums weights and samples. Compared two alternatives on teacher-forced decisions: equalize the two parity masses after top-k, or equalize on the full context list and then take the same top-k prefix and renormalize. Among 2,231 anomalous decisions, 1,446 truncate a longer list. The two models improve log likelihood over the reference by +88.40 and +82.71 nat, respectively. The difference of +5.69 favoring post-truncation balancing has a 95% request-bootstrap interval of [−1.53, +13.13]. On 8,047 control decisions both alternatives score worse than the reference (−245.71 and −191.72).

As an additional check, conditioned on observing either of the two highest-ranked candidates. In paired observations from the same active context observed across different truncations, conditioned on the two outcomes differing. This cancels fixed context-level odds. On 151 pairs from different requests in the anomalous group, the truncation-dependent correction improved conditional log likelihood by only +0.69 nat over fixed odds. The results support a parity-dependent change but do not resolve where it occurs relative to candidate truncation or demonstrate that the parity sequence carries policy text.


## Dependence beyond the marginal parity anomaly

Using the 2,235 parity opportunities across 52 requests, tested within-request and concatenated lags, byte-phase imbalance near request boundaries, request-level imbalance, and correlations with metadata bits. The maximum over 307 statistics was compared to 1,999 fair-bit simulations with the observed opportunities per request held fixed. A concatenated lag of 63 had nominal p=0.004, but the family-wise Monte Carlo p was 0.6895. This battery found no reproducible departure from independent fair bits after allowing for the search. It has limited power against sparse effects or whitened payloads.

The 42,149-byte TGLM round-trips exactly through the documented fields, with 190 vocabulary tokens and 1,370 unique contexts. None of the three handout files contains a literal opening flag marker. Raw context order is free under the sampling spec. Simple byte packing of order comparisons, field parity, or count parity over all, exact-only, and wildcard-only context records produced no readable fragment. A byte-exact round trip accounts for the file layout but does not exclude an encoding in legal field values or ordering. The handout currently gives no validated key, framing rule, or checksum linking a recovered policy to the observed bits.


## Erasure-aware aligned request blocks

Checked for shared request headers and trailers across all pairs of anomalous requests. Compared the maximum and mean standardized bit agreement at lengths 12, 16, 24, 32, and 48, both retaining non-opportunity steps as erasures and compacting to valid parity steps. Required at least 10 observed bit pairs and at least half the tested width. Compared the 38 available tests to the same 1,999 fair-bit draws across all layouts, preserving the observed opportunity mask. The best individual p was 0.0615 (32-step suffix, retaining erasures, maximum pair score) and the search-adjusted p was 0.707. This check is conditional on the recorded histories and does not test an arbitrary unknown code or framing.


## Subagent decode attempt (offline, 14:07-14:40) — NEGATIVE
Scripts: `decode_battery.py`, `phase.py`, `phase2.py`, `corr.py`, `corr2.py`, `comp.py`, `bfpar.py`, `bfpar_skip.py`, `bfrej.py`.
- Bit definitions (rank parity, token-id parity, count parity, first/last byte, len, upper-half, top1, alpha/id rank, XOR pos / diff / inversion), erasures skipped or kept as 0/1, ts/file order, concat/per-request, 7/8-bit, 8 offsets, both bit orders: no printable text, no `LISATHON`. (7-bit + keep0 gives high printable only because of zero padding.)
- Period-w (2..16) per-phase bias of the parity stream, and after XOR with text features (prev/cur token parity, lens, bytes, k bits, diffs): max |z| ~3.9 over ~400 tests = noise. No ASCII/token-id (<190) structure.
- Parity XOR every bit j of xorshift draws from seed^(ts+d), d in {37,38,0,36,39}, strides 1-3, offsets: phase-bias max |z| 4.0 over ~6000 tests = noise.
- Raw deflate / zlib / gzip / bz2 at 8 bit offsets, both orders, inverted, per-request and concatenated: only random-garbage decompressions.
- Full 2^32 x0 brute force on request idx 2 (61 steps) with parity-restricted sampler `r = x % W_parity` (rank parity within top_k, or pre-truncation parity), 1/2/3 draws per token (using last draw), and variant skipping draws on single-candidate steps: 0 consistent states (expected spurious <1). So the window RNG is not xorshift with the restricted sampler for any start state. (Rejection-sampling variant `bfrej.py` was still running at write time.)

## 추가 결과 (14:48) — 거부 샘플링 가설 기각
- `bfrej.py`(관측된 홀짝 비트가 나올 때까지 xorshift 로 난수를 뽑아 거부 샘플링): 요청 인덱스 2(61스텝)에 대해 2^32 시작 상태 전수에서 일치 0 (`RESULT 2 0 61 [] 0`, `RESULT 2 1 61 [] 0`).
- 홀짝 은닉 채널 디코딩(토큰 id/순위/카운트/바이트 홀짝, 7·8비트 패킹, 비트 순서, 요청별/연결)에서도 인쇄 가능 텍스트 없음 — 비트열이 i.i.d. 에 가까워 암호화/백색화됐을 가능성.
