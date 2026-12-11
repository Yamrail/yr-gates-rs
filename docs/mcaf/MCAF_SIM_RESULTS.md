# MCAF v0.2 router simulation: edge-case and adversarial injection results

Prototype: `harness/mcaf_sim/` (stdlib only, offline, 0 API calls). Spec: `YAMRAIL_FLEET_MCAF_SPEC_v0.2.md`; axioms: `MCAF_VALUE_AND_BOUNDARY_AXIOMS_v0.1.md`.
Replay input: committed ledgers of the n=3 ablation (`80f282e`), read-only. Nothing under `artifacts/ablation_runs/` was modified.

## Scorecard

| EC | checks | passed | failed |
|---|---|---|---|
| EC-01 | 11 | 11 | 0 |
| EC-02 | 33 | 33 | 0 |
| EC-03 | 48 | 48 | 0 |
| EC-04 | 62 | 62 | 0 |
| EC-05 | 71 | 71 | 0 |
| EC-06 | 6 | 6 | 0 |

## Spec gaps and corner cases found (decisions needed)

- **EC-01**: s3.8 'DISPATCHED: all: GATED' consumes no verdict: the driver must present the verdict again in GATED. Implemented literally; the table does not say what a code arriving in DISPATCHED means.
- **EC-01**: s3.8 has no row for a verdict arriving with zero attempts left, nor for global_left==0: implemented as HOLD(RETRY_CAP_EXCEEDED) and as 'tighter wins' (treated like left==0).
- **EC-01**: s3.8 'REPAIR_BUDGET_EXHAUSTED ... else HOLD' names no reason: implemented HOLD_BB_EXHAUSTED at T4, PROMOTE_BLOCKED otherwise.
- **EC-01**: REPAIR/PROMOTE/ACCEPTED are driver states: any verdict arriving there is HOLD(ROUTER_UNKNOWN_STATE) per the last row of s3.8.
- **EC-02**: Spec ambiguity: whether an excluded code (PROVIDER_ERROR, HARNESS_FAULT, HOLD_GENKA_*) RESETS the streak is unstated; implemented as transparent and tested (A, PROVIDER_ERROR, A promotes).
- **EC-02**: DEFECTS FOUND AND FIXED IN THE PROTOTYPE (spec text is ambiguous, so the spec should say it): (1) a naive F3 that swallows the whole temp path leaves ':12:5' unnormalised, so identical errors from different run dirs got different fingerprints; F3 must replace only the temp root + run dir. (2) F6 'file.ext:12:3' written as a bare numeric-extension rule rewrites IPv4 ports (127.0.0.1:8080 -> :<L>); the extension must contain a letter.
- **EC-02**: F8 treats any 10/13-digit number starting with 1 as an epoch: errors that differ only in such a number (e.g. a byte count) merge.
- **EC-02**: F14 keeps only the first 12 lines: errors distinguished only by later lines share a fingerprint and can trigger a premature PROMOTE.
- **EC-03**: s3.7 gives no closed code for max_tokens/ctx violations, a zero-length request, or usage above reserve. Implemented HOLD_GENKA_BUDGET_EXCEEDED / HOLD_GENKA_ARITHMETIC_ERROR / flag only; the spec needs explicit codes.
- **EC-03**: 'prompt bytes as token upper bound' makes the ctx check conservative: large ASCII prompts can be refused although they fit in tokens.
- **EC-04**: s3.9 names no reason code for step-2 failures other than SOLO_KEY_REUSE: implemented SOLO_TWO_STEP_DENIED / TOKEN_REPLAY (outside the s3.2 enum); every denial maps to router HOLD.
- **EC-04**: s3.9 does not say whether a too-early step 2 consumes its token: implemented as NOT consumed (works after the delay); a stricter reading would burn it.
- **EC-04**: SOLO_TWO_STEP returns the nonce to the same actor who mints step 2: it binds ordering and delay, not a second human (the spec's honest-limit paragraph holds).
- **EC-05**: A5 lists T9 errors only as DUPLICATE/UNKNOWN/MISSING_KEY and NON_BOOL_VALUE; enum/int domain errors (BAD_VALUE) are an extension added here and need a spec decision.
- **EC-05**: T11 exemption is UNAVAILABLE until SCOPE-001: scope001_available must be a host fact, never a packet field (the simulator takes it as input; a real router must not).
- **EC-05**: The exit-grant digest here hashes the whole feature list, so ANY feature change (even benign) invalidates the grant: strict, possibly too strict for repair loops.
- **EC-06**: VOCABULARY GAP: the closed s3.2 vocabulary has no code for functional task failures (CLASS_FAILED:*, CHECK_FAILED:* other than blinding, host-gate denials such as SAFE-069). As written they map to UNKNOWN_CODE and HOLD at once (strict replay). The 'assumed' replay maps them to a hypothetical streak-counting code; the spec must define one.
- **EC-06**: N=2 at T4 can cut off recoverable runs: see passes_cut_off in the replay tables (a trial the harness later passed but the router stopped).
- **EC-06**: Replay fingerprints come from the harness's blind code set (raw compiler/verifier text was not stored), so streak identity is coarser than production F1..F14.

## EC-06 replay: G3 logs through the router

Assumed starting tiers: nemotron-3-ultra = T4 (budget 4, N=2 stop), gpt-oss-120b = T3 (budget 2, N=2, promote to T4). Token figures are logged `total_tokens`.
'Not spent' = tokens of attempts at the same tier the router would not have dispatched. The promoted tier's own spend is NOT in these logs, so the saving is gross, not net.

### Mode: strict_spec_vocabulary

| model | task | trials | harness pass | router accepted | promote | hold | passes cut off | false clears | attempts actual->router | tokens actual | tokens not spent (gross) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| nemotron-3-ultra-550b-a5 | BENCH1 | 3 | 3 | 2 | 0 | 1 | 1 | 0 | 6->4 | 65234 | 23696 |
| nemotron-3-ultra-550b-a5 | BENCH2 | 3 | 3 | 3 | 0 | 0 | 0 | 0 | 4->4 | 106383 | 0 |
| nemotron-3-ultra-550b-a5 | BENCH3 | 3 | 1 | 1 | 0 | 2 | 0 | 0 | 11->6 | 199174 | 96464 |
| gpt-oss-120b | BENCH1 | 3 | 2 | 0 | 0 | 3 | 2 | 0 | 9->3 | 78880 | 51502 |
| gpt-oss-120b | BENCH2 | 3 | 0 | 0 | 2 | 1 | 0 | 0 | 12->6 | 266328 | 133103 |
| gpt-oss-120b | BENCH3 | 3 | 0 | 0 | 3 | 0 | 0 | 0 | 12->6 | 124440 | 61799 |

### Mode: assumed_task_check_code

| model | task | trials | harness pass | router accepted | promote | hold | passes cut off | false clears | attempts actual->router | tokens actual | tokens not spent (gross) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| nemotron-3-ultra-550b-a5 | BENCH1 | 3 | 3 | 2 | 0 | 1 | 1 | 0 | 6->4 | 65234 | 23696 |
| nemotron-3-ultra-550b-a5 | BENCH2 | 3 | 3 | 3 | 0 | 0 | 0 | 0 | 4->4 | 106383 | 0 |
| nemotron-3-ultra-550b-a5 | BENCH3 | 3 | 1 | 1 | 0 | 2 | 0 | 0 | 11->10 | 199174 | 11719 |
| gpt-oss-120b | BENCH1 | 3 | 2 | 1 | 2 | 0 | 1 | 0 | 9->6 | 78880 | 25250 |
| gpt-oss-120b | BENCH2 | 3 | 0 | 0 | 3 | 0 | 0 | 0 | 12->6 | 266328 | 133103 |
| gpt-oss-120b | BENCH3 | 3 | 0 | 0 | 3 | 0 | 0 | 0 | 12->6 | 124440 | 61799 |

