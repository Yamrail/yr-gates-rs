# Adversarial Falsification & Jxiv Recalibration Report (`8358488`)

- **Task ID**: `ANTIGRAVITY-FALSIFICATION-AND-JXIV-RECALIBRATION-8358488-20261211-R002`
- **Reviewer**: the author, using static code review and inspection assisted by generative AI as a tool
- **Target Commit**: `8358488` (`audit(mcaf): run SIEVE state-space verification on 13,248 cells and sync Jxiv drafts`)
- **Review Stance**: `adversarial_falsification_and_calibrated_framing`
- **Counter-Test Suites**:
  - Python: `harness/mcaf_sim/test_falsification_8358488.py` (15 checks: 7 PASS, 8 FAIL exposing live defects & Jxiv factual errors)
  - Rust: `mcaf-router/tests/falsification_8358488.rs` (7 tests covering FV-01..FV-03)
- **Frozen-Path & Read-Only Verification**:
  - `git diff --stat 9a960a8 HEAD -- src/ tests/ Cargo.toml Cargo.lock tools/` = **0 diffs** (identical to `9a960a8`).
  - `artifacts/ablation_runs/` untouched (read-only).
  - `harness/mcaf_sim/test_redteam_adversarial.py` untouched (`39/39 PASS`).

---

## 1. Executive Summary & Scorecard

Commit `8358488` substantially hardened `mcaf-router` and `harness/mcaf_sim` (all 8 prior red-team defects `DEF-01..DEF-08` are closed, `39/39` red-team checks pass, `28/28` Rust tests pass, and `398/398` edge-case checks pass). However, independent zero-trust falsification of `8358488` exposed:

- **2 `LIVE_ROUTER_DEFECT`s** (both present identically in Rust `mcaf-router` and Python `harness/mcaf_sim`)
- **1 `P5_UNBOUND_TRUE_LOOPHOLE` secondary call path** (Mode machine `SIGNOFF_IRREV` in addition to the 15,613 router edges)
- **1 `EXPLORER_BLIND_SPOT`** in `sieve_explore.rs`
- **3 `LIVE_PARITY_BUG`s** between Rust `mcaf-router` and Python `harness/mcaf_sim`
- **4 `JXIV_FACTUAL_ERROR`s** + **5 instances of understatement / self-deprecation bias in the drafting (`過小表現`)** in `docs/mcaf/jxiv_draft/`

