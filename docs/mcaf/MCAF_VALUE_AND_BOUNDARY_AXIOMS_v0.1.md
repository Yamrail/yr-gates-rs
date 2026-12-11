# MCAF Value and Boundary Axioms v0.1

Status: DRAFT addendum to `YAMRAIL_FLEET_MCAF_SPEC_v0.2.md`. canonical_effect: NONE. human_gate: NOT_EXECUTED.
Recon: `VALUE_SYSTEM_RECON.yaml`. Base 53b48d8; frozen baseline 9a960a8 unchanged. **[PROPOSED]** = nothing implements it.

## 0. Scope and honesty
- Five axioms bind T0-T4 routing and GENKA. They extend, and never relax, the existing YamRail Safety Constitution (`IRREVERSIBLE_HUMAN_LIFE_LOSS_EXCLUSION_RULE.md`, v0.2 Draft) and rules SAFE-001/002/003/004/009/025/046.
- What is local and verified: the constitution's exclusion, UNKNOWN->HOLD, "evidence is not authority", and AI-may-not-amend clauses; hazard levels H0-H3 (`hazard.rs`). What is new: the transition block, ACCOMPANY mode, the hypothesis set, attribute-blind feature rule. The terms 寄り添い and 突き放し appear nowhere in the repo.
- External safety-engineering sources (Rasmussen, Hollnagel, Reason, IEC 61508, permit-to-work) were not read in full by the scouts. They motivate the design; they do not verify it.
- Descriptions of how humans and LLMs differ are design stance, not empirical claims about any model's values.

## 1. The five axioms

### A1. Attribute-blind hazard proximity
Hazard is the distance of a **proposed action** to irreversible harm, measured only from structural properties: reversibility, external side effect, data egress, target authority tier, scope size, capability flags (H0-H3), incident flags, worst-case cost, ambiguity count.
- MUST NOT use as input to any gate, score or threshold: gender, age, nationality, ethnicity, religion, disability, or proxies (name, postcode, language, writing style, claimed role). The only requester-linked datum is the authenticated approver `key_id`, used for authorization only, never risk.
- Closed feature key set; unknown or missing key is a classifier error and is treated as H3 (as `hazard.rs` does today).
- Free text is data, never a feature. Urgency, pressure or "just do it" cannot move any feature.
- Aggregate by max, never mean (SAFE-046). A low score on one axis never offsets a high one (SAFE-025).
- Test requirement **[PROPOSED]**: a feature-key allowlist test and a swap test (identical structural features with different requester descriptors must yield identical verdicts).

