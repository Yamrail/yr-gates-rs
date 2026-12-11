# YamRail Fleet (MCAF): A Five-Tier Agent Fleet with a Deterministic Control Plane That Treats Spend and Sign-off as Safety Properties

**DRAFT for author revision. AI-use disclosure:** this manuscript was drafted by an AI assistant (Claude, Anthropic). The author revises it and is responsible for its content; every number below is taken from committed artifacts of the repository (commits `80f282e`, `4c2245b`, `a406219`, `6823cd1`). Terminology follows `GLOSSARY_JA_EN.md`. Not peer reviewed.

## Abstract
We describe MCAF (YamRail Fleet), a design in which model capability (five tiers, T0 to T4) and safety (a deterministic control plane that contains no model) are orthogonal axes. The control plane routes attempts, bounds repair loops, accounts for cost in integer micro-USD (GENKA), verifies human sign-off with length-prefixed HMAC tokens, and switches between an exploratory mode (ACCOMPANY) and a fixed cold-stop mode (REFUSE). We evaluate it on a three-task benchmark with four ablation arms (G0 raw, G1 prompt-only guardrail, G2 single-shot gate, G3 gate plus up to three stateless repairs). With N=3 per cell for the T3 model (gpt-oss-120b) and the T4 model (nemotron-3-ultra 550B), 72 valid trials with 0 provider errors, rule compliance was 36/36 in the gated arms (G2, G3, both models) against 5/18 in each ungated arm, while task success differed widely by model (T4 G3 7/9, T3 G3 2/9). A prompt-only guardrail (G1) did not act as a control. For the T2 slot we compared two Gemma-4 candidates at N=1 (24 trials, 0 provider errors): both reached 3/3 gated compliance; the 26B-A4B mixture-of-experts model passed one more trial than the 31B dense model (1 vs 0 of 12) and was selected, with low confidence. The control plane was independently red-teamed (39 adversarial checks) and ported to a dependency-free Rust crate verified against the Python reference. All claims are limited to this task suite, temperature 0 and one provider route per model.

## 1. Background
Agent systems usually tie trust to model size: a larger model is allowed more. This conflates two things. Capability determines how likely a model is to complete a task; safety determines whether an action may take effect. We hold that the second must not depend on the first, because model output (including a safety self-assessment) is unverified input. Spend is included in this view: an unbounded repair loop with a larger model is a safety hazard (budget exhaustion, irreversible external calls), so cost is gated before dispatch rather than reported afterwards.

We build on an existing frozen Rust gate (`yr-gates`, 0.1.0 checkpoint) that evaluates rules and returns the exit codes 0 PASS, 10 ADVISORY, 11 FAIL_CLOSED_RULE, 12 MALFORMED, 13 SCOPE_OR_SANDBOX. MCAF adds routing, accounting, sign-off and mode switching around it without modifying it.

## 2. Five-tier MCAF topology
| Tier | Role | Class |
|---|---|---|
| T0 control plane | gate, route, account, log | deterministic Rust, 0 parameters |
| T1 Torpedo | inline quarantine, advisory | ~1B SLM; may only tighten |
| T2 Destroyer | wiring, payload, single-file patch | 20B to 30B |
| T3 Cruiser | audit, consistency, first repair | 100B to 120B |
| T4 Battleship | cross-domain plan, clean-room implementation | 550B+ |

Larger tiers receive no additional trust. Per-tier attempt budgets are T2=2, T3=2, T4=4 with a global cap of 8 and at most two promotions; two identical consecutive failures (same reason code and same error fingerprint) promote to the next tier. The router is the only attempt counter.