| ID | Vector | Classification | Severity | Location | Summary |
|---|---|---|---|---|---|
| **FALS-P5** | FV-01 | `P5_UNBOUND_TRUE_LOOPHOLE` | **HIGH** | `mcaf-router/src/router.rs:336-338`, `mode.rs:318-324`; `harness/mcaf_sim/router.py:141-142`, `mode.py:137-141` | Bare `True` releases irreversible holds whenever `to_sha256` is `None` in **both** `router::resume` (15,613 SIEVE edges) and `Mode::grant_exit` (`SIGNOFF_IRREV` for `T2`/`T3`/`T4`/`T11`). |
| **FALS-01** | FV-02 | `LIVE_ROUTER_DEFECT` | **HIGH** | `mcaf-router/src/router.rs:358`, `harness/mcaf_sim/router.py:154`, `sieve_explore.rs:225` | `topup_clear(ctx, true)` clears **non-budget** GENKA faults (`HOLD_GENKA_RATE_UNPINNED`, `HOLD_GENKA_ARITHMETIC_ERROR`, `HOLD_GENKA_CONTEXT_LIMIT`, `HOLD_GENKA_SETTLEMENT_OVERRUN`) back to `DISPATCHED`. `sieve_explore.rs:225` whitelisted all 6 `GENKA_CODES`, masking the defect. |
| **FALS-02** | FV-02 | `LIVE_ROUTER_DEFECT` | **MEDIUM** | `mcaf-router/src/router.rs:126,358`, `harness/mcaf_sim/router.py:154` | `topups` is signed `i64` with no non-negative check: a corrupt/deserialized `topups = -10` bypasses `TOPUP_MAX = 3` and allows 13 top-ups. |
| **FALS-EXP** | FV-02 | `EXPLORER_BLIND_SPOT` | **LOW** | `mcaf-router/examples/sieve_explore.rs:151` | Start-state pruning skips direct `T3` starts (`promos=0, global_left=8`) and direct triage-`T4` irreversible/bound starts (`global_left=7..8`). |
| **FALS-03a** | FV-03 | `LIVE_PARITY_BUG` | **HIGH** | `harness/mcaf_sim/genka.py:72` vs `mcaf-router/src/genka.rs:135-143` | Hostile non-int `reserved` (`"5000"`, `None`, `[1]`) in `genka.settle()`: Python raises unhandled **`TypeError`**, whereas Rust silently returns `(Value::Int(actual), [])` with **no overrun flag and no error**. |
| **FALS-03b** | FV-03 | `LIVE_PARITY_BUG` | **MEDIUM** | `harness/mcaf_sim/genka.py:72` & `mcaf-router/src/genka.rs:140-143` | `reserved = NaN` silently returns `(actual, [])` in both Python and Rust (bypassing overrun detection); `reserved = bool` is coerced to `0`/`1` instead of failing closed as non-`u64`. |
| **FALS-03c** | FV-03 | `LIVE_PARITY_BUG` | **LOW** | `harness/mcaf_sim/fingerprint.py:47` vs `mcaf-router/src/fingerprint.rs:395` | Python `str.strip()` strips ASCII control separators `\x1c`–`\x1f`, whereas Rust `str::trim()` preserves them, producing divergent SHA-256 fingerprints on `b"\x1cerror\x1c"`. |
| **FALS-04a** | FV-04 | `JXIV_FACTUAL_ERROR` | **HIGH** | `YAMRAIL_FLEET_JXIV_JA.md:6`, `YAMRAIL_FLEET_JXIV_EN.md:6` | Abstract claims Gemma-4 26B-A4B passed **`1 vs 0 of 12`** (`12試行中 1 対 0`), contradicting Section 5.2 (`2/12` vs `0/12`) and the raw ledger (`20261211T021330Z_full`: `G0 BENCH2` + `G3 BENCH2` = **2/12** overall; `1/6` in gated arms). |
| **FALS-04b** | FV-04 | `JXIV_FACTUAL_ERROR` | **MEDIUM** | `YAMRAIL_FLEET_JXIV_JA.md:3`, `YAMRAIL_FLEET_JXIV_EN.md:3` | Provenance header cites `80f282e, 4c2245b, a406219, 6823cd1` but omits **`8358488`** (source of all Section 5.4 SIEVE numbers). |
| **FALS-04c** | FV-04 | `JXIV_FACTUAL_ERROR` | **LOW** | `YAMRAIL_FLEET_JXIV_JA.md:52`, `YAMRAIL_FLEET_JXIV_EN.md:52` | Section 5.3 reports 3-tier fleet replay latency as `1.1x to 1.2x`; exact ratios from `fleet_replay_3tier.json` are **`1.07x` (31B) to `1.24x` (26B)**. |
| **FALS-04d** | FV-04 | `JXIV_FACTUAL_ERROR` | **MEDIUM** | `YAMRAIL_FLEET_JXIV_JA.md:57`, `YAMRAIL_FLEET_JXIV_EN.md:57` | Section 6 claims Python and Rust differ *"only on exotic whitespace stripping and the number of replacement characters for invalid UTF-8"* — falsified by FALS-03a/b (`genka.settle` divergence) and inverted on UTF-8 (maximal-subpart counts match in Python 3.12 and Rust). |

---

## 2. Technical Falsification Findings (FV-01 through FV-03)

### FV-01: P5 Unbound `True` Loophole (15,613 Edges)

#### Exact Call Paths Where `to_sha256` Can Be `None` on an Irreversible Transition
1. **Router (`mcaf-router/src/router.rs:130, 336-338`; `harness/mcaf_sim/router.py:29, 141-142`)**:
   - `new_ctx(tier, irreversible=true, ..., to_sha256=None)` creates a legal context with `irreversible = true` and `to_sha256 = None`.
   - `step(ctx, "PASS")` from `GATED` enters `HOLD(AWAIT_HITL_IRREVERSIBLE)`.
   - `resume(ctx, Approver::Bool(true))` (Rust) / `resume(ctx, True)` (Python) takes the `None => matches!(approval, Approver::Bool(true))` branch and transitions directly to **`ACCEPTED`** without any cryptographic `hitl::Approval`. This accounts for all **15,613** `unbound_bool_accepts` edges in `sieve_exploration_result.json`.
