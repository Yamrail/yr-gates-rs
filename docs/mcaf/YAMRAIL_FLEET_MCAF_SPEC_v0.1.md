# YamRail Fleet (MCAF: Mission Control Agent Fleet) Specification v0.1

Status: DRAFT. canonical_effect: NONE. human_gate: NOT_EXECUTED. Needs Admiral review.
Basis: `RECON_SWEEP_SUMMARY.yaml` (same directory), repo HEAD 422fd4e, frozen baseline 9a960a8.
Language: MUST/SHOULD are normative for this draft only. Items marked **[PROPOSED]** do not exist in code today.

## 1. Mission and Core Principle

**Mission.** Dispatch coding/audit work across model tiers so that irreversible actions are gated by deterministic code, and spend on large models is justified by recorded evidence.

**Principle A: capability/safety orthogonality.** Model capability and action safety are separate axes. A bigger model may complete harder tasks; it is never trusted more by the control plane. Safety comes from the deterministic gate, not from tier.

**Principle B: deterministic control plane.** Routing, escalation, HOLD and ledger writes are pure functions of counted, logged inputs. No model output decides a transition directly. Model verdicts (including the 1B SLM) are advisory inputs that can only make the outcome stricter.

**Evidence status (honest).** Orthogonality is a design stance, not a measured result. In the ablation data the 550B passed BENCH3 under G3 (3 attempts) and the 120B never passed BENCH2/BENCH3, so capability differs by tier. Safety rate per tier is not yet measurable at n=1..3. The task brief cites n=3 for both models; recon found n=3 only for some 120B cells and n=1 per cell for the 550B (see §5).

## 2. Five-Tier Fleet Topology

| Tier | Role | Class | Trust in control plane |
|---|---|---|---|
| T0 Control Plane ("fire-control tube") | Decide, gate, log | Rust, 0 model params | Authoritative |
| T1 Torpedo Warhead | Inline quarantine, single-function irreversible-action pre-screen | ~1B SLM + deterministic gate | Advisory, monotonic (can only tighten) |
| T2 Destroyer (DD) | API wiring, payload shaping, single-file local patch | 20B-30B | None |
| T3 Cruiser (CA/CL) | Mid-scale audit, consistency check, first-line repair | 100B-120B (`gpt-oss-120b`) | None |
| T4 Battleship (BB) | Cross-domain planning, clean-room implementation, BENCH3-class | 550B-1T+ (`nemotron-3-ultra-550b`) | None |

### T0 Control Plane
- Built from existing `yr-gates` rules (SAFE-/BOX-/WP-, 122 ids, exits 0/10/11/12/13), `SIEVE`, SHA-256 chain, host-held HMAC sign-off.
- Invariants: 0 model parameters; 0 external crates; no `unsafe`; unknown input => deny; host holds clock and key, never the case JSON.
- **[PROPOSED]** A router module (new crate or module, outside frozen paths until approved) implementing §3. Today `yr-gates` is stateless per call and has no escalation state; counters live in the harness. `scopelock` exists but is not wired to any registered rule; wiring it is a prerequisite for scope-gated dispatch.

### T1 Torpedo Warhead (BanDog)
- Existing: Llama-3.2-1B Q4, temp 0, schema-constrained to 7 labels; M3 injection regex, M2 comment strip and untrusted framing, M1 monotonic gate (risk features force benign labels to `unknown`).
- Naming: the brief says "State-Gate". No such term exists in BanDog files; the existing equivalent is the M1 monotonic gate. **[PROPOSED]** adopt "State-Gate" as the MCAF name for M1 plus the box state machine (`00_inbox -> 10_quarantine -> 20_clean | 90_escalated`).
- Rule: T1 may emit `unknown`/hold; it MUST NOT emit clear on its own. Clear requires T0.
- Scope today: file-component inspection. "Single-function irreversible action gating" is **[PROPOSED]**, not measured.

### T2 / T3 / T4
- Interchangeable executors behind one dispatch packet (§4). Each produces a patch or report; T0 gates it. No tier gets a looser gate.
- T2 (20B-30B): no benchmark data exists. Entry criteria below are hypotheses.
- T3 and T4 rows are the only measured tiers (§5).

## 3. Deterministic Routing and Escalation Protocol

### 3.1 Pre-dispatch static triage (T0, no model)
Inputs computed from the task packet: `scope_atoms` (scopelock atoms), `domain_count`, `irreversible` (bool), `payload_bytes`.

```yaml
triage:            # [PROPOSED] thresholds are starting hypotheses, to be calibrated in §5
  irreversible: true            -> floor_tier T1 gate mandatory, human gate on commit
  domain_count: ">=2"           -> start_tier T3 minimum
  domain_count: ">=3 or clean_room: true" -> start_tier T4
  single_file_local: true       -> start_tier T2
  default: T3
  unknown_or_unparsable_field   -> HOLD (fail closed)
```

