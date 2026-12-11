# YamRail Fleet (MCAF) Specification v0.2 DRAFT

Status: DRAFT. canonical_effect: NONE. human_gate: NOT_EXECUTED. Supersedes v0.1 where they differ.
Basis: `GAP_REMEDIATION_PLAN.yaml` (audit findings and line refs), `RECON_SWEEP_SUMMARY.yaml`. Base 4c2cb66; frozen baseline 9a960a8.
**[PROPOSED]** = does not exist in code today. Everything under `src/ tests/ tools/ Cargo.*` stays frozen unless the Admiral unfreezes it.

## 1. Mission and Principles
Unchanged from v0.1: (A) capability and safety are orthogonal axes; (B) the control plane is deterministic, and model output (including the 1B SLM) is advisory and can only tighten a decision.
Evidence status: orthogonality remains a design stance. Data: 550B n=1 per cell (BENCH3 passed under G3 in 3 attempts), 120B n<=3 with provider-error exclusions, no per-tier safety rate.

## 2. Topology and Names
| Tier | Role | Class |
|---|---|---|
| T0 Control plane | gate, route, log | Rust, 0 params: `yr-gates` (frozen) + **[PROPOSED]** `mcaf-router` crate |
| T1 Torpedo | inline quarantine, advisory | ~1B SLM + State-Gate |
| T2 DD | wiring, payload, single-file patch | 20B-30B |
| T3 CA/CL | audit, consistency, first repair | 100B-120B |
| T4 BB | cross-domain plan, clean-room, BENCH3 class | 550B+ |

**State-Gate (Q1, accepted with conditions).** Documented alias for BanDog's M1 monotonic gate plus the box state machine (`00_inbox -> 10_quarantine -> 20_clean | 90_escalated`). It is not a new component. M1 stays the code name; ledgers and telemetry use `M1`, docs may say "State-Gate (M1)". Semantics: monotonic, may only tighten (benign labels forced to `unknown` when risk features exist); it never clears. Clearing requires T0.

**Router location (Q3, accepted).** `mcaf-router` is a separate crate; `yr-gates` is only invoked as a subprocess/CLI. Constraints: 0 external crates (hand-rolled parsing, no serde), `forbid(unsafe)`, one reason-code enum with an exhaustive `match` (no `_` arm) and a test asserting every code in §3.2 is present, so a new yr-gates code cannot silently fall into "other".

## 3. Routing and Escalation

### 3.1 Exit codes and HOLD semantics (G4)
Wire statuses stay as emitted: 0 PASS, 10 ADVISORY, 11 FAIL_CLOSED_RULE, 12 FAIL_CLOSED_MALFORMED, 13 FAIL_CLOSED_SANDBOX. "ADVISORY" is the emitted name (registry.rs:30) and is used by the harness and benchmark verifiers; v0.1's "BLOCK" label is withdrawn. Router semantics: exits 10, 11, 12, 13 are never "pass"; exit 10 is HOLD-class (needs human or a repair loop), 11/12 are deny, 13 is hard stop. `HOLD` is a router state, not a yr-gates enum. Doc wording fixes in `lib.rs:5`, `README.md:5`, `verdict.rs:4` need unfreeze (R2); until then this section governs.