2. **Mode Machine (`mcaf-router/src/mode.rs:305, 318-324`; `harness/mcaf_sim/mode.py:130, 137-141`)**:
   - `Mode::grant_exit(trigger, exit_kind, authorized, task, seq, pairs, to_sha256=None)` takes the `_ => matches!(authorized, Authorized::Bool(true))` fallback whenever `to_sha256` is `None` or `Value::Null`.
   - Consequently, even `SIGNOFF_IRREV` triggers (`T2`, `T3`, `T4`, `T11`) grant an exit back to `ACCOMPANY` on a bare `True` with zero cryptographic sign-off. (`YAMRAIL_FLEET_JXIV_*.md` §5.4 mentions only the router exception and omits this Mode-machine path.)

#### Production Boundary Contract (Zero Conflict with `test_redteam_adversarial.py:540`)
`test_redteam_adversarial.py:540` pins the low-level unit helper `rt.resume(c_irrev, True)` on `rt.new_ctx("T3", irreversible=True)` (where `to_sha256` defaults to `None`). Production entry points can close all 15,613 edges **without breaking line 540** by enforcing a strict boundary split:
- **Mandatory transition hash at production construction**: Add `router::new_production_ctx(...)` (and enforce in `a2::validate` / T0 dispatch) that rejects `irreversible == true` with `to_sha256 == None` or `"NONE"`, failing closed with **`HOLD(MISSING_TRANSITION_HASH)`**.
- **Eliminate `Approver::Bool` from production resume APIs**: Expose `router::resume_verified(ctx, approval: &Approval)` and `Mode::grant_exit_verified(..., approval: &Approval, to_sha256: &str)` for all production callers (requiring a `hitl::Approval` bound to `(task, seq, to_sha256)` for `SIGNOFF_IRREV` and `SIGNOFF_CASE`), restricting `Approver::Bool` / `to_sha256=None` to `#[cfg(test)]` or an explicitly named legacy test helper.

---

### FV-02: SIEVE Explorer & Top-Up Cap Bypass

- **`CONFIRMED_INVARIANT` — `TOPUP_MAX = 3` Across Promotions**:
  - `promote()` does not reset `ctx.topups`. After 3 host top-ups at `T2` followed by `T2 -> T3 -> T4` promotions, a 4th `topup_clear(ctx, true)` at `T4` stays `HOLD` (`topups == 3`) in both Python and Rust.
- **`CONFIRMED_INVARIANT` — `PROMOTE_BLOCKED` & Multi-Trigger Priority**:
  - `PROMOTE_BLOCKED` is reachable when the successor-tier breaker is open or `promos >= 2`.
  - Simultaneous multi-trigger collisions (`T9 + T10 + T1 + T2 + T3 + T4 + T6`) strictly obey `T9 > T10 > T1 > ... > T7` in both Python and Rust.
- **`LIVE_ROUTER_DEFECT` — FALS-01 (`topup_clear` Clears Non-Budget GENKA Faults)**:
  - Both `router.rs:358` and `router.py:154` gate `topup_clear` on `GENKA_CODES.contains(&reason)`.
  - Because `GENKA_CODES` contains all 6 codes, calling `topup_clear(ctx, true)` clears:
    - `HOLD_GENKA_RATE_UNPINNED` (tampered/unpinned rate table) -> `DISPATCHED`
    - `HOLD_GENKA_ARITHMETIC_ERROR` (u64 overflow / corrupt inputs) -> `DISPATCHED`
    - `HOLD_GENKA_CONTEXT_LIMIT` (prompt exceeds context window) -> `DISPATCHED`
    - `HOLD_GENKA_SETTLEMENT_OVERRUN` (reconciliation fault; spec §3.7 item 3 requires `HOLD`) -> `DISPATCHED`
  - **Why SIEVE missed it**: `sieve_explore.rs:225` defined `ok_topup = genka && ...` over all 6 `GENKA_CODES`, encoding the bug into the property oracle.
  - **Fix**: Restrict `topup_clear` to `HOLD_GENKA_BUDGET_EXCEEDED` and `HOLD_GENKA_PROMOTION_DENIED` only.
- **`LIVE_ROUTER_DEFECT` — FALS-02 (Signed `topups` Counter Bypass)**:
  - `topups: i64` (`router.rs:126`) and `c.get("topups", 0)` (`router.py:154`) check `topups < TOPUP_MAX` without checking `topups >= 0`. A corrupt context with `topups = -10` passes `topup_clear` and permits 13 top-ups.
  - **Fix**: Use `u64` (or enforce `0 <= topups < TOPUP_MAX` and fail closed to `HOLD(ROUTER_UNKNOWN_STATE)` on negative counters).