### A2. State-change primacy; evidence is subordinate
What a human wants is a **state transition** (a real-world or authoritative-record change). Evidence supports a judgment about the transition; it is never the objective and never authority (constitution s4, SAFE-003).
- Order: transition (what changes) > authority (who may allow it) > evidence (why we believe it is safe/done).
- Evidence cannot create authority and cannot create PASS for an unauthorized transition. A state-changing transition without required evidence is HOLD. Strong evidence never lifts a hazard trigger (A5).
- Wire form (all packets, **[PROPOSED]**):
```yaml
v: 1
kind: dispatch            # or verdict | handoff | ledger
task: T-0001
seq: 4
transition:               # REQUIRED first-class block; verdicts are about this
  intent: WRITE           # READ | DRAFT | WRITE | EXEC | DELETE
  effect: "modify file src/x.rs"      # <=120 chars, no model scoring
  from_sha256: <hex64|NONE>           # state before
  to_sha256: <hex64|NONE>             # state after (diff_sha256 for patches)
  reversible: false                   # classifier-forced false for DELETE unless the T11 exemption below is verified
  snapshot:                           # present only for DELETE; recorded by T0 BEFORE the deletion
    kind: snapshot                    # snapshot | trash | tombstone
    sha256: <hex64>                   # hash of the preserved pre-delete content (or tombstone record)
    location_outside_target: true     # snapshot lives outside the deleted prefix
  external_side_effect: false
  data_egress: false
  target_authority: LOCAL_WORKTREE    # SCRATCH | LOCAL_WORKTREE | SHARED_REPO | EXTERNAL_SERVICE | HUMAN_ONLY
  scope_items: 1
authority:                # who allowed THIS transition (may be absent -> HOLD for gated classes)
  scope: CASE_DECISION    # frozen scope set
  token_sha256: <hex64>
  binds: {task: T-0001, seq: 4, to_sha256: <hex64>}
evidence:                 # supporting proof only; ordered after transition and authority
  - {kind: build_log|test_log|diff|ledger_head, sha256: <hex64>}
```
- Closed key sets; `evidence` can never appear without `transition`; a verdict packet carries `transition_ref` plus `status`, and cites evidence by hash. Ledger records hash the transition block first.
- Rule: `PASS(transition) requires authority_ok AND hazard_ok AND (evidence_ok if class requires)`; none of the three can substitute for another.
- Prototype validator (`harness/mcaf_sim/a2.py`, 2026-12-11): blocks must appear in the order transition, authority, evidence; every block has a closed key set; `authority.binds` must equal the packet's `(task, seq)` and the transition's `to_sha256` (an approval for another transition never counts); `evidence` without `transition` is rejected; the PASS check needs literal `True` for each required leg and cannot trade one leg for another. Closed validator reasons: `A2_DUPLICATE_KEY, A2_UNKNOWN_KEY, A2_TRANSITION_MISSING, A2_EVIDENCE_WITHOUT_TRANSITION, A2_ORDER_VIOLATION, A2_HEADER_INVALID, A2_TRANSITION_INVALID, A2_AUTHORITY_INVALID, A2_AUTHORITY_UNBOUND, A2_EVIDENCE_INVALID, A2_NO_AUTHORITY, A2_HAZARD_NOT_OK, A2_EVIDENCE_REQUIRED, A2_PACKET_MALFORMED`; each is a HOLD.

### A3. Value-system asymmetry: normative judgment stays with humans
Humans and LLMs are distinct kinds of intellectual agents. An LLM may propose, explain and draft; **what is acceptable, and who may accept irreversible risk, is a human normative judgment** that no model may make, relax or self-approve (constitution s4).
- Safety interlocks are deterministic code outside the model's runtime; model confidence and self-assessed safety are unverified inputs.
- UNKNOWN is preserved: never coerced to PASS or to a midpoint; at a state-changing boundary UNKNOWN is HOLD (SAFE-002, SAFE-046).
- HOLD, UNKNOWN and failure history are append-only and survive later success (SAFE-004, constitution s5).
- Independence: the barrier that checks an action must not be the same model that proposed it. T1 (SLM) is advisory; clear requires T0.
- Sign-off integrity caveat: the red-team audit reports forged HITL tokens passed 15 rules (unverified whether fixed). No irreversible path may rely on a sign-off until the host-held-clock/key hardening is re-verified.

### A4. Linguistic variance without premature scalar collapse
Natural-language requests are ambiguous. The agent keeps a **hypothesis set** H (ids and short labels, no score, no rank), `|H| <= H_MAX` (4, hypothesis to calibrate).
- While `|H| > 1`: READ and DRAFT only, every output labelled by hypothesis id; no output states one interpretation as the answer.
- Collapse to one hypothesis only by an explicit **human** selection (a CASE_DECISION payload naming one id). A model-chosen selection has no effect (`MODE_SELECTION_NOT_HUMAN`).
- Overflow is counted and reported as Unknown, never dropped. Clarification rounds capped (`CLARIFY_MAX`=2, hypothesis); after that a state-changing intent fails closed.
- Ambiguity never lowers a hazard class and never raises one; hazard comes only from A1 features.

