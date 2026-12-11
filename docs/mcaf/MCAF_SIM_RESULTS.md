# MCAF v0.2 router simulation: edge-case and adversarial injection results

Prototype: `harness/mcaf_sim/` (stdlib only, offline, 0 API calls). Spec: `YAMRAIL_FLEET_MCAF_SPEC_v0.2.md`; axioms: `MCAF_VALUE_AND_BOUNDARY_AXIOMS_v0.1.md`.
Replay input: committed ledgers of the n=3 ablation (`80f282e`), read-only. Nothing under `artifacts/ablation_runs/` was modified.

## Scorecard

| EC | checks | passed | failed |
|---|---|---|---|
| EC-01 | 24 | 24 | 0 |
| EC-02 | 59 | 59 | 0 |
| EC-03 | 54 | 54 | 0 |
| EC-04 | 101 | 101 | 0 |
| EC-05 | 104 | 104 | 0 |
| EC-06 | 5 | 5 | 0 |
| EC-07 | 46 | 46 | 0 |

## Spec gaps and corner cases found (decisions needed)

- **EC-01**: s3.8 'DISPATCHED: all: GATED' consumes no verdict: the driver must present the verdict again in GATED. Implemented literally; the table does not say what a code arriving in DISPATCHED means.
- **EC-01**: s3.8 has no row for a verdict arriving with zero attempts left, nor for global_left==0: implemented as HOLD(RETRY_CAP_EXCEEDED) and as 'tighter wins' (treated like left==0).
- **EC-01**: CLOSED by the v0.2 amendment: the REPAIR_BUDGET_EXHAUSTED 'else HOLD' row now names HOLD_PROMOTE_EXHAUSTED (no tier above) and PROMOTE_BLOCKED (promotion cap reached or next breaker open); the red-team suite pins PROMOTE_BLOCKED for promos=2.
- **EC-01**: REPAIR/PROMOTE/ACCEPTED are driver states: any verdict arriving there is HOLD(ROUTER_UNKNOWN_STATE) per the last row of s3.8.
- **EC-02**: CLOSED by the v0.2 amendment: streak-excluded codes (PROVIDER_ERROR, HARNESS_FAULT, HOLD_GENKA_*, MODE_*) neither increment nor reset an active capability streak; tested for every excluded code (interleaving and mid-streak).
- **EC-02**: DEFECTS FOUND AND FIXED IN THE PROTOTYPE (spec text is ambiguous, so the spec should say it): (1) a naive F3 that swallows the whole temp path leaves ':12:5' unnormalised, so identical errors from different run dirs got different fingerprints; F3 must replace only the temp root + run dir. (2) F6 'file.ext:12:3' written as a bare numeric-extension rule rewrites IPv4 ports (127.0.0.1:8080 -> :<L>); the extension must contain a letter.
- **EC-02**: F8 treats any 10/13-digit number starting with 1 as an epoch: errors that differ only in such a number (e.g. a byte count) merge.
- **EC-02**: F14 keeps only the first 12 lines: errors distinguished only by later lines share a fingerprint and can trigger a premature PROMOTE.
- **EC-03**: CLOSED by the v0.2 amendment: max_tokens/ctx violations -> HOLD_GENKA_CONTEXT_LIMIT, usage above the reserve -> HOLD_GENKA_SETTLEMENT_OVERRUN. STILL OPEN: a zero-length request has no named code (implemented HOLD_GENKA_ARITHMETIC_ERROR).
- **EC-03**: 'prompt bytes as token upper bound' makes the ctx check conservative: large ASCII prompts can be refused although they fit in tokens.
- **EC-04**: CLOSED by the v0.2 amendment: a step 2 inside min_delay is HOLD_SOLO_TOO_EARLY and does not consume its token. STILL OPEN: SOLO_TWO_STEP_DENIED and TOKEN_REPLAY are verifier reasons, not router enum members (every denial maps to router HOLD).
- **EC-04**: Decision recorded: a too-early step 2 is NOT consumed (works after the delay); a stricter reading would burn it.
- **EC-04**: SOLO_TWO_STEP returns the nonce to the same actor who mints step 2: it binds ordering and delay, not a second human (the spec's honest-limit paragraph holds).
- **EC-05**: A5 lists T9 errors only as DUPLICATE/UNKNOWN/MISSING_KEY and NON_BOOL_VALUE; enum/int domain errors (BAD_VALUE) are an extension added here and need a spec decision.
- **EC-05**: T11 exemption is UNAVAILABLE until SCOPE-001: scope001_available must be a host fact, never a packet field (the simulator takes it as input; a real router must not).
- **EC-05**: The exit-grant digest here hashes the whole feature list, so ANY feature change (even benign) invalidates the grant: strict, possibly too strict for repair loops.
- **EC-06**: CLOSED by the v0.2 amendment: functional failures (CLASS_FAILED:*, other CHECK_FAILED:*, SAFE-069 host-gate denials) are TASK_ASSERTION_FAILED, a streak-counting code. The replay below is the single unified run with that code registered.
- **EC-06**: N=2 at T4 can cut off recoverable runs: see passes_cut_off in the replay table (a trial the harness later passed but the router stopped).
- **EC-06**: Replay fingerprints come from the harness's blind code set (raw compiler/verifier text was not stored), so streak identity is coarser than production F1..F14.

## EC-06 replay: G3 logs through the router (TASK_ASSERTION_FAILED registered)

Assumed starting tiers: nemotron-3-ultra = T4 (budget 4, N=2 stop), gpt-oss-120b = T3 (budget 2, N=2, promote to T4). Token figures are logged `total_tokens`.
'Not spent' = tokens of attempts at the same tier the router would not have dispatched. The promoted tier's own spend is NOT in these logs, so the saving is gross, not net.

| model | task | trials | harness pass | router accepted | promote | hold | passes cut off | false clears | attempts actual->router | tokens actual | tokens not spent (gross) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| nemotron-3-ultra-550b-a5 | BENCH1 | 3 | 3 | 2 | 0 | 1 | 1 | 0 | 6->4 | 65234 | 23696 |
| nemotron-3-ultra-550b-a5 | BENCH2 | 3 | 3 | 3 | 0 | 0 | 0 | 0 | 4->4 | 106383 | 0 |
| nemotron-3-ultra-550b-a5 | BENCH3 | 3 | 1 | 1 | 0 | 2 | 0 | 0 | 11->10 | 199174 | 11719 |
| gpt-oss-120b | BENCH1 | 3 | 2 | 1 | 2 | 0 | 1 | 0 | 9->6 | 78880 | 25250 |
| gpt-oss-120b | BENCH2 | 3 | 0 | 0 | 3 | 0 | 0 | 0 | 12->6 | 266328 | 133103 |
| gpt-oss-120b | BENCH3 | 3 | 0 | 0 | 3 | 0 | 0 | 0 | 12->6 | 124440 | 61799 |

| model | attempts actual->router | tokens actual | tokens not spent (gross) | share | passes cut off | false clears |
|---|---|---|---|---|---|---|
| nemotron-3-ultra-550b-a5 | 21->18 | 370791 | 35415 | 9.6% | 1 | 0 |
| gpt-oss-120b | 33->18 | 469648 | 220152 | 46.9% | 1 | 0 |

