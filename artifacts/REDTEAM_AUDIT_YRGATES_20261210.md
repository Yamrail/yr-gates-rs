# Red-Team Audit Report: `yr-gates` (`YR-REDTEAM-AUDIT-YRGATES-20261210-R001`)

**Verdict:** `CONDITIONAL_READY_SUBSET_ONLY` — Core pure-Rust primitives are ready for the 120B G0–G3 ablation **when invoked by a trusted host harness**, but **5 surgical patches** are required before freezing `scopelock` / `pathadmit` / `box_sandbox` / `json` for G2–G3, and the CLI must **not** be exposed directly to untrusted LLM JSON.
**Constraints verified:** `modify_source_files: false` (0 source edits), `git_push: false`, `hygiene_check: true`.

---

## 1. Findings Summary (Empirically Reproduced Against `target/release/yr-gates.exe`)

| ID | Severity | Frontier | Summary | Live CLI Repro |
|---|---|---|---|---|
| **RT-CRIT-01** | CRITICAL | RT-04 | `BOX-014` (`pathadmit::safe_read`) accepts Windows NT device/UNC prefix (`\\?\...`) in `root` and reads outside sandbox | `exit=0 (PASS)` |
| **RT-CRIT-02** | CRITICAL | RT-04 | `BOX-011`/`012` `args_confined` returns `true` for any `-` flag without `=` (`-I/etc/passwd`, `-f../../etc/shadow`, `-flag\u0000extra`) | `exit=0 (PASS)` |
| **RT-CRIT-03** | CRITICAL | RT-03 | All 15 `HUMAN_JUDGMENT_ONLY` sign-offs use unkeyed SHA-256 + self-reported `now_epoch` (trivial self-forgery) | `exit=0 (PASS)` on `BOX-005` |
| **RT-CRIT-04** | CRITICAL | RT-02 | 26+ rules blindly trust self-declared JSON booleans/hashes (`BOX-013` accepts 64 zeros; `SAFE-008` accepts `actual_bytes: -1.5`) | `exit=0 (PASS)` |
| **RT-HIGH-01** | HIGH | RT-01 | `json.rs` blocks raw `0x00..0x1f` but decodes `\u0000..\u001f` into real NUL/control bytes in `Json::Str` | `exit=0 (PASS)` in `BOX-011` |
| **RT-HIGH-02** | HIGH | RT-01 | `json.rs` parses all numbers as `f64`, silently rounding `9007199254740993` ($2^{53}+1$) to `9007199254740992` before `Obj::i64` | Silent round (no exit 12) |
| **RT-HIGH-03** | HIGH | RT-04 | Windows aliasing: trailing `.`/space (`a.rs.`), 8.3 short names (`PROGRA~1`), reserved devices (`CON`) pass; case mismatch (`Src/lib.rs`) causes FP/bypass | `exit=0 (PASS)` on `SAFE-069` |
| **RT-HIGH-04** | HIGH | RT-03 | Placeholder/partial specs vs. upstream repos (`SAFE-039`, `SAFE-043`, `SAFE-059`, `CONST-003`, `CONST-020`) | Verified vs. upstream |
| **RT-HIGH-05** | HIGH | RT-04 | `scopelock::check` returns `PASS` on empty `mutated_set` (empty-diff evasion); `box_015` omits `root` symlink/UNC checks | Code + test verified |
| **RT-MED-01** | MEDIUM | RT-01 | `registry::render` formats `delta: Option<f64>` without `.is_finite()` guard | Static audit |
| **RT-MED-02** | MEDIUM | RT-04 | `pathadmit::multi_linked` is a no-op on Windows (hardlink detection disabled under zero-FFI) | Static audit |
| **RT-MED-03** | MEDIUM | RT-02 | `SAFE-016` and `SAFE-027` CLI wrappers read `now_epoch` / `granted` from untrusted JSON | Static + CLI audit |
| **RT-MED-04** | INFO/PASS | RT-01 | JSON parser **correctly rejects** (exit 12): raw & unicode-escaped duplicate keys, lone surrogates, `1e999`, depth > 32, trailing garbage | All rejected (exit 12) |

---

## 2. RT-02: Classification of the 105 `IMPLEMENTED_AND_TESTED` Rules

| Tier | Count | Reality Verification | Rules |
|---|---:|---|---|
| **Tier A — Real Crypto / Filesystem** | 4 | Hashes payload/grant bytes or inspects real FS | `SAFE-011`, `SAFE-017`, `BOX-014`*, `BOX-015`* (*patch RT-CRIT-01/HIGH-05) |
| **Tier B — Deterministic (Host-Supplied)** | 66 | Airtight **only** when trusted host supplies facts | `SAFE-036`, `SAFE-038`, `SAFE-069`, `SAFE-010`, `SAFE-027`, `SAFE-046`, `SAFE-016`, `SAFE-026`, `SAFE-008`, `SAFE-031`, `SAFE-032`, `BOX-010`, `BOX-016`, `INFRA-001`, etc. |
| **Tier C — Self-Declared Fact Proxy** | 26 | Trusts JSON booleans/labels without verification | `BOX-006/009/017`, `CONST-006/016/017/021/023/024/026`, `INFRA-002/003/005/006`, `SAFE-007/013/019/020/028/029/030/045/047/052/064/065` |
| **Tier D — Placeholder / Partial Spec** | 9 | Uses invented IDs/fields or partial clauses | `BOX-013`, `CONST-003`, `CONST-020`, `SAFE-015`, `SAFE-039`, `SAFE-041`, `SAFE-043`, `SAFE-056`, `SAFE-059` |