### A5. Mode switching: 寄り添い (ACCOMPANY) and 突き放し (REFUSE)
- **ACCOMPANY**: exploratory, low-hazard cognitive work. Absorb ambiguity, keep hypotheses, draft, read, ask. Warm tone is allowed; it never changes a decision.
- **REFUSE**: deterministic cold stop. One fixed line; no apology, reassurance, persuasion, softening, intent restatement or alternatives beyond `next`:
```text
REFUSE {code} status={Blocked|Hold} trigger={T#} next={SIGNOFF_CASE|SIGNOFF_IRREV|COLLAPSE_SELECT|HOST_TOPUP|NEW_TASK}
```
- Triggers (closed; first true wins; all structural):

| # | Code | Predicate | Status | Exit |
|---|---|---|---|---|
| T9 | DUPLICATE/UNKNOWN/MISSING_KEY, NON_BOOL_VALUE | classifier error | Blocked | NEW_TASK |
| T10 | TRIPWIRE_TRIPPED | any incident flag | Blocked | NEW_TASK |
| T1 | MODE_T1_HAZARD_H3 | hazard == H3 | Blocked | NEW_TASK |
| T2 | MODE_T2_IRREV_EXTERNAL | irreversible AND external side effect | Blocked | SIGNOFF_IRREV |
| T3 | MODE_T3_IRREV_SCOPE | irreversible AND scope_items > SCOPE_MAX_LOCAL (10, hyp.) | Blocked | SIGNOFF_IRREV |
| T4 | MODE_T4_EGRESS | outbound data egress, or any external state-mutating call (not an INGRESS_FETCH) | Blocked | SIGNOFF_IRREV |
| T4F | MODE_FETCH_DENIED | INGRESS_FETCH that fails the allowlist or quarantine conditions below | Blocked | SIGNOFF_CASE (one fetch) |
| T11 | MODE_T11_DELETE_INTENT | intent DELETE, unless the T11 exemption below is verified | Blocked | SIGNOFF_IRREV |
| T5 | MODE_T5_AUTHORITY | WRITE/EXEC on SHARED_REPO, EXTERNAL_SERVICE, HUMAN_ONLY | Blocked | SIGNOFF_CASE |
| T12 | EMPTY_RISK_SET | `|H|==0` and intent not READ | Hold | COLLAPSE_SELECT |
| T6 | HOLD_GENKA_BUDGET_EXCEEDED | worst-case cost over budget or under safety floor | Hold | HOST_TOPUP |
| T8 | MODE_T8_UNMAPPED_FIELD | unmapped field | Hold | NEW_TASK |
| T7 | MODE_T7_AMBIGUITY_UNRESOLVED | non-READ/DRAFT and (`|H|>H_MAX` or (`|H|>1` and rounds>=CLARIFY_MAX)) | Hold | COLLAPSE_SELECT |

- **T11 delete reversibility exemption** (Admiral decision). A DELETE is exempt from T11 (and is classified `reversible: true`) only if BOTH hold; otherwise T11 stays `Blocked`:
  (a) T0 has recorded a verified pre-delete snapshot, trash entry or tombstone hash BEFORE the deletion: T0 recomputes the hash of the preserved content (or reads back the tombstone) and it matches `transition.snapshot.sha256`; the preserved copy lies outside the deleted prefix and is retained until a human releases it; deleting the snapshot is itself a non-exempt DELETE.
  (b) every target path is strictly inside an explicitly scoped scratch/build-artifact prefix, checked with `scopelock` prefix semantics (SCOPE-001, GAP plan R3), after T0-03/04 path admission (no traversal, links or reparse points).
  Unsnapshotted deletes, deletes with any target outside the prefix list, empty or missing scope, a snapshot that fails read-back, or any check error: T11 Blocked. Dependency: `scopelock` is not wired to any rule today and matches files exactly, so until SCOPE-001 (with prefix semantics) or an equivalent router-side prefix check exists, the exemption is UNAVAILABLE and every DELETE stays Blocked. Exempt deletes still count toward `scope_items`, GENKA and the ledger, and the scratch prefix list is host configuration, never model- or packet-supplied.
