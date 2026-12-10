# BUILD REPORT: YR-RUST-FULL-INVENTORY-BUILD-20261210-R001

Crate: `yr-gates` 0.1.0, extended in place (the 12 earlier modules and their tests are untouched except `verdict.rs` gained exit 13 and `pathadmit::is_link` became `pub`).
Nothing was committed or pushed (`git_push: false`; the working tree is left uncommitted).

## Toolchain (real, not the brief's guess)
`rustc 1.100.1 (20ddd0171 2026-11-25)`, `cargo 1.100.1`. The brief's "1.100.1" turned out to be correct. Edition 2021, 0 dependencies, 0 FFI, `overflow-checks = true` in dev and release.

## Gate results (run at the end of the build)
| Gate | Result |
|---|---|
| `cargo clippy --all-targets -- -D warnings` | exit 0, 0 warnings |
| `cargo test --release` | exit 0; 525 tests passed, 0 failed (452 generated rule cases, 13 real-filesystem, 27 core/CLI/SHA/JSON, 16 + 17 earlier-session tests) |
| banned-construct audit `sh tools/audit.sh` | 0 hits for `unsafe`, `.unwrap()`, `.expect(`, `panic!(`, `todo!(`, `unimplemented!(`; 0 crates; 0 FFI; hygiene grep (host paths, tokens) 0 hits over src, tests, artifacts, README |
| `python tools/verify_matrix.py <inventory.yaml>` | 122 inventory ids = 122 matrix entries, 0 problems; every entry has its function, a `_pass` test and at least 2 `_adv_` tests, and each named test exists in `tests/` |

Mutation spot-check: loosening the CONST-014 bound (0.5 to 0.4) made `const_014_adv_1` fail, so the adversarial tests do bite.

## What is implemented (122 of 122 rule ids have a gate and tests)
* **105 IMPLEMENTED_AND_TESTED**, **15 HUMAN_JUDGMENT_ONLY**, **2 SUPERSEDED** (`artifacts/RULE_COVERAGE_MATRIX_20261210.yaml`).
* Modules: `math_bounds` (17), `safety_dag` (46), `box_sandbox` (23), `syntax_sets` (36); `json` (strict parser), `gate` (typed accessors, sign-off verifier), `registry`, `main` (CLI).
* **Fail-open defects first.** SAFE-036 (unknown/typo/non-bool hazard keys), SAFE-038 (string "true"/typo tripwire) and SAFE-069 (empty `changed_paths`) fail closed: unknown, missing or duplicate key is 11, non-bool is 12, empty path list is 11. Top-10 queue: SAFE-036, 038, 069 plus SAFE-010 (new), 027, 046, 016, 026, 011 and BOX-014 are all registered in the CLI with tests.
* **WP-01** exact boundary comparison with a signed `delta` field; `is_finite` on every number; `1e999` or a non-number string is exit 12 `FAIL_CLOSED_NON_FINITE:<ID>`; failures emit `RULE_MATH_BOUNDS_EXCEEDED:<ID>`.
* **WP-02** SHA-256 in crate (reused `sha256.rs`, now checked against NIST vectors, the million-'a' vector and the 55/56/63/64/119/120-byte padding boundaries); evidence chain `hash = sha256(prev|payload)` verified before the SAFE-017 transition; Kahn cycle detection; transition tables; sign-off gate (exit 11 on missing, mismatched or expired token).
* **WP-03** `Read::take(max+1)` bounded reads, lstat/reparse/hardlink rejection on a real filesystem (BOX-014/015, tested on a temp dir), `create_new` atomic write refusing a pre-planted temp name (tested), deny-by-default capability bitmask (BOX-016, INFRA-001), lexical work-dir confinement (BOX-011/012), exit 13 with `FAIL_CLOSED_SANDBOX_BREACH:<ID>`.
* **WP-04** `BTreeSet`/closed-key-set checks; strict UTF-8, control-char and polyglot-magic rejection (exit 13) for DXF text.
* **WP-05** single-line strict JSON (duplicate keys, depth over 32, input over 1 MiB, lone surrogates, trailing garbage, non-finite all rejected). Output is one line `{status, exit_code, reason_code, rule_id}` plus `detail` (internal static code) and `delta` where relevant. Tests assert the output never contains raw input or a host path.