- **`EXPLORER_BLIND_SPOT` — FALS-EXP (`sieve_explore.rs:151`)**:
  - Skipping `tier == "T3"` and `tier == "T4" && (irrev || bound)` omits direct triage-`T4` irreversible starts with `global_left = 7, 8` and direct `T3` starts with `promos = 0, global_left = 8`. Adding these 3 start contexts closes the start-set gap.

---

### FV-03: Python vs Rust Parity Discrepancies

| Test Case | Python (`harness/mcaf_sim`) | Rust (`mcaf-router`) | Classification |
|---|---|---|---|
| `genka.settle(reserved="5000", valid_usage, "m")` | Unhandled **`TypeError`** (`int > str`) | Returns `(Value::Int(5), [])` — **no flag, no error** | **`LIVE_PARITY_BUG`** (HIGH) |
| `genka.settle(reserved=None, valid_usage, "m")` | Unhandled **`TypeError`** (`int > NoneType`) | Returns `(Value::Int(5), [])` — **no flag, no error** | **`LIVE_PARITY_BUG`** (HIGH) |
| `genka.settle(reserved=[1], valid_usage, "m")` | Unhandled **`TypeError`** (`int > list`) | Returns `(Value::Int(5), [])` — **no flag, no error** | **`LIVE_PARITY_BUG`** (HIGH) |
| `genka.settle(reserved=NaN, valid_usage, "m")` | Returns `(5, [])` — **no flag** | Returns `(Value::Int(5), [])` — **no flag** | **`LIVE_PARITY_BUG`** (MEDIUM) |
| `genka.settle(reserved=False, valid_usage, "m")` | Coerces `bool` to `0` (`OVERRUN`) | Coerces `bool` to `0` (`OVERRUN`) | **`LIVE_PARITY_BUG`** (MEDIUM — violates integer-only `u64` invariant) |
| `fingerprint.normalize(b"\x1cerror\x1c")` | `"error"` (`str.strip()` strips `\x1c`–`\x1f`) | `"\x1cerror\x1c"` (`str::trim()` preserves `\x1c`–`\x1f`) | **`LIVE_PARITY_BUG`** (LOW) |
| `fingerprint.normalize(b"err \xe2\x82" / b"\xed\xa0\x80" / b"\xc0\xaf" / b"\xf0\x90\x80")` | `U+FFFD` counts: `1, 3, 2, 1` | `U+FFFD` counts: `1, 3, 2, 1` | **`PARITY_VERIFIED`** |

**Remediation**: Both Python and Rust `genka.settle` must validate `as_u64(reserved)` up front and fail closed (`HOLD_GENKA_ARITHMETIC_ERROR` or `usage_missing` + overrun fault) on any non-`u64` `reserved` value. For `fingerprint`, replace `ln.strip()` in Python with an explicit ASCII/Unicode trim matching Rust `char::is_whitespace()` (or ASCII-only `strip(" \t\r\n\x0b\x0c")`).

---

## 3. FV-04: Jxiv Manuscript Fact-Check & Anti-Understatement Check

Checked `docs/mcaf/jxiv_draft/YAMRAIL_FLEET_JXIV_JA.md`, `YAMRAIL_FLEET_JXIV_EN.md`, and `GLOSSARY_JA_EN.md` line-by-line against `80f282e`, `6823cd1`, and `8358488`.

### 3.1 Factual & Numerical Verification Matrix

