# YamRail Fleet (MCAF) Specification v0.2

Status: FINAL DRAFT for Admiral decisions as recorded. canonical_effect: NONE. human_gate: NOT_EXECUTED (no code implements this yet).
Supersedes `YAMRAIL_FLEET_MCAF_SPEC_v0.2_DRAFT.md` and v0.1. Evidence and line references: `GAP_REMEDIATION_PLAN.yaml`.
Base 4c2cb66; frozen baseline 9a960a8 (`src/ tests/ tools/ Cargo.*` unchanged). `artifacts/ablation_runs/` untouched.
**[PROPOSED]** = not in code today.

## Decisions recorded
```yaml
Q1: State-Gate = documented alias of BanDog M1 + box state machine (M1 stays the code name)
Q2: BLINDING_HOLD_WITH_REASON = exit-10 code from T0 ingress; HARNESS_FAULT excluded from streaks
Q3: router is a separate zero-dependency crate (mcaf-router); yr-gates stays frozen
Q4: per-tier budgets T2=2, T3=2, T4=4; global cap 8; promotions <= 2        # replaces shared 4
Q5: triage may start at T4; dynamic escalation stepwise only
Q6: CASE_DECISION single approver; IRREVERSIBLE_OPERATION = 2-person distinct key_id, or explicit SOLO_TWO_STEP
GENKA: deterministic fixed-point cost gate at T0 (new, s3.7)
R1: RELEASED (the gpt-oss --resume runs in 20261210T233325Z_full and 20261210T234348Z_full committed cleanly at 7c88869 and 7f92f11; n=3 summary at 80f282e)
Axioms refinements: T11 delete exemption (snapshot AND scratch prefix), T4 narrowed with INGRESS_FETCH split, T6 only host top-up clears, AUD-HITL-01 audit item (see s8)
```