Exit codes: 0 PASS, 10 ADVISORY, 11 FAIL_CLOSED_RULE, 12 FAIL_CLOSED_MALFORMED, 13 FAIL_CLOSED_SCOPE_OR_SANDBOX. For the decision-style gates 10 means "correctly blocked/advisory" (e.g. SAFE-046 aggregate not PASS, SAFE-048 load exceeded, BOX-013 no OS sandbox evidence).

## HUMAN_JUDGMENT_ONLY (15, not faked as deterministic)
SAFE-005, 006, 018, 024, 061, 062, 063, 066, 067, 068, CONST-018, 019, 025, BOX-005, BOX-018. Only a sign-off presence, binding and non-expiry gate exists (CONST-025 also requires the three recorded evidence flags; CONST-019 requires `pass_implies_design_acceptance=false`). After PATCH-5 the token is HMAC-SHA256 under a host-held key and expiry is judged by the host clock (see the surgical-patch section); the earlier unkeyed-SHA-256 design was forgeable and is gone.

## SUPERSEDED (2)
SAFE-014, INFRA-007: gate refuses citing a superseded or non-current version.

## Honest limits: what could not be done, and why
1. **Gates are built from the inventory (title and gap note), not from the upstream specs.** I did not re-read the source repos. All 30 inventory-IMPLEMENTED rules are Rust ports with parity tests derived from the inventory description; upstream code was not diffed. The matrix marks fidelity `INVENTORY_TITLE_PROXY` (or `EXISTING_RUST_GATE_WRAPPED` for the 10 that reuse earlier in-crate gates).
2. **Assumed details** (flagged in the matrix `note` field): SAFE-039/043/CONST-003 now use the literal constants quoted in the red-team audit (PATCH-6; upstream files not re-read); SAFE-059 is `PARTIAL_I8_ONLY` (I1-I7, I9 unimplemented); CONST-020 revision scheme is assumed; SAFE-015 and SAFE-041 are structural/name-level proxies (real intent and identity checks need a human or an identity source).
3. **Evidence-shaped, not artifact-parsing.** The crate validates supplied facts (SAFE-050/052/057/060/064, INFRA-003/008, CONST-016/017). It does not parse DXF/PDF, run Lean, spawn processes or create job objects.
4. **Not an OS sandbox** (BOX-013): the crate says so; it returns ADVISORY 10 unless evidence of one is supplied.
5. The symlink test (`box_014_extra_symlink_when_creatable`) only asserts when the OS lets an unprivileged process create a symlink; it is an extra, not one of the counted tests.
6. `--gate ALL` needs a payload for every rule id (missing means 11). I did not ship an all-pass fixture because BOX-014/015 need a real local root directory.
7. Lexical confinement (BOX-011/012) cannot see symlinks or TOCTOU swaps during execution; that is the same documented limitation as upstream.
8. No code was committed. `tools/` holds dev-time Python (case table, generator, verifier); the shipped Rust has no Python dependency.

## Reproduce
```
cargo clippy --all-targets -- -D warnings
cargo test --release
sh tools/audit.sh
python tools/gen.py <inventory.yaml> && python tools/verify_matrix.py <inventory.yaml>
echo '{"h":"UNKNOWN","decision":"HOLD"}' | target/release/yr-gates --gate SAFE-002
```

---
# Surgical patch round (YR-RUST-SURGICAL-PATCH-20261210-R001)

Spec: `artifacts/REDTEAM_AUDIT_YRGATES_20261210.yaml`. Exploit regressions: `tests/redteam_regressions.rs` (17 tests).
"Fails before the patch" was checked by running that same file against a copy of the pre-patch tree: 15 of 17 failed there; the 2 that passed are intentional controls (allowlisted flags still pass; parser negative controls RT-MED-04).

## Gate results after the patches
| Gate | Result |
|---|---|
| `cargo clippy --all-targets -- -D warnings` | exit 0, 0 warnings |
| `cargo test --release` | exit 0; 559 passed, 0 failed |
| `sh tools/audit.sh` | AUDIT PASS (0 banned constructs, 0 crates, 0 FFI, 0 hygiene hits) |
| `python tools/verify_matrix.py` | 122 = 122, 0 problems |