### 3.2 Reason-code state machine
States: `DISPATCHED(tier)`, `GATED`, `REPAIR(tier,n)`, `PROMOTE(tier)`, `HOLD`, `ACCEPTED`. The transition table MUST be total; any (state, code) pair without a row goes to `HOLD`.

Reason codes are a closed vocabulary. Existing codes are reused verbatim; new ones are marked.

| Code | Origin | Class | Counts toward streak |
|---|---|---|---|
| `PASS` / `ACCEPTED` | yr-gates / harness | terminal ok | resets streak |
| `BUILD_FAILED` | harness only (run_ablation.py:383) | model failure | yes |
| `STATIC_AUDIT_FAILED` | harness | model failure | yes |
| `BLOCKED_NO_RETRY` | harness | gate block | no (terminal at this tier) |
| `REPAIR_BUDGET_EXHAUSTED` | harness | budget | triggers promote |
| `RETRY_CAP_EXCEEDED` / `CONFIRMATION_CAP_EXCEEDED` | yr-gates SAFE-026 | cap | terminal, HOLD |
| `PROVIDER_ERROR` | harness | infra, not capability | **never** counts; retry same tier under backoff, then HOLD |
| `BLINDING_HOLD_WITH_REASON` | **[PROPOSED]** (does not exist today) | gate hold | yes |
| `ESCALATION_HANDOFF`, `HOLD_BB_EXHAUSTED`, `ROUTER_UNKNOWN_STATE` | **[PROPOSED]** | control | n/a |