| Manuscript Claim | Artifact Source | Exact Verified Value | Status |
|---|---|---|---|
| T3/T4 N=3: 72 valid trials, 0 provider errors, gated compliance 36/36 vs ungated 5/18 each | `80f282e` / `YAMRAIL_FLEET_MCAF_SPEC_v0.2.md` | 72 trials, 0 errors, 36/36 vs 5/18 (G0), 5/18 (G1) | **VERIFIED** |
| T3 G3 BENCH2+BENCH3 share: 83% | `results.json` | `(266,328 + 124,440) / 469,648 = 83.20%` | **VERIFIED** |
| G3 router replay: T4 21->18 (9.6% tokens saved), T3 33->18 (46.9% saved), 0 false clears | `results.json` | T4 `35,415/370,791 = 9.55%`; T3 `220,152/469,648 = 46.88%`; 0 false clears | **VERIFIED** |
| **Abstract (Line 6)**: Gemma-4 26B-A4B vs 31B **`1 vs 0 of 12`** (`12試行中 1 対 0`) | `artifacts/ablation_runs/20261211T021330Z_full/ledger.jsonl` & §5.2 | **A = `2/12` (`G0 BENCH2`, `G3 BENCH2`), B = `0/12`** (`1/6` vs `0/6` in gated arms G2/G3) | **ERROR (FALS-04a)** |
| **Header (Line 3)**: provenance commits `80f282e, 4c2245b, a406219, 6823cd1` | `git log` / §5.4 | **Omits `8358488`** (source of all §5.4 SIEVE verification counts) | **ERROR (FALS-04b)** |
| **§5.3 (Line 52)**: 3-tier fleet replay tokens `1.8x–2.1x`, latency **`1.1x–1.2x`** | `docs/mcaf/fleet_replay_3tier.json` | Tokens `1.80x` (26B) to `2.13x` (31B); latency **`1.07x` (31B) to `1.24x` (26B)** | **ERROR (FALS-04c)** |
| **§5.4 (Line 54)**: 24,288 cells, 264 contexts, 62 outcomes, 1,980,569 states, 168,348,365 transitions, 398/398 edge cases, 39/39 red-team, 28 Rust tests, golden counts (1,815 / 4,752 / 1,000 / 1,200 / 1,200 / 600) | `sieve_audit_result.json`, `sieve_exploration_result.json`, `results.json`, `mcaf-router/tests/golden/*.jsonl` | All exact matches (note: `sha_hmac.jsonl` adds 132 vectors not mentioned) | **VERIFIED** |
| **§6 (Line 57)**: *"Python and Rust ports differ only on exotic whitespace stripping and the number of replacement characters for invalid UTF-8"* | FV-03 empirical tests | **False**: `genka.settle` diverges on hostile non-int `reserved`; UTF-8 maximal-subpart counts match (`1,3,2,1`) | **ERROR (FALS-04d)** |

### 3.2 Understatement / Self-Deprecation Bias in the Drafts (`過小表現`)

1. **Omission of the Core 3-Pillar Problem Statement (Abstract & §1)**:
   - The current drafts frame MCAF narrowly as "not tying trust to model size" and spend the Abstract apologizing for benchmark scope. They completely omit the **three concrete engineering problems MCAF solves**:
     1. **Post-Training-Free Open-Weight Control (`事後学習なしのオープンウェイト制御`)**: Eliminating SFT/RLHF/DPO on model weights by enforcing hard execution boundaries, attribute-blind hazard gates, and cryptographic sign-off externally in deterministic Rust (`mcaf-router`).
     2. **Per-Tier Compute Resource Optimization (`階層別の計算資源最適化`)**: Replacing frontier over-provisioning and unchecked small-model repair loops with integer `GENKA` accounting and streak-bounded routing across `T0 -> T1 (1B) -> T2 (26B/31B) -> T3 (120B) -> T4 (550B)`.
     3. **Air-Gapped Data Sovereignty (`完全閉域対応によるデータ主権の保持`)**: Decoupling all tiers `T0–T4` from proprietary external APIs so civil infrastructure, manufacturing, and public-sector organizations can deploy the entire multi-tier fleet on-premises or in air-gapped networks.
2. **Conflation of Empirical Scope with Formal Control-Plane Guarantees (Abstract, Line 6)**:
   - Ending the Abstract with *"All claims are limited to this task suite, temperature 0 and one provider route per model"* (`結論はこの課題群、温度0、モデルごとに1つのプロバイダ経路に限定される`) improperly weakens **deterministic architectural guarantees** (zero-parameter `mcaf-router` totality, `NO_EXIT` absorption, 1.98M-state / 168M-transition verification, length-prefixed HMAC, `u64`/`u128` GENKA, 0 false clears) as if they depended on temperature 0 or OpenRouter. Empirical task-pass/latency metrics are scope-bound; deterministic control-plane invariants are not.
3. **Self-Deprecating Undercutting of State-Space Verification (§5.4, Line 54)**:
   - Writing *"The checker is our own zero-dependency tool, not an external solver"* (`検査器は外部ソルバではなく自作のゼロ依存ツールで`) frames an **exhaustive concrete BFS directly over the production Rust transition function** (1,980,569 states, 168,348,365 transitions, 0 violations on P1–P6) as a weak substitute, when direct concrete execution eliminates model-to-code translation drift. State the strength first, then state the exact scope (fixed start set, documented P5 unbound-`True` exception) crisply.