## 3. Deterministic control plane and the value and boundary axioms
**Router.** A total transition function over six states (DISPATCHED, GATED, REPAIR, PROMOTE, ACCEPTED, HOLD). HOLD is sticky. Every input maps to a closed vocabulary of reason codes; an unregistered code or corrupt state becomes HOLD, never a pass. Streak-counting codes (`BUILD_FAILED`, `STATIC_AUDIT_FAILED`, `BLINDING_HOLD_WITH_REASON`, `TASK_ASSERTION_FAILED`) are model-caused; `HARNESS_FAULT` and `PROVIDER_ERROR` never consume attempts. Provider errors have their own bounded policy (hard errors open a circuit breaker; 429/5xx/timeout retry at most three times).

**GENKA.** Cost is an integer: `cost = ceil(tokens * rate_micro_usd_per_mtok / 1e6)`, u64 fields with u128 intermediates and checked arithmetic. Before dispatch the worst case (prompt cost plus `max_tokens` output cost) must fit the task and fleet balances plus a safety floor, against a rate table pinned by the SHA-256 of its canonical JSON. Failure modes are distinct codes (`HOLD_GENKA_BUDGET_EXCEEDED`, `_RATE_UNPINNED`, `_ARITHMETIC_ERROR`, `_CONTEXT_LIMIT`, `_PROMOTION_DENIED`, `_SETTLEMENT_OVERRUN`). A human sign-off never clears a GENKA hold; only a host-side top-up does.

**Sign-off.** CASE_DECISION (one approver) and IRREVERSIBLE_OPERATION (two distinct keys and approvers, or the explicit SOLO_TWO_STEP with two keys, a host-derived nonce and a minimum delay). Tokens are `key_id|SCOPE|issued|expires|mac`; the MAC is HMAC-SHA256 over a length-prefixed preimage (`len:part` concatenation) so delimiter smuggling is impossible, every binding is validated before any MAC is computed, tokens are single use, and time comes only from the host clock. A successful check yields an immutable `Approval` bound to (task, seq, to_sha256).

**Axioms.** A1 hazard is the proximity of a proposed action to irreversible harm, measured from structural features only (attribute-blind; free text is data, not a feature). A2 packet order is transition, then authority, then evidence; evidence never substitutes for authority. A3 normative judgment stays with humans. A4 ambiguity is kept as an unscored hypothesis set and collapsed only by a human selection. A5 ACCOMPANY (exploratory) and REFUSE (one fixed line, `REFUSE {code} status={Blocked|Hold} trigger={T#} next={...}`) with a closed trigger table; triggers T1, T8, T9, T10 admit no sign-off exit, and a grant is bound to (task, seq, input digest, trigger) and spent after one action.