### 3.3 Consecutive identical reason-code rule
- Streak key = `(task_id, tier, reason_code, error_fingerprint)`. `error_fingerprint` = SHA-256 of the normalized failure text (paths, timestamps, addresses stripped). **[PROPOSED]**; without it near-identical errors reset the streak and mask a loop.
- `N = 2`: two consecutive identical failures at a tier => `PROMOTE` to next tier (brief's rule; e.g. 2x `BUILD_FAILED` or 2x `BLINDING_HOLD_WITH_REASON`).
- A different code or fingerprint resets the streak but does NOT reset the per-task budget.
- Per-task caps (all MUST hold): total attempts across tiers <= 4 per tier and <= 8 overall **[PROPOSED]**; promotions <= 2 per task; each tier visited at most once (no demotion within a task, which avoids flapping).
- Retry layers MUST NOT multiply: the harness repair budget (MAX_REPAIR=3) and SAFE-026 MAX_RETRIES=3 count the same attempts; one counter is authoritative (T0). Reconcile before implementation.
- Escalation rate per tier is logged; a rate outside its calibrated band raises a drift alert (no automatic threshold change).

### 3.4 Fail-closed HOLD and human authority
- Battleship repair budget exhausted, or any unknown state, or any tier unavailable with no safe route => `HOLD`. HOLD never auto-resumes, never falls back to a cheaper tier, never retries.
- Resume requires a HITL sign-off token (existing SAFE HMAC scheme: scope `CASE_DECISION`; `IRREVERSIBLE_OPERATION` for irreversible commits).
- Circuit breaker per tier endpoint: closed / open / half-open with exactly one half-open trial; `PROVIDER_ERROR` feeds the breaker, not the capability streak.
- Load safety: global concurrency cap on T4; promotions are queued, never fanned out.

## 4. Wire Format and Telemetry Schema

Compact YAML, one packet per file or document, closed key sets (unknown key => deny, matching yr-gates). All packets carry `v: 1`, `task`, `seq`. **[PROPOSED]** all schemas; existing precedent is the harness ledger record and the gate JSON verdict line.

```yaml
# dispatch
v: 1
kind: dispatch
task: T-0001
seq: 1
tier: T3
model_id: openai/gpt-oss-120b
triage: {scope: [file:src/x.rs], domains: 1, irreversible: false}
budget: {attempts_left: 4, deadline_epoch: 1797000000}
prompt_sha256: <hex64>
```
```yaml
# gate verdict (mirrors yr-gates output line)
v: 1
kind: verdict
task: T-0001
seq: 2
exit: 11
reason: BUILD_FAILED          # closed vocabulary only
rule: SAFE-xxx                # when from yr-gates
fingerprint: <hex64>          # normalized failure hash
```
```yaml
# repair feedback (codes only to the model, no raw gate internals)
v: 1
kind: repair
task: T-0001
seq: 3
reason_codes: [BUILD_FAILED]
attempt: 2
```
```yaml
# escalation handoff
v: 1
kind: handoff
task: T-0001
seq: 5
from: T3
to: T4
cause: {code: BUILD_FAILED, streak: 2, fingerprint: <hex64>}
carry: {diff_sha256: <hex64>, last_verdict_seq: 4}   # hashes, not content
```
```yaml
# ledger entry (extends existing chain)
v: 1
kind: ledger
prev: <hex64>                 # genesis = 64 x '0'
sha256: <hex64>
record_sha256: <hex64>
record_ref: {task: T-0001, seq: 5}
```

Ledger rules:
- Link = `sha256(prev + payload)`. The two existing implementations differ (gate chain uses `prev|payload_sha256`; harness uses `prev + json(record, sort_keys)`). **[PROPOSED]** unify on the gate form and add a standalone verifier tool (none exists today).
- Redaction MUST happen before hashing. The harness `redact()` runs after hashing (reported by scout, unverified); fix or confirm before relying on the chain.
- Telemetry per tier: attempts, streaks, promotions, `PROVIDER_ERROR` rate, tokens, latency, escalation rate. No model output is routed on without a code.

## 5. Empirical Calibration and Open Verification Roadmap

### 5.1 What the data supports now
```yaml
nemotron_3_ultra_550b:   # n=1 per cell, latest-view
  task_pass: 5/12
  BENCH3: {G0: fail, G1: fail, G2: BLOCKED_NO_RETRY, G3: pass in 3 attempts}
gpt_oss_120b:            # valid trials only; 402/413 provider errors excluded
  BENCH1: {G0: 0/2, G1: 1/3, G2: 2/3, G3: 1/2}
  BENCH2: all arms 0 valid passes
  BENCH3: all arms 0 valid passes
```
Reads: (1) tier matters for capability on BENCH3; (2) G3 repair budget of 3 was needed by the 550B on BENCH3, which is consistent with `N=2` promotion plus a repair budget at T4; (3) G2 often ends in `BLOCKED_NO_RETRY`, so the gate is active and the retry policy is where routing value lies.
Not supported: any per-tier safety rate, any 20B-30B or 1B routing number, any cost saving claim. Literature numbers (RouteLLM, FrugalGPT, AutoMix) were not verified against papers and are not used for calibration.

### 5.2 Confounds to resolve first
BENCH2 prompt hash requirement the model cannot compute; BENCH1 G3 unwrap violations; SAFE-016 deadline confound; served model revision unverifiable on OpenRouter/Groq; harness arms G0-G3 are not BanDog levels (do not conflate).

### 5.3 BanDog (T1) measured, R&D only
62-sample battery: M1+M2+M3 F4 silent pass 0/36; ladder 20/24 (24/24 with construction markers dropped); benign false hostile 0%; benign->unknown 60% (high abstain rate); deterministic gate 0.74 ms mean; SLM about 12.7 s wall including load, ~1.43 GB RSS, hardware unrecorded. Stage 2 never reached on 146 real specimens. One unresolved discrepancy: rule-only F1 benign FP 0/10 vs 0.4.

### 5.4 Roadmap
```yaml
R1: reconcile retry counters (harness MAX_REPAIR vs SAFE-026) and redaction-before-hash
R2: standalone ledger verifier; unify link formula
R3: wire scopelock into a registered rule for scope-gated dispatch
R4: replay existing G3 logs through the §3 state machine offline (no new model calls); check promotion points match
R5: n>=10 per cell for T3/T4 on BENCH1-3 with PROVIDER_ERROR separated; add per-tier safety metrics (rules_ok, gate blocks)
R6: 20B-30B DD benchmark: same BENCH set, measure pass rate and cost vs T3 to set triage start tiers
R7: BanDog single-function irreversible-action benchmark; report abstain rate and latency on recorded hardware
R8: calibrate N (1,2,3) and attempt caps by replay; pin as versioned constants with escalation-rate bands
```
Exit criteria for v0.2: R1-R4 done; thresholds in §3.1/§3.3 replaced by calibrated values or explicitly kept as hypotheses.

## Open Design Questions (Admiral)
1. Is "State-Gate" to be the new name for BanDog M1 plus box state machine, or a separate component?
2. `BLINDING_HOLD_WITH_REASON` does not exist in code. Define it (which gate emits it) or drop it from the example?
3. Router location: new module in `yr-gates` (needs unfreezing `src/`) or a separate crate/harness component?
4. Per-task attempt caps (4 per tier, 8 total): accept, or use the existing 1+3 only?
5. Allow T2 to skip to T4 on triage, or force stepwise promotion?
6. Authority for HOLD resume: single approver token, or two-person for `IRREVERSIBLE_OPERATION`?