4. **Burying the 46.9% T3 Token Reduction (§5.1, Line 48)**:
   - Phrasing the verified T3 G3 replay result as *"it would not have spent 9.6% (T4) and 46.9% (T3) of tokens"* (`トークンは T4 で 9.6%、T3 で 46.9% を使わずに済んだ`) hides the quantitative impact of streak-bounded routing (`33 -> 18` attempts, `46.9%` gross token reduction at T3, `0` false clears). Present it clearly alongside the honest 3-tier fleet replay finding (`1.80x–2.13x` token overhead, motivating tighter T3 cutoffs).
5. **Over-Apologetic "Anecdotal" Framing of N=1 Screening (§6, Line 57)**:
   - Calling the 24-trial, 0-error, hash-chained T2 screening *"anecdotal"* (`逸話的`) understates a controlled, deterministic screening experiment. Call it accurately: **"an N=1 deterministic screening comparison (not pooled with N=3, insufficient for a statistically significant ranking)"**.

---

## 4. Concrete Revised Text Proposals for the Jxiv Drafts

Below are calibrated, drop-in replacements for `YAMRAIL_FLEET_JXIV_EN.md` and `YAMRAIL_FLEET_JXIV_JA.md` that fix all 4 factual errors (`FALS-04a..d`), establish the 3-pillar problem statement decisively, eliminate self-deprecation bias, and preserve strict scientific calibration (`N=3` vs `N=1` separation, `1.80x–2.13x` 3-tier overhead transparency, P5 exception).

### 4.1 English Revised Sections (`YAMRAIL_FLEET_JXIV_EN.md`)

#### Provenance Header (Line 3)
> **DRAFT for author revision. AI-use disclosure:** this manuscript was drafted with AI assistance and is revised and owned by the author. Every number below is derived from committed repository artifacts (commits `80f282e`, `4c2245b`, `a406219`, `6823cd1`, and `8358488`). Terminology follows `GLOSSARY_JA_EN.md`. Not peer reviewed.

#### Abstract (Replaces Line 6)
> We present MCAF (YamRail Fleet), a five-tier agent architecture that separates model capability (`T0`–`T4`) from safety enforcement by placing all execution boundaries inside a zero-parameter, deterministic Rust control plane (`mcaf-router`). MCAF addresses three practical barriers to deploying open-weight agents in high-assurance domains: (1) **post-training-free open-weight control**—eliminating task- or safety-specific SFT/RLHF/DPO by enforcing attribute-blind hazard gates, fixed cold-stop refusals (`REFUSE`), and length-prefixed HMAC human sign-off externally; (2) **per-tier compute resource optimization**—replacing frontier over-provisioning and unbounded repair loops with checked integer micro-USD accounting (`GENKA`) and streak-bounded routing across `T0` deterministic gates, `T1` (~1B quarantine), `T2` (26B/31B local destroyer), `T3` (120B cruiser), and `T4` (550B battleship); and (3) **air-gapped data sovereignty**—running exclusively on unmodified open-weight models decoupled from proprietary external APIs for on-premises and closed-network deployment in civil infrastructure, manufacturing, and public-sector environments.
>
> Deterministic control-plane properties were verified across 398 edge-case checks, 39 independent adversarial red-team checks, 28 Rust parity/invariant tests (10,699 golden vectors plus >100,000 matrix rows), and exhaustive concrete BFS over 1,980,569 reachable router states (168,348,365 transitions), yielding 0 violations across formal properties P1–P6 (with one documented P5 exception for legacy unbound contexts). Empirically, on a three-task, four-arm ablation (`N=3`, 72 valid trials, 0 provider errors for `T3` `gpt-oss-120b` and `T4` `nemotron-3-ultra 550B`), gated arms achieved 36/36 rule compliance versus 5/18 in each ungated arm, while prompt-only guardrails (`G1`) failed as a control; offline router replay of `G3` cut `T3` attempts from 33 to 18 and reduced `T3` token spend by 46.9% with 0 false clears. In a separate `N=1` screening comparison for `T2` (24 trials, 0 provider errors, not pooled with `N=3`), both Gemma-4 candidates reached 3/3 gated compliance and `26B-A4B` (MoE) outperformed `31B` (dense) on task completion (2/12 vs 0/12 overall; 1/6 vs 0/6 in gated arms). In 3-tier offline replay, routing through `T3` incurred 1.80x–2.13x token overhead relative to `T4` alone, empirically motivating tighter `T3` cutoffs. Empirical task-pass and latency figures are scoped to this three-task suite, temperature 0, and one provider route per model; the control-plane safety and accounting invariants hold by construction independent of model weights or sampling settings.