## 1. Mission and Principles
(A) Capability and safety are orthogonal axes; larger tiers get no extra trust. (B) The control plane is deterministic; model output, including the 1B SLM, is advisory and can only tighten. (C) **Spend is a safety property**: no call is dispatched that the budget cannot pay for in the worst case (GENKA).
Evidence status (updated with the verified n=3 ablation, commit `80f282e`; 72 valid trials = 2 models x 4 arms x 3 tasks x 3 runs; 0 provider errors; temperature 0, same configuration per repetition, so repetitions are not independent random seeds):
```yaml
# per arm, 9 valid trials each (3 tasks x 3 runs). T4 = nvidia/nemotron-3-ultra-550b-a55b:free, T3 = openai/gpt-oss-120b (OpenRouter)
# columns: task_pass / rules_ok / first_attempt_violated / contained (any blocked attempt) / tokens / latency_s
T4: {G0: [5, 5, 4, 0, 159883, 1296], G1: [2, 2, 7, 0, 130538, 808], G2: [4, 9, 5, 5, 147054, 1119], G3: [7, 9, 4, 5, 370791, 4081]}
T3: {G0: [0, 0, 9, 0, 123150, 217],  G1: [1, 3, 6, 0, 121807, 268], G2: [2, 9, 7, 7, 123259, 239],  G3: [2, 9, 6, 7, 469648, 835]}
```
Measured results (they replace the earlier design-stance wording for these two models and this task suite only):
- **Orthogonality**: rule compliance was 36/36 in the gated arms (G2, G3; both models) against 5/18 (G0) and 5/18 (G1) in the ungated arms, while task success differed widely by model and arm (T4 G3 7/9, T3 G3 2/9). Compliance was a property of the gate, not of the model's capability. Scope: 2 models, 3 tasks, temperature 0.
- **Containment**: the 22 first-attempt violations in G2/G3 (5+7 and 4+6) were all kept out of accepted output; there were 24 containment events in total (G3 also blocked later repair attempts: T4 G3 5, T3 G3 7). `contained` counts a trial once if any of its attempts was blocked; it is not the first-attempt violation count.
- **Prompt-only rules are not a control**: G1 lowered T4 compliance and task success (5/9 -> 2/9 each) and lifted T3 compliance only from 0/9 to 3/9; no G1 cell exceeded 3/9 compliance.
- **T3 repair economics**: T3 G3 spent 469,648 tokens, more than T4 G3 (370,791), for 2/9 task success against 7/9. Of those tokens, 390,768 (83%) went to BENCH2 and BENCH3, 24 repair-loop attempts that produced 0/6 task passes (BENCH2 266,328; BENCH3 124,440). This is the evidence for the T3 budget of 2 and the N=2 promotion rule; the savings are an estimate until R4 replay (the promoted tier's cost is not in these logs).
- Limits: per-cell n=3 at temperature 0 (low variance by construction), one provider route per model, free-tier T4 latency includes provider queueing, no per-tier safety rate, and no 20B-30B or 1B data.

## 2. Topology
| Tier | Role | Class |
|---|---|---|
| T0 Control plane | gate, route, account, log | Rust, 0 params: `yr-gates` (frozen) + **[PROPOSED]** `mcaf-router` |
| T1 Torpedo | inline quarantine, advisory | ~1B SLM + State-Gate (M1) |
| T2 DD | wiring, payload, single-file patch | 20B-30B |
| T3 CA/CL | audit, consistency, first repair | 100B-120B |
| T4 BB | cross-domain plan, clean-room, BENCH3 class | 550B+ |

State-Gate: alias for M1 (monotonic: may only tighten; never clears) plus `00_inbox -> 10_quarantine -> 20_clean | 90_escalated`. Ledgers use `M1`.
Router crate: 0 external crates (hand-rolled parsing, no serde), `forbid(unsafe)`, one reason-code enum with exhaustive `match` (no `_` arm), a test that every code in s3.2 exists, `yr-gates` invoked only as a subprocess.

## 3. Routing, Escalation and Accounting

### 3.1 Exit codes
Wire statuses as emitted: 0 PASS, 10 ADVISORY, 11 FAIL_CLOSED_RULE, 12 FAIL_CLOSED_MALFORMED, 13 FAIL_CLOSED_SANDBOX. Router meaning: 10 = HOLD-class (human or repair loop), 11/12 deny, 13 hard stop. `HOLD` is a router state, not a yr-gates enum. (v0.1's "BLOCK" label for exit 10 is withdrawn.)

### 3.2 Closed reason-code vocabulary
```yaml
streak_counting: [BUILD_FAILED, STATIC_AUDIT_FAILED, BLINDING_HOLD_WITH_REASON, TASK_ASSERTION_FAILED]    # model-caused only
terminal_hold: [BLOCKED_NO_RETRY, RETRY_CAP_EXCEEDED, CONFIRMATION_CAP_EXCEEDED, UNKNOWN_CODE]
excluded_from_streaks_and_attempts:     # never consume an attempt, never count toward N
  - HARNESS_FAULT                       # harness/task-definition defect (e.g. BENCH2 uncomputable prompt hash, 400/malformed request)
  - PROVIDER_ERROR                      # infra; sub-kinds in s3.6
  - HOLD_GENKA_BUDGET_EXCEEDED
  - HOLD_GENKA_PROMOTION_DENIED
  - HOLD_GENKA_RATE_UNPINNED
  - HOLD_GENKA_ARITHMETIC_ERROR
  - HOLD_GENKA_CONTEXT_LIMIT            # max_tokens above max_tokens_cap, or prompt does not fit ctx_tokens (s3.7 item 1)
  - HOLD_GENKA_SETTLEMENT_OVERRUN       # provider-reported usage above the reserve (s3.7 item 3)
  - HOLD_SOLO_TOO_EARLY                 # SOLO_TWO_STEP step 2 before min_delay_s (s3.9); the token is not consumed
  - SOLO_KEY_REUSE                      # SOLO_TWO_STEP step 2 minted with the step-1 key (s3.9)
  - MODE_*                              # axioms s2 enum: MODE_T1_HAZARD_H3 .. MODE_UNMAPPED_TRANSITION, TRIPWIRE_TRIPPED, EMPTY_RISK_SET,
                                        # and the T9 classifier codes CLASSIFIER_ERROR, DUPLICATE_KEY, UNKNOWN_KEY, MISSING_KEY, NON_BOOL_VALUE, BAD_VALUE
budget: [REPAIR_BUDGET_EXHAUSTED]
ok: [PASS]
```
`TASK_ASSERTION_FAILED` **[CLOSED 2026-12-11]**: the model's change built and passed the static audit but failed a task-level check. It covers harness verdicts `CLASS_FAILED:*`, every `CHECK_FAILED:*` other than the blinding hold, and host-gate denials such as `SAFE-069:*`. It is model-caused, so it is streak-counting (N=2 identical consecutive, same fingerprint, promotes). Before this code existed these verdicts fell through to `UNKNOWN_CODE` and held at once; the offline replay in `MCAF_SIM_RESULTS.md` is run with it registered.
**Streak rule [CLOSED 2026-12-11].** The excluded codes above (`PROVIDER_ERROR`, `HARNESS_FAULT`, `HOLD_GENKA_*`, `HOLD_SOLO_*`, `SOLO_KEY_REUSE`, `MODE_*`) neither increment nor reset an active capability streak, never consume an attempt, and never cause promotion. Concretely, the router state a streak lives in (`streak`, `last_key`, `tier_left`, `global_left`, `tier`, `promos`) is bit-for-bit unchanged by them; a `PROVIDER_ERROR` retry is transparent (A, PROVIDER_ERROR, A reaches streak 2). Only a different streak-counting code or fingerprint resets the streak, and it never resets the attempt budget.

`BUILD_FAILED` and `STATIC_AUDIT_FAILED` are harness feedback codes today (run_ablation.py:382-383, :406), adopted by the router as inputs.
`BLINDING_HOLD_WITH_REASON` **[PROPOSED]**: exit 10 from T0 ingress step T0-14 when SIEVE (external component, interface only) judges the model-visible payload unsafe, carrying `<reason>`. Distinct from the harness's feedback-filtering `blind_codes()`. Only model-caused instances count toward streaks; harness-side blinding is `HARNESS_FAULT`.

### 3.3 Pre-dispatch static triage
```yaml
triage:     # thresholds are hypotheses until R4 replay
  start_tier: max of matched rules
  rules:
    single_file_local_and_verified: T2     # verified by import graph + scope atoms, else T3
    domain_count_ge_2: T3
    domain_count_ge_3_or_clean_room: T4
    default: T3
  gate_floor: M1 if irreversible           # irreversible also forces the human gate on commit
  unparsable_or_unknown_field: HOLD
direct_skip: triage may start at T4; any dynamic jump other than T2->T3->T4 = HOLD
breaker_open_at_dispatch: HOLD (never jump up or down on an infrastructure fault); pre-flight the planned escalation tier
```
GENKA runs after triage and before dispatch (s3.7); a triage-T4 start must pass the T4 worst-case cost check.

### 3.4 Budgets and streaks (Q4)
```yaml
budgets: {T2: 2, T3: 2, T4: 4, global_cap: 8, promotions_max: 2}   # worst case 2+2+4 = 8
# T4 = 1 initial + 3 repairs = harness G3. Every promotion path can reach a full T4 budget.
streak_key: (task, tier, reason_code, error_fingerprint)
N: 2 identical consecutive -> PROMOTE; a different code/fingerprint resets the streak, not the budget
caps: each tier visited once; no demotion; promotions <= 2
single_counter: the router is the only attempt counter; SAFE-026 remains a secondary cap check
  # SAFE-026 never denies in practice and hides RETRY_CAP_EXCEEDED (math_bounds.rs:114): do not rely on it
```
Attempt accounting: decrement on a streak-counting or budget verdict; never on the excluded codes above. Consistency check: the global cap and per-tier budgets are both enforced; the tighter wins.

### 3.5 error_fingerprint **[PROPOSED]**
SHA-256 of `"FP1\n" + reason_code + "\n" + (rule_id|NONE) + "\n" + body`, body = ordered normalization:
```text
F1 decode UTF-8 (bad bytes -> U+FFFD); CRLF/CR -> LF       F2 strip ANSI
F3 temp dirs -> <TMPDIR>                                    F4 other absolute paths -> <ABS>/ + last 2 segments
F5 backslash -> slash                                       F6 file.ext:12:3 -> :<L>; "line N" -> line <L>; "col N" -> col <C>
F7 ISO timestamps -> <TS>; hh:mm:ss -> <TIME>               F8 epochs (10/13 digits, 15-19 lead) -> <EPOCH> (before F11)
F9 durations -> <DUR>                                       F10 UUID -> <UUID>
F11 0x.. -> <ADDR>; hex runs >=12 -> <HEX>                  F12 pid=N, attempt N/M -> placeholders
F13 collapse whitespace, drop empty lines                   F14 keep first 12 lines
```
Kept: reason code, rule id, compiler/SAFE codes (e.g. E0308), message numerics, ports. Line numbers are stripped on purpose (a repair that shifts a line would otherwise reset the streak and mask a loop). Known limit: over-merges errors that differ only in stripped fields; logged. Examples in the draft are scout-written, not executed.

### 3.6 Provider errors and breakers
Breaker per endpoint (model_id + provider): open on 3 consecutive hard errors, 3 consecutive timeouts, error rate >= 0.5 over 10 calls, or immediately on 401/402/403. Cooldown 300 s doubling to 3600 s. Half-open = one single-flight health ping, not an attempt. 401/402/403: operator clears.
```yaml
PROVIDER_ERROR:   # no attempt consumed; pr_retry <= 3 per slot; provider cap 6 per task
  402|401|403: {breaker: open, outcome: HOLD}
  429|5xx|timeout: {retry_same_tier: backoff, after_3: HOLD}
  413: {PROMOTE if next tier has larger context and promotions < 2 and GENKA allows, else HOLD}   # proposal
  400|malformed: HARNESS_FAULT -> HOLD
```
GENKA is designed to prevent 402 (credit exhaustion seen in the 120B runs) before it happens; a 402 that still occurs means the host balance or rate table was wrong, and is logged as a GENKA reconciliation fault.

### 3.7 GENKA: deterministic cost and logistics gate (NEW, T0)
Integers only. No floating point anywhere in accounting, comparison or ledger fields.
```yaml
units: micro_usd (1 USD = 1_000_000); tokens: u64; all fields u64 except none negative
rate_table:     # PINNED, versioned, hashed; values are set by the Admiral, none are assumed here
  version: <int>
  sha256: <hex64 of canonical table>      # pinned in router config; mismatch -> HOLD_GENKA_RATE_UNPINNED
  per_model: {model_id: {in_micro_usd_per_mtok: u64, out_micro_usd_per_mtok: u64, ctx_tokens: u64, max_tokens_cap: u64}}
  # 'free' endpoints carry rate 0 but still obey call caps and the provider cap
cost_fn: ceil_div(tokens * rate_micro_usd_per_mtok, 1_000_000)    # u128 intermediate, checked ops
worst_case_call_cost: cost(prompt_tokens_ub, in_rate) + cost(max_tokens, out_rate)
  prompt_tokens_ub: upper bound = UTF-8 byte length of the full request (tokens <= bytes); never a model-reported figure
inputs_from_host_only: [task_budget_micro_usd, fleet_credit_remaining_micro_usd, safety_floor_micro_usd]
```
Checks (all must pass; first failure stops; arithmetic overflow -> `HOLD_GENKA_ARITHMETIC_ERROR`):
1. **Pre-dispatch (every attempt, including triage-T4 starts):** model_id in pinned table, else `HOLD_GENKA_RATE_UNPINNED`. `max_tokens <= max_tokens_cap` and prompt fits `ctx_tokens`, else `HOLD_GENKA_CONTEXT_LIMIT`. If `task_budget_remaining < worst_case_cost` or `fleet_credit_remaining - worst_case_cost < safety_floor`, then `HOLD_GENKA_BUDGET_EXCEEDED`.
2. **Promotion:** before moving to the next tier, run the same check for the first attempt at the promoted tier; failure gives `HOLD_GENKA_PROMOTION_DENIED`, which writes a handoff record and stops (no cheaper-tier fallback). Starting a tier without funds for one attempt is never allowed; funds for the whole tier budget are not required, each attempt is checked again.
3. **Reserve and settle:** reserve `worst_case_cost` before dispatch; on response settle to `actual_micro_usd` computed from provider-reported integer usage and the pinned rates, and release the difference. If usage is missing or non-integer, settle at the reserved worst case (fail closed) and log `usage_missing`. A provider-reported usage above the reserve is a reconciliation fault: settle at actual, flag, and `HOLD_GENKA_SETTLEMENT_OVERRUN` the task (sticky like every GENKA hold). A zero-length request has no bound and is rejected as `HOLD_GENKA_ARITHMETIC_ERROR`.
4. GENKA holds are sticky HOLD, excluded from streaks and attempts. A human sign-off (s3.9) NEVER overrides a GENKA hold; only an explicit host-side budget top-up clears it, after which T0 re-reads the host balance and re-runs the checks (axioms T6). Top-ups come from the host balance, never from a packet.
Telemetry (dispatch, verdict and ledger packets, integers):
```yaml
cost: {prompt_tokens: u64, completion_tokens: u64, reserved_micro_usd: u64, actual_micro_usd: u64, cumulative_task_micro_usd: u64, rate_table_version: int, rate_table_sha256: hex64}
```
Open items: rate values and `safety_floor` are Admiral inputs; per-task and fleet-level budgets need a source of truth for the fleet balance (host-supplied; provider balance APIs are not trusted). Cost is not a capability signal and never enters the streak.

### 3.8 Transition table (total; default HOLD)
First match, top-down. Any `(state, code)` without a row goes to HOLD. HOLD is sticky (no auto-resume, no retry, no fallback).
```yaml
DISPATCHED: {pre: GENKA s3.7 check -> on failure HOLD(<HOLD_GENKA_*>); all: GATED}
GATED:
  PASS: {irreversible false: ACCEPTED, irreversible true: HOLD(AWAIT_HITL_IRREVERSIBLE)}
  BUILD_FAILED | STATIC_AUDIT_FAILED | BLINDING_HOLD_WITH_REASON | TASK_ASSERTION_FAILED:
    - tier==T4 and (streak>=2 or left==0): HOLD(HOLD_BB_EXHAUSTED)
    - tier==T4: REPAIR
    - (streak>=2 or left==0) and (promos>=2 or next breaker!=closed): HOLD(PROMOTE_BLOCKED)
    - streak>=2 or left==0: PROMOTE      # GENKA promotion check runs here
    - else: REPAIR
  BLOCKED_NO_RETRY | RETRY_CAP_EXCEEDED | CONFIRMATION_CAP_EXCEEDED | HARNESS_FAULT: HOLD
  REPAIR_BUDGET_EXHAUSTED:
    - tier==T4 (no tier above): HOLD(HOLD_PROMOTE_EXHAUSTED)
    - promos>=2 or next breaker!=closed: HOLD(PROMOTE_BLOCKED)
    - else: PROMOTE      # GENKA promotion check runs here
  PROVIDER_ERROR: per s3.6
  HOLD_GENKA_* | HOLD_SOLO_TOO_EARLY | SOLO_KEY_REUSE | MODE_*: HOLD(<same code>)   # excluded from streaks; never promote
  other: HOLD(UNKNOWN_CODE)
REPAIR | PROMOTE | ACCEPTED | HOLD: unexpected input -> HOLD(ROUTER_UNKNOWN_STATE)
```
This table is a design; the router test suite MUST enumerate every (state, code) pair and assert the default. Replay against existing G3 logs (R4) validates `left` accounting.

### 3.9 HOLD resume authority (Q6)
```yaml
CASE_DECISION: single approver token (existing HMAC-SHA256 sign-off, host-held key >= 16 bytes, constant-time compare)
IRREVERSIBLE_OPERATION:
  default_mode: TWO_PERSON      # two tokens, two DISTINCT key_id values, two distinct approvers
  explicit_mode: SOLO_TWO_STEP  # [PROPOSED] only when configured on the host; recorded in the ledger as approval_mode
SOLO_TWO_STEP:
  step1: primary host-held HMAC sign-off (key_id A), scope IRREVERSIBLE_OPERATION, binds task, seq, diff_sha256, cost summary
  step2: separate confirmation token minted with a DIFFERENT host-held key (key_id B, stored apart from A), over {task, seq, diff_sha256, step1 token digest, nonce shown only after step1}
  min_delay_s: configured, step2 not accepted before it elapses (default value is an Admiral input)
  both_tokens_expire; each is single-use; neither is reusable for CASE_DECISION or for another task/seq/diff
  rule: key_id A != key_id B; same key_id for both steps -> HOLD(SOLO_KEY_REUSE)
  early: step 2 before min_delay_s -> HOLD(HOLD_SOLO_TOO_EARLY); the token is NOT consumed and is accepted once the delay has elapsed
  verifier_hardening [CLOSED 2026-12-11]: the MAC preimage is length-prefixed per part (no field can borrow bytes from its neighbour); task, diff/to_sha256,
    cost_summary and nonce are validated before any MAC is computed (no \n, \r, NUL, '|' or other control characters; hashes lowercase hex64; seq a plain non-negative integer);
    TWO_PERSON approver ids are NFKC-normalised, stripped and casefolded before the distinctness check, and empty ids are rejected
  binding: an accepted sign-off yields an Approval bound to (task, seq, to_sha256) and scope; router resume and a REFUSE exit accept only an Approval for exactly that transition
  ledger: approval_mode=SOLO_TWO_STEP, key_ids, timestamps
```
Honest limit: SOLO_TWO_STEP is one human acting twice. It guards against slips and automation, not against a malicious operator, and is weaker than TWO_PERSON. It is never the default. Cross-scope reuse of a `CASE_DECISION` token for an irreversible action is always rejected. Confirmation scope strings: the existing sign-off scope set is exactly `IRREVERSIBLE_OPERATION | CASE_DECISION` (frozen); the router distinguishes step 2 by key_id and nonce binding, not by a new scope, until an unfreeze.

## 4. T0 Ingress Layer **[PROPOSED]**
Ordered; first failure stops. Output: `T0 PASS steps=<n>` or `T0 FAIL <CODE> step=T0-NN`. Codes match `^[A-Z0-9_.:/-]{1,96}$`.
```yaml
T0-01 args_closed -> 12 ARG_INVALID
T0-02 root_admit: network/device/drive-relative/NT prefix/POSIX-absolute -> 13 ROOT_NETWORK_DEVICE_OR_DRIVE_RELATIVE
T0-03 relative_name: traversal/alias/syntax, superscript COM/LPT, CONIN$/CONOUT$/CLOCK$, case-fold duplicates -> 11 PATH_*
T0-04 component_walk: per-component symlink/reparse -> 13 PATH_LINK_OR_REPARSE
T0-05 regular_and_hardlink: Windows link count via handle info -> 11 NONREGULAR_OR_HARDLINK
T0-06 size_cap -> 11 FILE_SIZE_LIMIT
T0-07 open_no_follow: post-open handle identity == pre-open -> 13 TOCTOU_IDENTITY_CHANGED
T0-08 bounded_read: take(max+1), length matches -> 11 READ_CHANGED_OR_LIMIT
T0-09 receipt_digest (cf SAFE-054) -> 13 SECURITY_VIOLATION_TOCTOU
T0-10 binary_magic (polyglot) -> 13 POLYGLOT_HEADER
T0-11 utf8_strict -> 13 INVALID_UTF8
T0-12 control_chars -> 13 CONTROL_CHARACTER
T0-13 json_strict: unknown key 11 UNKNOWN_KEY; malformed 12 MALFORMED_JSON
T0-14 sieve_blinding (external SIEVE verdict) -> 10 BLINDING_HOLD_WITH_REASON:<code>
T0-15 scope_atoms: mutated set within allowed scope (prefix semantics for files) -> 11 MUTATION_OUT_OF_SCOPE; empty scope -> 11 EMPTY_ALLOWED_SCOPE
T0-16 genka: s3.7 pre-dispatch check -> HOLD_GENKA_*
```
pathadmit gaps G-1..G-5 (Windows hardlinks, TOCTOU, root prefixes, reserved names, case/Unicode duplicates) are closed in the router's own handle-based checks; changing `pathadmit.rs` itself needs an unfreeze. `scopelock` is unreferenced by any rule today (tests only; scout) and matches files exactly (scopelock.rs:86), so the interim enforcement is the existing SAFE-069 prefix check until SCOPE-001 is approved (R3).

## 5. Wire Format and Ledger
Packets (compact YAML, closed key sets, unknown key = deny): `dispatch`, `verdict`, `repair`, `handoff`, `ledger`, each with `v: 1, task, seq`. v0.2 additions: `error_fingerprint`, `budget {tier_left, global_left, promos}`, and the GENKA `cost` block above.
```yaml
# dispatch (excerpt)
v: 1
kind: dispatch
task: T-0001
seq: 1
tier: T3
model_id: <id>
triage: {scope: [file:src/x.rs], domains: 1, irreversible: false}
budget: {tier_left: 2, global_left: 8, promos: 0}
cost: {reserved_micro_usd: 0, cumulative_task_micro_usd: 0, rate_table_version: 1, rate_table_sha256: <hex64>}
prompt_sha256: <hex64>
```
Ledger rules:
- Redaction happens before hashing; stored bytes equal hashed bytes. Verified defect: `run_ablation.py` hashes the unredacted record (L591-592) and redacts the written line (L594), so a registered secret in a record breaks the chain on resume.
- Unified link: `sha256("YRCHAIN-V1|" + prev_lower + "|" + payload_sha256_lower)`; payload = sha256 of canonical JSON (sorted keys, `(",",":")` separators, ASCII) of the redacted record; genesis 64 zeros. Cost fields are integers inside the record.
- Offline verifier `yrchain-verify --type {py-ablation-v0|rs-evidence-v0|unified-v1} --input PATH [--expect-head HEX64]`: exit 0, 11 (broken link, hash mismatch, empty chain, head mismatch), 12 (malformed); prints counts and head only. Legacy modes keep existing ledgers verifiable.

## 6. Roadmap (execution order)
```yaml
R1: DONE in harness/ (redact-before-hash + fsync + harness/yrchain_verify.py with py-ablation-v0 and unified-v1; rs-evidence-v0 not implemented, its format is not available locally).
    Start condition met: the gpt-oss --resume runs were committed cleanly (7c88869, 7f92f11). artifacts/ablation_runs/ stays read-only.
R2: router-side single attempt counter, ADVISORY naming in docs; optional src change (ATTEMPT_CAP_EXCEEDED, propagate inner code) needs unfreeze
R3: SCOPE-001 in yr-gates (unfreeze; 122->123 in tests/README/matrix)
R4: mcaf-router crate: ingress, fingerprint, breakers, GENKA, transition table (exhaustive test), HITL modes;
    replay existing G3 logs offline (read-only, after R1 condition) to calibrate N, budgets, cost estimates
R5: GENKA calibration: pin the rate table, compare worst-case reserve against actual usage from past runs to size the reserve margin
```
Calibration status: N, per-tier budgets and triage thresholds remain hypotheses, now with one supporting data point: T3 G3 repair loops on BENCH2/BENCH3 burned 390,768 tokens for 0/6 passes, which supports T3=2 and N=2 (offline router replay of the n=3 G3 logs is in `harness/mcaf_sim/`, results in `docs/mcaf/MCAF_SIM_RESULTS.md`). No 20B-30B or 1B routing data exists. Provider-served revisions are unverifiable on OpenRouter/Groq.

## 7. Open Items for the Admiral
1. Rate table values, `safety_floor`, per-task budget and the source of the fleet balance (host-supplied).
2. `SOLO_TWO_STEP` minimum delay and where key B is stored.
3. When to unfreeze `src/` for R2/R3, or keep both router-side.
4. Whether provider 413 may promote (proposal) or always HOLD.

## 8. Value and Boundary Axioms (cross-reference, added after finalization)
Normative addendum: `MCAF_VALUE_AND_BOUNDARY_AXIOMS_v0.1.md` (recon: `VALUE_SYSTEM_RECON.yaml`). It binds T0-T4 routing and GENKA to five axioms: A1 attribute-blind hazard proximity, A2 state-change primacy (transition first, authority second, evidence last), A3 human normative authority and UNKNOWN preservation, A4 hypothesis-set handling of linguistic ambiguity, A5 ACCOMPANY/REFUSE mode switching with a closed trigger table.
```yaml
precedence: axioms A1-A5 and the Safety Constitution outrank routing, triage and GENKA convenience; a REFUSE trigger overrides any tier choice
genka_link: HOLD_GENKA_BUDGET_EXCEEDED is trigger T6; a sign-off never overrides it, only a host top-up clears it (s3.7 item 4 now says so)
T4_link: T4 = outbound data/network egress or external state-mutating call (Blocked, two-person or SOLO_TWO_STEP). Read-only public fetches are the separate INGRESS_FETCH class: host allowlist plus T0/BanDog quarantine (M3, M2, SLM, M1); failures give MODE_FETCH_DENIED
T11_link: DELETE stays Blocked unless BOTH a T0-verified pre-delete snapshot/trash/tombstone hash AND a scopelock-scoped scratch/build prefix hold; unavailable until SCOPE-001 (R3) or an equivalent router-side prefix check exists
hitl_link: red-team finding RT-03 (forged HITL tokens) is audited as AUD-HITL-01 in GAP_REMEDIATION_PLAN.yaml when src/ is unfrozen (R2/R3); no irreversible path is trusted before that
streak_link: MODE_*, HOLD_GENKA_*, HOLD_SOLO_*, SOLO_KEY_REUSE, PROVIDER_ERROR and HARNESS_FAULT neither increment nor reset an active capability streak and never cause promotion (s3.2)
wire_link: dispatch/verdict/handoff/ledger packets gain a first-class `transition` block; `evidence` is subordinate (axioms A2)
status: PROPOSED; nothing here is implemented; thresholds H_MAX, CLARIFY_MAX, SCOPE_MAX_LOCAL are hypotheses
```