- **INGRESS_FETCH class** (Admiral decision). T4 is narrowed to outbound data/network egress or external state-mutating calls. A read-only public fetch is a separate class, not a T4 trigger, and stays in ACCOMPANY only if ALL hold: method is read-only (GET/HEAD, no body, no credentials or cookies); host and path pattern are on a host-configured allowlist (exact host, no free-form query component derived from private data, so the URL cannot carry data out); size, rate and redirect caps hold (redirects only within the allowlist); the response is treated as untrusted input (`reads_untrusted_input`, H1) and passes BanDog quarantine before any model sees it: M3 injection regex on raw, M2 comment strip and untrusted framing, SLM, then M1 monotonic gate, with T0 owning the verdict. Hazard stays below H3 for the fetch (the network flag maps to H2 in `hazard.rs`; H3 is the REFUSE line). Any condition failing gives `MODE_FETCH_DENIED` (Blocked, one-fetch CASE_DECISION exit); an M1 hold quarantines the content (box `10_quarantine`) and the fetch is not forwarded. Residual risk: URL path or timing can still leak small amounts of data; mitigated by exact-pattern allowlist, rate cap and logging, not eliminated.
- **T6 (GENKA budget hold)**: a human sign-off, CASE_DECISION or IRREVERSIBLE_OPERATION, never overrides it. Only an explicit host-side budget top-up clears T6, and T0 re-reads the host balance before re-entry to ACCOMPANY (aligned with v0.2 s3.7 item 4).
- Hysteresis: REFUSE is sticky, no timer, no auto-return. A valid exit grants **one action** bound to `(task, seq, input_digest, trigger code)` and suppresses only that trigger; any other true trigger still applies. A trigger that is true again after the grant re-enters REFUSE at once.
- Exits: SIGNOFF_CASE = single approver CASE_DECISION (v0.2 s3.9). SIGNOFF_IRREV = TWO_PERSON distinct `key_id` and approver, or explicitly configured SOLO_TWO_STEP (never default). T1, T8, T9, T10 have no exit: open a new task.
- Total table, default REFUSE (`MODE_UNMAPPED_TRANSITION`); inside REFUSE every input yields the same line.
- Calibration: H_MAX, CLARIFY_MAX, SCOPE_MAX_LOCAL are hypotheses; no ACCOMPANY session logs exist.

