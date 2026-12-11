# SIEVE state-space audit report (MCAF router), P1..P6

Task MCAF-SIEVE-STATE-SPACE-AUDIT-FIX-AND-JXIV-SYNC-20261211-R001, base `db46ac6`. canonical_effect: NONE. Not pushed.

## Method
- **No SIEVE solver was usable.** The sibling "sieve" artifacts in the workspace are file linters and a preprint, not a state-space checker, so this audit uses a zero-dependency checker as the task allows: `harness/mcaf_sim/sieve_audit.py` (stdlib only) plus `mcaf-router/examples/sieve_explore.rs` (std only).
- **Export (v2)** `docs/mcaf/MCAF_TRANSITION_EXPORT_FOR_SIEVE.yaml`: 24,288 step cells (264 contexts x 92 event rows; v1 had 13,248 cells and no per-reason HOLD contexts, so HOLD stickiness was unverifiable), plus a resume table, a top-up table and a mode-exit table for the 13 triggers. 62 distinct outcomes; byte-identical across two generations.
- **Exhaustive concrete exploration** (`docs/mcaf/sieve_exploration_result.json`): breadth-first over every reachable router context from 9 start contexts (T2/T4 starts, irreversible and transition-bound variants, and a start with the successor tier's breaker already open), applying 85 event classes per state: 1,980,569 reachable states, 168,348,365 transitions explored. The event classes cover every registered code, provider kinds, re-dispatch, five resume authorisations and top-ups. Results: `docs/mcaf/sieve_audit_result.json`.

## Scorecard (final state, after fixes)
| Property | Result | Evidence |
|---|---|---|
| P1 totality, closed vocabulary | 0 violations | every export cell is a defined `STATE@tier` or `HOLD:<registered reason>`; all 1,980,569 reachable contexts valid; every HOLD carries a registered reason |
| P2 NO_EXIT absorption | 0 violations | T1/T8/T9/T10 accept 0 grants of any trigger/kind/authorisation (mode table); every `MODE_*` hold is absorbing in the router; every accepted grant elsewhere is for the active trigger only |
| P3 HOLD stickiness | 0 violations | all HOLD contexts keep their reason under every event; only `AWAIT_HITL_IRREVERSIBLE` exits (matching Approval if bound; host-attested literal True if unbound); only GENKA holds exit, by host top-up (never by sign-off), at most 3 times |
| P4 no demotion / no loop | 0 violations | tier never decreases, promotions <= 2, global budget never grows; the reachable graph is acyclic apart from sticky HOLD self-loops; longest path 46 transitions; 0 non-HOLD self-loops |
| P5 irreversible dominance | 0 violations, 1 documented exception | no path reaches ACCEPTED for an irreversible transition except through `AWAIT_HITL_IRREVERSIBLE`; with a `to_sha256` binding only an Approval for exactly (task, seq, to_sha256) releases it. **Exception:** on an unbound irreversible context a literal host-attested `True` releases it (15,613 such edges). `test_redteam_adversarial.py` pins this behaviour, which I may not change, so it is reported, not fixed. The mode machine has the same legacy path for unbound grants |
| P6 reachability / deadlock | 0 violations | all 6 states reachable; 0 non-terminal sinks; every hold reason reachable except 7 names that are verdict inputs and never hold reasons (`BUILD_FAILED`, `STATIC_AUDIT_FAILED`, `BLINDING_HOLD_WITH_REASON`, `TASK_ASSERTION_FAILED`, `PASS`, `PROVIDER_ERROR`, `REPAIR_BUDGET_EXHAUSTED`) |

## Findings and fixes
1. **P1 (corrupt-context hole, fixed).** `step` returned a `HOLD` context unchanged even when it carried no or an unregistered reason, so a HOLD with an empty reason was a legal output for a malformed input. Now normalised to `ROUTER_UNKNOWN_STATE` (Rust and Python). Regression: Rust `sieve_p1_hold_always_carries_a_registered_reason`, Python EC-01.
2. **P4 (unbounded host loop, fixed).** From code analysis (not machine-demonstrated before the fix): `HOLD(GENKA) -> topup_clear -> DISPATCHED -> GATED -> HOLD(GENKA)` could repeat indefinitely without consuming any router budget. `topup_clear` now counts re-entries and refuses after `TOPUP_MAX = 3`. Regression: Rust `sieve_p4_topups_are_bounded`, Python EC-01.
3. **Export hole (fixed).** v1 built HOLD contexts without a reason, so P3 could not be checked per reason. v2 exports one HOLD context per registered reason plus resume, top-up and mode-exit tables.
4. **P6 note (classification, no code change).** `PROMOTE_BLOCKED` is reachable only when the host supplies a context whose successor-tier breaker is already open (breakers open only for the current tier otherwise). The exploration includes such a start and reaches it.
5. **Audit-tool bugs found and fixed while building the checker (not router defects):** an exploration check that flagged an already-accepted context, and an expectation that a verified Approval releases an unbound context (only the literal `True` does, by design).

Fix count: 2 router defects, 1 export defect, 0 open violations, 1 documented P5 exception. Test deltas: edge-case suite 396 -> 398, Rust tests 26 -> 28, red-team 39/39 unchanged.

## Limits
- The exploration uses a fixed start set and event classes (provider kinds 5xx/timeout/401/403 and 429/402 are collapsed because the code treats them identically); it proves the properties for that set, not for contexts whose counters are set to arbitrary values by a caller.
- P5/P3 for unbound contexts rest on host attestation of a boolean, which this audit cannot verify.
- Free-text, token cryptography and the verifier are outside the graph; they are covered by the parity and red-team suites, not by this audit.