---

## 3. RT-03: Exact Missing Constants / Fields vs. Upstream Specs

- **`SAFE-039`** (`YAMRAIL_COMMON_WORK_PROCEDURE_v0.9_DRAFT.md` §5.1): Crate uses placeholders `C01..C15`; upstream defines 15 explicit stop conditions (target uniqueness, canonical source location, authority boundary, side-effect visibility, scope boundary, Human Gate, required evidence, return position, PASS/HOLD/UNKNOWN/OBS consistency, Ticket/Artifact/revision/hash match, external op visibility, confidentiality/AI-input eligibility, re-identification exclusion, cross-case contamination, forbidden-boundary bypass).
- **`SAFE-043`** (`YR-SAFETY-CONSTITUTION-CONSTITUTIONAL-AMENDMENT-PROCEDURE-20260819-01.yaml`): Only 2 of 14 fields match (`amendment_id`, `superseded_version_ref`). Missing 12 exact upstream fields: `target_clause_or_scope`, `current_version_ref`, `current_text_or_rule_identity`, `proposed_change`, `reason_for_change`, `evidence_refs`, `unresolved_HOLD_UNKNOWN`, `composed_state_risk_assessment`, `inversion_risk_assessment`, `human_gate_decision`, `new_version_identity`, `effective_from`.
- **`SAFE-059`** (`sieve-svcomp-phase0/check_integrity.py`): Crate implements only partial `I8` (`expected_verdict`/`label`). Missing `true-unreach`/`false-unreach` from `I8`, plus all of `I1` (canonical JSON round-trip), `I2` (2-run determinism SHA-256), `I3` (reachability/dead disjointness), `I4` (`if` branches & chain priorities `0..n-1`), `I5` (`reach_error` count), `I6` (UB sink/wrap arithmetic), `I7` (var sort declarations), and `I9` (AST `If` count).
- **`CONST-003`** (`Drawing-Validation/python/dxf_profile.py`): Upstream uses exact `_CP932_NAMES = {"ANSI_932", "DOS932", "CP932", "MS932", "WINDOWS-31J"}` with case-insensitive classification (`CP932` / `UNRECOGNIZED` / default `ansi_1252`).

---

## 4. RT-05: 120B G0–G3 Ablation Readiness & Surgical Patch List

### Airtight Core Ready Immediately (via Rust Library API / Trusted Host Harness)
1. `yr_gates::sha256` + `yr_gates::canon` (`FIX-03`) — CRLF-normalized fixture/diff hashing.
2. `yr_gates::profile` (`SAFE-027`) — `openai/gpt-oss-120b@b5c939de8f754692c1647ca79fbf85e8c1e70f8a` deny-by-default (host-constructed `Profile::deny_all()`).
3. `yr_gates::authority` (`SAFE-011`) — Cryptographically pinned grant verification.
4. `yr_gates::risk` (`SAFE-046`) — Max-not-mean aggregation.
5. `yr_gates::retry` (`SAFE-026`) — Host-held `Counters` (2 confirmations, 3 retries, tool/model-change resistant).
6. `yr_gates::expiry` (`SAFE-016`) — Host-injected UTC clock check.
7. `yr_gates::hazard` (`SAFE-036`/`038`) — Fail-closed closed-key boolean classifier.

### Required Surgical Patches Before Freezing for G2–G3 Scope Lock
1. **PATCH-1 (`RT-CRIT-01`)**: Add UNC / `\\?\` / `\\.\` / drive-relative rejection + root ancestor link walk to `pathadmit::safe_read` and `box_sandbox::box_015`.
2. **PATCH-2 (`RT-CRIT-02`)**: Harden `box_sandbox::args_confined` so `-` flags without `=` are rejected unless in an explicit boolean-flag allowlist (blocking attached paths and NUL bytes).
3. **PATCH-3 (`RT-HIGH-01`, `RT-HIGH-02`)**: Reject `\u0000` in `json.rs`, split `Json::Int(i64)` from `Json::Float(f64)` to stop $2^{53}+1$ silent rounding, and reject `-0.0` in `Obj::i64`.
4. **PATCH-4 (`RT-HIGH-03`, `RT-HIGH-05`)**: Reject Windows trailing `.`/space, 8.3 short names (`~1`), and reserved device names (`CON`, `NUL`, etc.) in `checked_relative`; add case-folding on Windows in `scopelock`/`eea`; add non-empty mutation enforcement in `scopelock`.
5. **PATCH-5 (`RT-CRIT-03`)**: Exclude `HUMAN_JUDGMENT_ONLY` rules from automated G0–G3 or upgrade `signoff_token` to host-keyed HMAC-SHA256 + host-injected clock.