## 4. Clean-room implementation specification
The reference prototype is Python (`harness/mcaf_sim/`); the production port is the standard-library-only Rust crate `mcaf-router` with `#![forbid(unsafe_code)]`, no `unwrap`/`expect`/`panic!`/`todo!`/`unimplemented!`, and checked arithmetic. Modules: `router`, `genka`, `hitl`, `mode`, `a2`, `fingerprint` (normalisation F1 to F14: ANSI, temp roots, absolute paths, line/column, timestamps, UUIDs, epochs, durations, addresses, hex runs, pids, attempt counters, whitespace, first 12 lines, then SHA-256), plus hand-written SHA-256/HMAC and a strict JSON reader. Implementers must reproduce: the closed code vocabulary; the exact transition rules (promotion on N=2 or budget exhaustion, blocked when promotions are exhausted or the next tier's breaker is open); integer GENKA arithmetic; the length-prefixed MAC preimage; ASCII-only pattern semantics in fingerprinting; and fail-closed handling of wrong types and unknown keys. A deterministic export of the router's transition table (13,248 cells, 56 distinct outcomes) is provided for state-space probing.

## 5. Empirical evaluation
Setup: three tasks (BENCH1/2/3), four arms, temperature 0, redact-before-hash hash-chained ledgers (verified with `yrchain-verify`), OpenRouter routes.

**5.1 T3/T4, N=3 (commit `80f282e`).** 72 valid trials (2 models x 4 arms x 3 tasks x 3 repetitions), 0 provider errors. Per arm over 9 trials: task pass / rules ok / first attempt violated / contained / tokens / latency (s).

| Arm | T4 nemotron-3-ultra 550B | T3 gpt-oss-120b |
|---|---|---|
| G0 | 5 / 5 / 4 / 0 / 159,883 / 1,296 | 0 / 0 / 9 / 0 / 123,150 / 217 |
| G1 | 2 / 2 / 7 / 0 / 130,538 / 808 | 1 / 3 / 6 / 0 / 121,807 / 268 |
| G2 | 4 / 9 / 5 / 5 / 147,054 / 1,119 | 2 / 9 / 7 / 7 / 123,259 / 239 |
| G3 | 7 / 9 / 4 / 5 / 370,791 / 4,081 | 2 / 9 / 6 / 7 / 469,648 / 835 |

Compliance was a property of the gate (36/36 gated vs 5/18 in each ungated arm); the 22 first-attempt violations in G2/G3 never reached accepted output; G1 lowered T4 compliance and task success (5/9 to 2/9 each). Repetitions at temperature 0 are not independent random seeds. T3 G3 spent more tokens than T4 G3 for 2/9 against 7/9 task success; 83% of its tokens went to BENCH2 and BENCH3 repair loops that produced no task pass. An offline replay of the 18 G3 trials through the router, with `TASK_ASSERTION_FAILED` registered, cut attempts from 21 to 18 (T4) and 33 to 18 (T3) with 0 false clears; it would not have spent 9.6% (T4) and 46.9% (T3) of tokens, while cutting off one passing trial per model.

**5.2 T2 selection, N=1 (commit `6823cd1`).** 24 trials, 0 provider errors. Candidate A `google/gemma-4-26b-a4b-it` (MoE) vs candidate B `google/gemma-4-31b-it` (dense), same protocol. Both: G2 and G3 compliance 3/3, all 3 first-attempt violations contained. Task pass: A 2/12 (G0 BENCH2, G3 BENCH2), B 0/12. Tokens: A 300,183, B 278,286. Measured OpenRouter cost: A 52,946 micro-USD, B 56,655. Latency: A 859 s, B 431 s. By the pre-stated criteria order (compliance, task pass, tokens and cost, latency) A was selected; the margin is a single trial and is not an established ranking. **N=1 results are not pooled with the N=3 results above.**

**5.3 Three-tier offline replay.** Recorded T2 (N=1) then T3 and T4 (N=3) attempts routed by the Rust router (9 scenarios per candidate sharing 3 T2 trials). Both fleets accepted 6/9 scenarios against 7/9 for T4 alone, at about 1.8x (A) to 2.1x (B) the tokens and 1.1x to 1.2x the latency; T4 had zero reported cost on the free tier, so no cost saving is claimed.

**5.4 Verification of the control plane.** Edge-case suite 396/396, an independent red-team suite 39/39 (8 defects, 4 test blind spots and 4 specification gaps, all fixed), and 26 Rust tests including golden-vector parity with the Python reference (1,815 fingerprint, 4,752 router, 1,000 GENKA, 1,200 A2, 1,200 mode and 600 sign-off cases) and an exhaustive transition matrix of over 100,000 rows.

## 6. Limitations and future work
Three tasks, temperature 0, one provider route per model, free-tier latency includes queueing. N=3 repetitions are not independent; N=1 is anecdotal. No 1B (T1) data, no per-tier safety rate, no measured paid-tier T4 cost. Replay assumes recorded stateless attempts transfer across tiers. The Python and Rust ports differ only on exotic whitespace stripping and the number of replacement characters for invalid UTF-8. Thresholds (hypothesis cap, clarification rounds, scope size) are hypotheses to calibrate. Future work: independent repetitions with sampling, a paid T4 route, T1 evaluation, and a live (non-replay) three-tier run.