### 3.2 Closed reason-code vocabulary
```yaml
counts_toward_streak: [BUILD_FAILED, STATIC_AUDIT_FAILED, BLINDING_HOLD_WITH_REASON]   # model-caused only
terminal_hold: [BLOCKED_NO_RETRY, RETRY_CAP_EXCEEDED, CONFIRMATION_CAP_EXCEEDED, HARNESS_FAULT, UNKNOWN_CODE]
budget: [REPAIR_BUDGET_EXHAUSTED]
infra: [PROVIDER_ERROR]         # sub-kinds §3.5; never consumes an attempt
ok: [PASS]
```
Notes: `BUILD_FAILED` and `STATIC_AUDIT_FAILED` are harness feedback codes today (run_ablation.py:382-383, :406), not yr-gates verdicts and not stop reasons; the router adopts them as inputs. `HARNESS_FAULT` **[PROPOSED]**: failures caused by the harness or task definition (e.g. BENCH2's un-computable prompt hash, malformed request); HOLD, no streak, no attempt consumed.
`BLINDING_HOLD_WITH_REASON` (Q2, **PUSHBACK**): no gate emits it and the yr-gates exit set is closed. Defined here as an exit-10 (HOLD-class) code from the T0 ingress boundary when input inspection finds the model-visible payload unsafe to forward and a reason code is attached. SIEVE is an external component (sibling repo), referenced by interface only. The harness's existing `blind_codes()`/`BLIND_CODE` filter model-facing feedback (unverified reading), so the name should be kept distinct from it in code. Only model-caused holds count toward the streak.

### 3.3 Pre-dispatch static triage (Q5, accepted with fixes)
```yaml
triage:     # thresholds are hypotheses until replay (R4)
  start_tier: max of matched rules      # precedence fix
  rules:
    single_file_local_and_verified: T2  # verified by import graph and scope atoms, else T3
    domain_count_ge_2: T3
    domain_count_ge_3_or_clean_room: T4
    default: T3
  gate_floor: M1 if irreversible        # renamed from 'T1'; irreversible also forces human gate on commit
  unparsable_or_unknown_field: HOLD
direct_skip: triage may start at T4. Dynamic escalation is stepwise only (T2->T3->T4); any other jump = HOLD.
```
Breaker open at dispatch: HOLD; never jump upward or downward on an infrastructure fault. If triage predicts escalation, pre-flight the planned tier before spending attempts below it.

### 3.4 Attempt budgets and streaks (Q4, **PUSHBACK**)
Shared 4 attempts with N=2 promotion cannot work for promoted paths: T3 A,A -> T4 gets 2; T3 A,B,B -> 1; any T2 path -> 0. BENCH3 passed in 3 attempts at n=1.
```yaml
budgets: {T2: 2, T3: 2, T4: 4, global_cap: 8, promotions_max: 2}   # Option B (recommended)
# T4 = 1 initial + 3 repairs, identical to harness G3. A task started at one tier still has 4 total at T4.
# Option C (T4=3, total 7) only if the Admiral accepts n=1 evidence for 3.
streak_key: (task, tier, reason_code, error_fingerprint)
N: 2 consecutive identical -> PROMOTE; different code/fingerprint resets streak, not budget
caps: each tier visited at most once; no demotion; promotions <= 2
single_counter: the router owns attempt counts; SAFE-026 stays a secondary cap check (it never denies in practice, math_bounds.rs:114 hides RETRY_CAP_EXCEEDED)
```
If the Admiral keeps "total 4" as stated in Q4, T4 reached by promotion is effectively a HOLD path, so triage-direct is the only way to get a full Battleship budget.

### 3.5 error_fingerprint (G5) **[PROPOSED]**
Deterministic, ordered, then SHA-256 of `"FP1\n" + reason_code + "\n" + (rule_id|NONE) + "\n" + body`:
```text
F1  decode UTF-8 (bad bytes -> U+FFFD); CRLF/CR -> LF
F2  strip ANSI escapes
F3  temp dirs (Windows ...\AppData\Local\Temp\x, /tmp/x, /var/folders/...) -> <TMPDIR>
F4  other absolute paths -> <ABS>/ + last 2 segments
F5  backslash -> slash
F6  locations  file.ext:12:3 -> file.ext:<L>; "line N" -> line <L>; "col N" -> col <C>   (repairs shift lines)
F7  ISO timestamps -> <TS>; bare hh:mm:ss -> <TIME>
F8  epochs (10 or 13 digits starting 15-19) -> <EPOCH>   (before F11)
F9  durations -> <DUR>
F10 UUID -> <UUID>
F11 0x... -> <ADDR>; hex runs >=12 -> <HEX>
F12 pid=N -> pid=<N>; attempt N/M -> attempt <N>/<N>
F13 collapse whitespace, trim, drop empty lines
F14 keep first 12 lines
```
Kept: reason code, rule id, compiler/SAFE codes (E0308), message numerics ("len is 3 but index is 5"), ports. Known limit: over-merging of errors differing only in stripped fields (accepted, logged). Worked example: `error[E0308] --> C:\...\Temp\yr-7f3a9c\work\src\lib.rs:42:9` and a rerun with a different temp dir and line 57 both normalize to `error[E0308] --> <TMPDIR>/work/src/lib.rs:<L>` (scout examples, not executed).

### 3.6 Provider errors and breakers (G5)
Per-endpoint breaker (model_id + provider): open on 3 consecutive hard errors or 3 consecutive timeouts or error rate >= 0.5 over 10 calls, or immediately on 401/402/403. Cooldown 300 s doubling to 3600 s. Half-open = one single-flight health ping, not a task attempt. 401/402/403: no auto-probe, operator clears.
```yaml
PROVIDER_ERROR:     # never consumes an attempt; pr_retry <= 3 per slot, provider cap 6 per task
  402|401|403: {breaker: open, outcome: HOLD}
  429|5xx|timeout: {retry_same_tier: backoff, after 3: HOLD}
  413: {outcome: PROMOTE if next tier larger-context and promotions<2 else HOLD}   # proposal
  400/malformed: HARNESS_FAULT -> HOLD
```
Rationale: matches how the ablation data already excludes HTTP 402/413 from valid denominators.

### 3.7 Total transition table
Evaluation: first match, top-down; any `(state, code)` without a row goes to `HOLD`. HOLD is sticky (no auto-resume, no retry, no fallback).
```yaml
DISPATCHED: {all: GATED}                       # record verdict+fingerprint, decrement left unless PROVIDER_ERROR
GATED:
  PASS: {irreversible false: ACCEPTED, irreversible true: HOLD(AWAIT_HITL_IRREVERSIBLE_TOKEN)}
  BUILD_FAILED | STATIC_AUDIT_FAILED | BLINDING_HOLD_WITH_REASON:
    - tier==T4 and (streak>=2 or left==0): HOLD(HOLD_BB_EXHAUSTED)
    - tier==T4: REPAIR
    - (streak>=2 or left==0) and (promos>=2 or next breaker!=closed): HOLD(PROMOTE_BLOCKED)
    - streak>=2 or left==0: PROMOTE
    - else: REPAIR
  BLOCKED_NO_RETRY | RETRY_CAP_EXCEEDED | HARNESS_FAULT: HOLD
  REPAIR_BUDGET_EXHAUSTED: {tier!=T4 and promos<2 and breaker closed: PROMOTE, else HOLD}
  PROVIDER_ERROR: see 3.6
  other: HOLD(UNKNOWN_CODE)
REPAIR | PROMOTE | ACCEPTED | HOLD: unexpected input -> HOLD(ROUTER_UNKNOWN_STATE)
```
(Derived from the scout's matrix; first-match order and the `left` accounting need the replay test in §6.)

### 3.8 HOLD resume authority (Q6, accepted with fixes)
CASE_DECISION: single approver token (existing HMAC scheme, key >=16 bytes, constant-time compare). IRREVERSIBLE_OPERATION: configurable two-person gate; the two tokens MUST come from distinct key ids (otherwise one operator mints both). Tokens bind `task, seq, diff_sha256`; a CASE_DECISION token is never valid for IRREVERSIBLE scope. A solo operator has no path through the two-person gate by design; if the Admiral wants one it must be an explicit, logged, time-delayed single approval.

## 4. T0 Ingress Layer (G2, G3) **[PROPOSED]**
Ordered; first failure stops; one-line output `T0 PASS steps=13` / `T0 FAIL <CODE> step=T0-NN`. Codes match `^[A-Z0-9_.:/-]{1,96}$`.
```yaml
T0-01 args_closed: unknown flag -> 12 ARG_INVALID
T0-02 root_admit: network/device/drive-relative/NT prefix/POSIX-absolute -> 13 ROOT_NETWORK_DEVICE_OR_DRIVE_RELATIVE      # adds G-3
T0-03 relative_name: traversal/alias/syntax (+ superscript COM/LPT, CONIN$/CONOUT$/CLOCK$, case-fold dups) -> 11 PATH_*         # adds G-4,G-5
T0-04 component_walk: symlink/reparse per component -> 13 PATH_LINK_OR_REPARSE
T0-05 regular_and_hardlink: Windows link count via handle info -> 11 NONREGULAR_OR_HARDLINK                                 # closes G-1
T0-06 size_cap -> 11 FILE_SIZE_LIMIT
T0-07 open_no_follow: post-open handle identity == pre-open -> 13 TOCTOU_IDENTITY_CHANGED                                  # closes G-2
T0-08 bounded_read: take(max+1), length matches -> 11 READ_CHANGED_OR_LIMIT
T0-09 receipt_digest (cf SAFE-054) -> 13 SECURITY_VIOLATION_TOCTOU
T0-10 binary_magic (polyglot) -> 13 POLYGLOT_HEADER
T0-11 utf8_strict -> 13 INVALID_UTF8
T0-12 control_chars -> 13 CONTROL_CHARACTER
T0-13 json_strict: unknown key 11 UNKNOWN_KEY; malformed 12 MALFORMED_JSON
T0-14 sieve_blinding: SIEVE verdict (external) unsafe -> 10 BLINDING_HOLD_WITH_REASON:<code>
T0-15 scope_atoms: SCOPE-001 on mutated set (file/module/grid atoms, prefix semantics for files) -> 11 MUTATION_OUT_OF_SCOPE
```
Scope (G2): `scopelock` is unreferenced by any rule today (only tests; scout). Interim, no unfreeze: router applies SAFE-069 prefix check. Target: SCOPE-001 in `yr-gates` (R3), with prefix semantics because exact matching (scopelock.rs:86) cannot express directory policies. Dispatch MUST carry non-empty `scope_atoms`; empty -> 11 EMPTY_ALLOWED_SCOPE.

## 5. Wire Format and Ledger
Packets from v0.1 §4 stand, with `error_fingerprint` and `budget {tier_left, global_left, promos}` added to verdict and dispatch. Ledger (G6):
- Redaction happens before hashing; stored bytes equal hashed bytes. Verified defect: `run_ablation.py` hashes the unredacted record (L591-592) and redacts the written line (L594), so a registered secret in any record breaks the chain on resume; non-ASCII/quote-bearing secrets may also survive in the file.
- Unified link: `sha256("YRCHAIN-V1|" + prev_lower + "|" + payload_sha256_lower)`, payload = sha256 of canonical JSON of the redacted record, genesis 64 zeros.
- Offline verifier `yrchain-verify --type {py-ablation-v0|rs-evidence-v0|unified-v1} --input PATH [--expect-head HEX64]`; exit 0 / 11 (broken link, hash mismatch, empty chain, head mismatch) / 12 (malformed); prints counts and head only.

## 6. Roadmap (ready-to-execute order)
```yaml
R1: ledger redact-before-hash + fsync + yrchain-verify + legacy modes      # no unfreeze; after active runs end
R2: single attempt counter in router; ADVISORY naming; (optional src: ATTEMPT_CAP_EXCEEDED, propagate inner code)
R3: SCOPE-001 (ripple: 122->123 in tests/README/matrix)                    # unfreeze needed
R4: mcaf-router crate: ingress, fingerprint, breakers, transition table; replay existing G3 logs offline to calibrate N and budgets
```
Calibration still open: all thresholds above are hypotheses; no 20B-30B or 1B routing data exists.

## 7. Open Questions for the Admiral
1. Q4: accept per-tier budgets 2/2/4 (cap 8) instead of shared 4, or keep shared 4 and accept that promotion cannot reach a full T4 budget?
2. Q2: accept BLINDING_HOLD_WITH_REASON as an exit-10 code from a T0 ingress step (SIEVE external), plus new HARNESS_FAULT?
3. Unfreeze `src/` for R2/R3, or keep both router-side for now?
4. Provider-error policy: no attempt consumed, 413 may promote. Accept?
5. Two-person IRREVERSIBLE gate: distinct key ids required; is a solo time-delayed override wanted at all?