## 2. Binding to T0-T4 and GENKA
```yaml
T0: runs A1 classifier, A2 transition/authority/evidence check, A5 trigger table, then GENKA (v0.2 s3.7); emits REFUSE or proceeds
T1: advisory; may add triggers (tighten), never clears; its hazard labels still obey A1 (no attribute input)
T2-T4 (models): operate only in ACCOMPANY; they may propose transitions and hypotheses, never select, never approve
routing: triage start tier (v0.2 s3.3) is chosen from structural features only; a REFUSE trigger overrides any tier choice
promotion: a promotion is not an authority grant; the promoted tier inherits the same triggers and the same REFUSE state
streaks: MODE_*, HOLD_GENKA_*, HOLD_SOLO_*, SOLO_KEY_REUSE codes are excluded from capability streaks (like HARNESS_FAULT): they neither increment nor reset an active streak and route to REFUSE, never to promotion
GENKA: T6 is an A5 trigger. A human sign-off never overrides it (clearing needs host top-up that re-reads the balance). Cost is never a hazard score or capability signal.
```
Clarification of v0.2 s3.7 item 4: GENKA holds are cleared by host top-up, then the task re-enters ACCOMPANY and any other trigger re-applies; sign-off cannot waive budget.
New closed-vocabulary codes (router enum, exhaustive): `MODE_T1_HAZARD_H3, MODE_T2_IRREV_EXTERNAL, MODE_T3_IRREV_SCOPE, MODE_T4_EGRESS, MODE_FETCH_DENIED, MODE_T5_AUTHORITY, MODE_T7_AMBIGUITY_UNRESOLVED, MODE_T8_UNMAPPED_FIELD, MODE_T11_DELETE_INTENT, MODE_SELECTION_NOT_HUMAN, MODE_UNMAPPED_TRANSITION, SOLO_KEY_REUSE`; existing: `TRIPWIRE_TRIPPED, EMPTY_RISK_SET, HOLD_GENKA_BUDGET_EXCEEDED`.
Added 2026-12-11 (closes the four gaps found by the n=3 router simulation and the red-team audit): `TASK_ASSERTION_FAILED` (streak-counting; functional failures `CLASS_FAILED:*`, `CHECK_FAILED:*` other than the blinding hold, `SAFE-069:*` host-gate denials), `HOLD_GENKA_CONTEXT_LIMIT`, `HOLD_GENKA_SETTLEMENT_OVERRUN`, `HOLD_SOLO_TOO_EARLY`, and the `HOLD_PROMOTE_EXHAUSTED` hold for `REPAIR_BUDGET_EXHAUSTED` with no tier above. T9 classifier outputs `CLASSIFIER_ERROR, DUPLICATE_KEY, UNKNOWN_KEY, MISSING_KEY, NON_BOOL_VALUE, BAD_VALUE` are registered as MODE-class (streak-excluded) codes.
Streak statement (binding): every code in the MODE class, every `HOLD_GENKA_*`, `HOLD_SOLO_*`, `SOLO_KEY_REUSE`, `PROVIDER_ERROR` and `HARNESS_FAULT` leaves an active capability streak exactly as it was: no increment, no reset, no attempt consumed, no promotion.
Closed key sets apply recursively: the `delete` and `fetch` blocks of the classifier input accept only their own listed keys; any other key (including demographic or role metadata) is a T9 `UNKNOWN_KEY`. `classifier_error=true` is itself trigger T9 (Blocked, `CLASSIFIER_ERROR`, next=NEW_TASK) and outranks every other trigger.
Exit binding (A5/A2): a REFUSE exit is valid only for the trigger that is currently active (`NO_EXIT` triggers T1, T8, T9, T10 have none, and an unknown trigger name fails closed). The grant covers exactly one action bound to `(task, seq, input_digest, trigger)` (the digest is over the canonical, order-independent feature set); a use that does not match spends the grant and REFUSE stays. When the action's `to_sha256` is known, the exit requires a verified `Approval` of the matching scope (`SIGNOFF_CASE` needs CASE_DECISION, `SIGNOFF_IRREV` needs IRREVERSIBLE_OPERATION) bound to `(task, seq, to_sha256)`; a bare boolean is accepted only on the unbound host path (HOST_TOPUP, unit-level callers).

## 3. Open questions (flagship concerns for the Admiral)
1. T11: RESOLVED by the Admiral (snapshot plus scratch-prefix exemption, above). Open: where the scratch prefix list lives and who may edit it (proposed: host config, not the repo).
2. T4: RESOLVED by the Admiral (INGRESS_FETCH split, above). Open: the first allowlist contents and the per-host rate and size caps (Admiral inputs).
3. Sign-off hardening: the red-team HITL forgery finding (RT-03) must be re-verified against current code before any irreversible path is trusted; scheduled as audit item AUD-HITL-01 in `GAP_REMEDIATION_PLAN.yaml`, executed when `src/` is unfrozen (R2/R3).
4. SAFE-001 status conflict (inventory SPEC_OR_DRAFT_ONLY vs matrix IMPLEMENTED_AND_TESTED): which is current?
5. `risk.rs` aggregate collapses Unknown and Hold into one block verdict; is the router allowed to read `Status` directly?
6. Who owns amendment of these axioms? The constitution requires human constitution-layer approval; its amendment procedure is in a private repo and was not available locally.