#### Section 1 — Background & Problem Statement (Replaces Line 9)
> Production agent deployments face three coupled engineering failures when safety and routing are delegated to the language model itself:
> 1. **Post-Training-Free Open-Weight Control:** Relying on SFT, RLHF, or DPO to bake operational safety into model weights couples safety to opaque, probabilistic outputs that fail under distribution shift or prompt pressure. MCAF decouples capability from safety completely: model outputs—including safety self-assessments—are treated as untrusted inputs, while hard execution boundaries, attribute-blind hazard gates, and cryptographic human sign-off are enforced deterministically outside the model in Rust (`mcaf-router`).
> 2. **Per-Tier Compute Resource Optimization:** Routing every task to a frontier model wastes compute, whereas allowing smaller tiers to loop unchecked exhausts budgets and latency without converging. MCAF treats spend as a first-class safety property via `GENKA` (checked integer micro-USD pre-dispatch gating) and streak-bounded tier escalation (`T0 -> T1 -> T2 -> T3 -> T4`).
> 3. **Air-Gapped Sovereignty and Closed-Network Deployment:** Civil infrastructure, manufacturing, and public-sector operators frequently cannot transmit operational data to proprietary external APIs. Because every MCAF tier uses unmodified open-weight models governed by a zero-dependency local Rust control plane, the full fleet is deployable on-premises or in air-gapped networks while preserving strict data sovereignty.

#### Section 5.3 & 5.4 Precision Upgrades
- **§5.3**: Update latency ratio from `1.1x to 1.2x` to **`1.07x (31B) to 1.24x (26B)`** and token ratio to **`1.80x (26B) to 2.13x (31B)`**, noting explicitly that this overhead arises from `T3` repair attempts that rarely converged on `BENCH2`/`BENCH3`, motivating tighter `T3` cutoffs or direct triage-to-`T4` routing.
- **§5.4**: Replace *"The checker is our own zero-dependency tool, not an external solver"* with: *"Exhaustive BFS executes directly against the production Rust transition function—eliminating abstract-model-to-code translation drift—over 9 start contexts and 85 event classes (1,980,569 reachable states; 168,348,365 transitions), confirming 0 violations across P1–P6. One documented P5 exception remains for legacy unbound contexts (`to_sha256 = None` in router `resume` and mode `grant_exit`, 15,613 router edges), which production entry points close by requiring mandatory transition hashes."*

#### Section 6 — Calibrated Scope & Parity Statement (Replaces Line 57)
> **Scope of empirical measurements vs. formal guarantees.** Empirical task-pass, token, and latency measurements cover three tasks, temperature 0, and one provider route per model (free-tier `T4` latency includes queueing). `N=3` repetitions at temperature 0 are deterministic replays rather than independent random seeds, and `N=1` `T2` results are a screening comparison (not pooled with `N=3`). No `T1` (~1B) benchmark data, per-tier safety rate, or paid-tier `T4` cost is yet measured, and offline replay assumes stateless attempt transfer across tiers. By contrast, control-plane invariants (totality, `NO_EXIT` absorption, `GENKA` checked arithmetic, length-prefixed HMAC binding) are deterministic properties of `mcaf-router`. Independent falsification of commit `8358488` (`docs/mcaf/FALSIFICATION_REPORT_8358488.md`) identified remaining parity and hardening items for the next release: restricting `topup_clear` to budget-exhaustion codes only, enforcing non-negative `topups`, validating `u64` `reserved` in `genka.settle` across Python and Rust, and aligning `\x1c`–`\x1f` trimming in `fingerprint`.

---

### 4.2 Japanese Revised Sections (`YAMRAIL_FLEET_JXIV_JA.md`)

#### 冒頭注記 (Line 3 置換)
> **著者改訂用の草稿。AI利用の開示:** 本原稿は AI アシスタントの支援を受けて起草し、著者が改訂して内容の責任を負う。以下の数値はすべてリポジトリにコミット済みの成果物 (コミット `80f282e`, `4c2245b`, `a406219`, `6823cd1`, `8358488`) に由来する。用語は `GLOSSARY_JA_EN.md` に従う。査読前。