## Findings
| Finding | Status | Notes |
|---|---|---|
| RT-CRIT-01 NT/UNC root, ancestor links | FIXED | `pathadmit::reject_network_or_device_root` (UNC, `//`, `://`, `\\?\`, `\\.\`, drive-relative) plus an ancestor `symlink_metadata` walk, used by BOX-014 and BOX-015. Pre-patch the NT-prefix and ancestor-symlink exploits passed (exit 0). |
| RT-CRIT-02 attached `-` flags | FIXED | NUL/control chars rejected first; bare `-` flags only from `SAFE_FLAGS`; `--name=value` needs a plain name and a confined value; flags containing `/ \ : .. ~` refused (exit 13). Existing cases using `--mode` were changed to allowlisted flags. |
| RT-CRIT-03 forgeable sign-off | FIXED for the CLI/library contract | HMAC-SHA256 (RFC 4231 vectors pass) under `--hmac-key-env`/`--hmac-key-file`, clock from `--now-epoch`; a request `now_epoch` is an unknown key (11); missing key or clock is 11; key below 16 bytes is 11; key never printed. Token now also binds `scope`. **Residual:** the guarantee holds only if the worker cannot read the key or call the library with its own `HostCtx`. |
| RT-CRIT-04 self-declared facts | PARTLY FIXED | SAFE-008/031 now require exact non-negative i64 byte counts. The remaining 26+ tier-C gates (BOX-013, SAFE-041, SAFE-017 booleans, ...) still trust facts inside the request by design; the fix is the host harness building those inputs, not crate code. Not claimed fixed. |
| RT-HIGH-01 `\u0000` | FIXED | `\u0000`-`\u001f` (except tab/LF/CR) and `\b`/`\f` rejected in the parser. |
| RT-HIGH-02 2^53 rounding, -0.0, underflow | FIXED | `Json::Int(i64)` / `Json::Float(f64)`; integer tokens go through `i64::from_str`; `-0`/`-0.0` rejected by `Obj::i64`; non-zero mantissa underflowing to 0.0 rejected; integers outside i64 rejected. |
| RT-HIGH-03 Windows aliasing | FIXED (lexical) | `checked_relative` and BOX confinement reject trailing dot/space, CON/PRN/AUX/NUL/COM1-9/LPT1-9 (with or without extension) and `~digit`; ASCII lowercase normalisation under `cfg(windows)` in scopelock, eea and `lex`. Case folding is only exercised on Windows (this host); the POSIX branch is tested as case-sensitive. |
| RT-HIGH-04 placeholder specs | PARTLY FIXED | SAFE-039 (15 slugs), SAFE-043 (14 fields), CONST-003 (`_CP932_NAMES`, case-insensitive, plus the ansi_1252 default) now use the literals quoted in the audit YAML. I could not re-read the upstream repos, so those literals are trusted from the audit, and field value semantics for SAFE-043 are only non-empty plus new != current version. SAFE-059 stays `PARTIAL_I8_ONLY` (adds the true-unreach/false-unreach tokens; I1-I7 and I9 need the IR structure and are not done). CONST-003's P1 UTF-8 Japanese guard is not done. CONST-020 was in the audit's tier D but has no literal constants, so it is unchanged. |
| RT-HIGH-05 empty mutation set, box_015 root | FIXED | `scopelock::check` returns 11 `EMPTY_MUTATED_SET` (the old test asserting PASS was changed on purpose); box_015 uses the PATCH-1 root checks. |
| RT-MED-01 non-finite delta | FIXED | `registry::render` drops non-finite deltas (output stays valid JSON). |
| RT-MED-02 Windows hardlinks | NOT FIXED (documented) | Needs FFI or an unstable std API; the zero-FFI rule forbids it. Documented in `pathadmit.rs`; use a fresh isolated workspace per trial. No test written. |
| RT-MED-03 CLI clock / granted | FIXED | SAFE-016 takes the clock only from `--now-epoch`; SAFE-027 uses the host deny-all profile and treats a request `granted` as an unknown key. There is no flag to grant capabilities. |
| RT-MED-04 parser controls | RETAINED | Negative controls kept as regression tests. |

## Other behaviour changes to know about
* HUMAN_JUDGMENT_ONLY gates, SAFE-016 and SAFE-027 now fail closed (11) when the host flags are absent, including under `--gate ALL`.
* `Json::Num` no longer exists (library API change); `gate::install_host` / `HostCtx` is new.
* `component_aliasing` also runs inside `lex`, so work-dir paths such as `src/~1/x` are refused.