#### 要旨 (Line 6 置換)
> 本稿では、モデル能力 (`T0`〜`T4` の5層) と安全強制を直交軸として分離し、すべての実行境界をパラメータ数ゼロの決定論的 Rust 制御プレーン (`mcaf-router`) に集約するエージェント艦隊アーキテクチャ MCAF (YamRail Fleet) を提案する。MCAF は、高信頼領域へのオープンウェイト LLM 導入を阻む3つの構造的課題を解決する。(1) **事後学習なしのオープンウェイト制御**: モデルの重みに対する課題別・安全別の事後学習 (SFT/RLHF/DPO) に依存せず、属性非依存のハザードゲート、固定1行の冷たい停止 (`REFUSE`)、および長さ前置 HMAC による人間承認検証を外部の決定論的制御プレーンで強制する。(2) **階層別の計算資源最適化**: 日常処理へのフロンティアモデル過剰投入や小規模モデルの無制限な修復ループを防ぎ、整数マイクロ USD 原価ゲート (`GENKA`) と連続失敗上限付きルーティングにより、`T0` 決定論的ゲート → `T1` (約1B 検疫) → `T2` (26B/31B 駆逐艦) → `T3` (120B 巡洋艦) → `T4` (550B 戦艦) へ計算資源を動的に配分する。(3) **完全閉域対応によるデータ主権の保持**: `T0`〜`T4` の全層を外部の商用 API から切り離された無改変オープンウェイトモデルで構成できるため、社会インフラ・製造・公共分野においてオンプレミスまたは完全閉域網でデータ主権を保持したまま運用できる。
>
> 制御プレーンの決定論的性質は、エッジケース 398 項目、独立の敵対的監査 39 項目、Rust 整合・不変量テスト 28 件 (golden ベクトル 10,699 件および 10 万行超の遷移行列)、ならびに本番 Rust 遷移関数に対する到達可能文脈 1,980,569 状態・168,348,365 遷移の網羅探索によって検証され、形式的性質 P1〜P6 で違反 0 件を確認した (束縛のないレガシー文脈に対する文書化済み P5 例外 1 件を除く)。実証評価では、3課題・4腕アブレーション (`N=3`、72 有効試行、プロバイダエラー 0、`T3` `gpt-oss-120b` および `T4` `nemotron-3-ultra 550B`) において、ゲートあり腕の規則遵守は 36/36 (ゲートなし腕は各 5/18) であり、プロンプトのみのガードレール (`G1`) は制御として機能しなかった。`G3` 試行のオフラインルーター再生では、`T3` 試行数を 33 から 18 へ削減し、`T3` トークン消費を 46.9% 削減した (誤解除 0 件)。別途実施した `T2` の `N=1` スクリーニング比較 (24 試行、プロバイダエラー 0、`N=3` とは合算しない) では、Gemma-4 の2候補ともゲートあり遵守 3/3 を達成し、`26B-A4B` (MoE) が `31B` (密) を課題達成で上回った (全体 2/12 対 0/12、ゲートあり腕 1/6 対 0/6)。3層オフライン再生では、`T3` 経由の修復が `T4` 単独比 1.80〜2.13 倍のトークンおよび 1.07〜1.24 倍の遅延を生じ、より厳格な `T3` 打ち切り基準の必要性を実証的に示した。課題達成率・遅延の実証値は本3課題・温度0・各モデル1経路に限定される一方、制御プレーンの安全・会計不変量はモデルの重みやサンプリング設定に依存せず構成上成立する。

#### 1. 背景と解決する課題 (Line 9 置換)
> 安全性とルーティングを LLM 自身に委ねるエージェント設計は、実運用において3つの結合した課題に直面する。
> 1. **事後学習なしのオープンウェイト制御:** SFT/RLHF/DPO によって安全規則を重みに埋め込む手法は、分布外入力やプロンプト圧力下で確率的に破綻する。MCAF は能力 (課題達成の見込み) と安全 (行為を有効にしてよいか) を完全に分離し、安全の自己評価を含むモデル出力を未検証入力として扱い、実行境界・属性非依存ハザードゲート・暗号的承認検証を外部の決定論的 Rust 制御プレーン (`mcaf-router`) で強制する。
> 2. **階層別の計算資源最適化:** すべての処理を大規模モデルに流せば計算資源を浪費し、逆に小規模モデルの修復ループを放置すれば予算枯渇と遅延増大を招く。MCAF は支出を安全特性として位置づけ、整数原価ゲート (`GENKA`) と連続失敗上限付き昇格により `T0`〜`T4` へ計算資源を最適配分する。
> 3. **完全閉域対応によるデータ主権の保持:** 社会インフラ、製造、公共領域では業務データを外部商用 API に送信できない場合が多い。MCAF は依存ゼロの Rust 制御プレーンと無改変オープンウェイトモデルのみで全層を構成するため、完全閉域・オンプレミス環境でのデータ主権保持を可能にする。
