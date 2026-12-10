# YamRail safety / construction-CAD / BOX-sandbox rule inventory — R001

Task `YR-TORPEDO-SQUADRON-RULE-AUDIT-20261210-R001` · 2026-12-10 · commander: Sonnet 5.5 · sector workers DD-01..DD-05: Haiku (all five returned real, evidenced output on the first run; no re-run needed).

Machine-readable inventory: `YR_SAFETY_CONSTRUCTION_SANDBOX_INVENTORY_20261210_R001.yaml` (same folder).

## 1. Headline

- **122 distinct rules** after deduplication (143 raw worker records; 22 merged as cross-repo/branch duplicates, 1 added by the auditor).
- **Deterministic coverage (IMPLEMENTED_AND_TESTED, test run and passing): 30/122 = 24.6%.** Adding partially implemented: 73/122 = 59.8%. Spec/draft only or prompt-only: 47/122 = 38.5%.
- **BOX warehouse / sandbox: 19 rules, only 3 IMPLEMENTED_AND_TESTED; 12 are spec-only or prompt-only** (section 5).
- **Fail-open defects reproduced by execution: 3** (two ledger guards and the EEA gate); 9 rules in total carry `fail_closed_verified: false` (section 6). These outrank any new-rule work.
- Of the 57 rules whose structure is NUMERIC_INEQUALITY or SET_OR_SCOPE_INCLUSION (the 120B-harness-friendly kinds), 17 are done+tested and 20 are still spec/prompt-only.

## 2. Access and what could not be verified

- `gh` is authenticated as `Yamrail` with `repo` scope: **all 19 repos in the account were listable, including private ones. No repo was unreachable.** Repos found: yr-blind-quarantine-bandog(-work-private), Drawing-Validation, YamRail-Ledger, sieve-gate-preprint, utf8-geom-avx2(-preprint), YamRail-Calculator, yamrail-evidence-ledger-private, career-docs-private, EEA, Yamrail, sieve-svcomp-phase0, mini-universe-r057-r058, sieve-r005-evidence, Code_CLI, genba-mahjong, recon-zoo-mouse-m0-private, cbe-clc-audit-private. (The repo named in the brief as "yr-bandog-stage1" does not exist under that name; the nearest are `yr-blind-quarantine-bandog` and a local `yr_bandog_stage1_rs` dir that has no GitHub counterpart.)
- **Coverage is not exhaustive for the evidence ledger.** `yamrail-evidence-ledger-private` is ~9.3 GB with **519 branches** (196 agent/, 190 candidate/, 23 draft/, 22 prototype/ ...). Workers read ~45 targeted branches and the default branch by API; the default-branch tree is **truncated by GitHub at 26,873 entries**; hundreds of candidate/ branches were name-triaged only. Several draft branches named in the brief (`candidate/20261025-intent-guard-r00*`, `candidate/..airlock..`, `draft/20261025-safety-instruction-warning-evidence-r001`) yielded **no topic-matching file** — treated as UNKNOWN, not as "no rule". Expect further rules in unread branches.
- The user's local clone of the ledger (`yamrail-evidence-ledger-private` under `yamrail-repos`) is **broken** (no valid HEAD) and was not used. Nothing in any repo or local clone was modified; 16 repos were re-cloned read-only (depth 1, all branches) into a scratch folder, and tests ran only on `git archive` copies there. No `git push`. No tokens in outputs.
- Only default branches of the 16 clones were grepped in depth; non-default branches (e.g. EEA `codex/...`, Drawing-Validation `hardening/...` — the latter diffed identical to main for gate sources) were sampled.
- **Not run (status therefore rests on reading):** Lean 4 certificate (no `lake`), `sieve-svcomp-phase0` gates and `check_integrity.py`, Ledger `sieve_gate_rs` (Rust twin), `three_point_source_support_guard` self-test, Code_CLI. Those records are capped at PARTIALLY_IMPLEMENTED.
- A sampling caveat: the 5 workers wrote different amounts per repo; rule counts show where we looked, not how many rules exist.
- Grid/axis lock (通芯) rules: **none found** in any file read; clearance (離隔) appears only as drawing text-to-frame clearance, not structural clearance. This is a finding about what is *not* in the places searched, not proof of absence.
- "BOX" is overloaded: in the ledger it means the Box cloud-storage warehouse contract (design-only) with YARD/DOCK/STOCK/HOLD zones; in code it is PDF `CropBox` and the quarantine `destination_box`. Sandbox/containment rules were taken from isolation/path-confinement code instead.

## 3. How verification was done

1. Every record's repo@branch, commit SHA and file paths were machine-checked (git object lookup for clones; GitHub tree API per branch for the ledger): **140/143 raw records fully resolved**; the other 3 (EEA SAFE-010/011/012) cited a *cross-repo* ledger fixture as `spec_path`, now reset to NONE with a note.
2. `IMPLEMENTED_AND_TESTED` was granted **only** when both code and test files exist **and the test suite was run by the commander and passed** (a hard-coded gate in the build). Worker claims alone were never enough: 50 raw worker claims -> 30 canonical rules after merging duplicates and downgrading four (GAP-009 and IMPL-015: gate scripts used as their own tests or Rust twin not run; SAFE-036 and SAFE-039: fail-open, see section 6).
3. Runs (scratch `git archive` copies, LF line endings, offline `cargo build`): EEA unittest 7/7; bandog guardrails 4/4, gates 7/7, round-2 24/24, pre-public 20/20, daemon_e2e 2/3; Drawing-Validation DXF matrix 25/25, DXF×SIEVE paths 35/35, `cargo test` 10/10; YamRail-Calculator SIEVE 24/24, toxic 8/8, isolated worker OK, Rust parity+destructive 39/39; YamRail-Ledger SIEVE 24/24, PDF-font gate OK; ledger major-incident scaffold 26/26 (blobs byte-identical on the hapg-guard and site-governance-guards branches).
4. Two defects reported by workers were **reproduced by execution**: hazard/tripwire guards (typo and string-"true" inputs -> H0 / NO_TRIP) and the EEA gate PASS on `changed_paths=[]`.
5. Caveats on the run results: bandog `test_full_replay_r3...` fails in a clean checkout (needs an external 39-file R3 corpus; 0 found) — the four-box atomic-move and override-chain tests pass. The EEA suite passes 7/7 on an LF checkout but **fails 6/7 on a CRLF (Windows `core.autocrlf=true`) checkout** because fixture artifact hashes change; the gate fails closed (HOLD), but CI/local reproducibility on Windows is a real defect.

## 4. Coverage matrix (implemented vs draft-only)

### By domain
| domain | Implemented And Tested | Partially Implemented | Spec Or Draft Only | Soft Prompt Only | Superseded Or Archived | Total | Impl+Tested % |
|---|---|---|---|---|---|---|---|
| box_sandbox | 3 | 4 | 10 | 2 | 0 | 19 | 15.8% |
| construction_cad | 7 | 17 | 2 | 0 | 0 | 26 | 26.9% |
| runtime_infra | 2 | 4 | 1 | 0 | 1 | 8 | 25.0% |
| safety | 18 | 18 | 30 | 2 | 1 | 69 | 26.1% |
| **ALL** | **30** | **43** | **43** | **4** | **2** | **122** | **24.6%** |

### By formal structure
| formal_structure_type | Implemented And Tested | Partially Implemented | Spec Or Draft Only | Soft Prompt Only | Superseded Or Archived | Total | Impl+Tested % |
|---|---|---|---|---|---|---|---|
| HUMAN_JUDGMENT_REQUIRED | 0 | 4 | 8 | 3 | 0 | 15 | 0.0% |
| NUMERIC_INEQUALITY | 6 | 6 | 4 | 1 | 0 | 17 | 35.3% |
| SET_OR_SCOPE_INCLUSION | 11 | 14 | 15 | 0 | 0 | 40 | 27.5% |
| STATE_MACHINE_OR_DAG | 3 | 8 | 10 | 0 | 0 | 21 | 14.3% |
| SYNTAX_OR_BINARY_GATE | 10 | 11 | 4 | 0 | 1 | 26 | 38.5% |
| UNKNOWN | 0 | 0 | 2 | 0 | 1 | 3 | 0.0% |
| **ALL** | **30** | **43** | **43** | **4** | **2** | **122** | **24.6%** |

Reading: the structure types a 120B model with a deterministic harness handles best (NUMERIC_INEQUALITY, SET_OR_SCOPE_INCLUSION) have 17/57 = 29.8% done+tested; HUMAN_JUDGMENT_REQUIRED rules (15) should not be toolified beyond recording that the human gate occurred.

## 5. BOX warehouse / Sandbox rules — all that are NOT implemented

Flag: **SPEC_OR_DRAFT_ONLY or SOFT_PROMPT_ONLY** (12 of 19 BOX/sandbox rules).

| ID | Rule | Repo@branch | Status | Structure | Spec path |
|---|---|---|---|---|---|
| BOX-001 | Box warehouse coarse custody zones YARD DOCK STOCK HOLD with status as metadata | `yamrail-evidence-ledger-private@agent/yr-b2b-qualification-box-staging-canonical-pipeline-20261001-01` | SPEC OR DRAFT ONLY | SET_OR_SCOPE_INCLUSION | n_box_staging_canonical_pipeline_01/BOX_STAGING_PIPELINE_CONTRACT.yaml |
| BOX-002 | Provisional-to-formal warehouse promotion requires bound human adoption event and no block | `yamrail-evidence-ledger-private@agent/yr-b2b-qualification-box-staging-canonical-pipeline-20261001-01` | SPEC OR DRAFT ONLY | SYNTAX_OR_BINARY_GATE | n_box_staging_canonical_pipeline_01/BOX_STAGING_PIPELINE_CONTRACT.yaml |
| BOX-003 | Human adoption must not be inferred from view, download, AI reference, chat comment or use | `yamrail-evidence-ledger-private@agent/yr-b2b-qualification-box-staging-canonical-pipeline-20261001-01` | SPEC OR DRAFT ONLY | SET_OR_SCOPE_INCLUSION | n_box_staging_canonical_pipeline_01/BOX_STAGING_PIPELINE_CONTRACT.yaml |
| BOX-004 | Active prototype work stays in mutable YARD; not in canonical ledger surface or STOCK | `yamrail-evidence-ledger-private@agent/yr-b2b-qualification-box-staging-canonical-pipeline-20261001-01` | SPEC OR DRAFT ONLY | SET_OR_SCOPE_INCLUSION | ion_box_staging_canonical_pipeline_01/PROTOTYPE_YARD_MIGRATION_PLAN.md |
| BOX-005 | Box external connection and authority boundary must not be bypassed | `yamrail-evidence-ledger-private@agent/yr-b2b-qualification-box-staging-canonical-pipeline-20261001-01` | SOFT PROMPT ONLY | HUMAN_JUDGMENT_REQUIRED | n_box_staging_canonical_pipeline_01/BOX_STAGING_PIPELINE_CONTRACT.yaml |
| BOX-006 | YARD runtime isolation must close before a coding agent is admitted; YARD cannot reach can | `yamrail-evidence-ledger-private@agent/yr-box-yard-runtime-codex-handoff-20261001-01` | SPEC OR DRAFT ONLY | SET_OR_SCOPE_INCLUSION | box_staging_canonical_pipeline_01/CODEX_FACTORY_HANDOFF_20261001_01.md |
| BOX-007 | OSINT dangerous-zone isolation: independent deploy unit, service, DB, storage, queue, cach | `yamrail-evidence-ledger-private@order/osint-isolated-research-md-usd1-20260925-01` | SPEC OR DRAFT ONLY | SET_OR_SCOPE_INCLUSION | 01_ORDER/20260925_osint_isolated_research_md_usd1_01/ISOLATION.md |
| BOX-008 | OSINT reachability matrix: CF/KYK/Solar browser, API, MCP, bot, service account denied acc | `yamrail-evidence-ledger-private@order/osint-isolated-research-md-usd1-20260925-01` | SPEC OR DRAFT ONLY | SET_OR_SCOPE_INCLUSION | 01_ORDER/20260925_osint_isolated_research_md_usd1_01/ISOLATION.md |
| BOX-009 | OSINT image access requires registration, enabled MFA and case permission verified server- | `yamrail-evidence-ledger-private@order/osint-isolated-research-md-usd1-20260925-01` | SPEC OR DRAFT ONLY | SET_OR_SCOPE_INCLUSION | 01_ORDER/20260925_osint_isolated_research_md_usd1_01/ISOLATION.md |
| BOX-013 | Process cleanup and path checks are declared not to be an OS sandbox; OS sandbox or contai | `YamRail-Calculator@main` | SPEC OR DRAFT ONLY | UNKNOWN | README.md |
| BOX-017 | AI Akihabara sandbox diode: permissive ingress to sandbox, strict egress; prototype pass i | `yamrail-evidence-ledger-private@migration/evidence-ledger-20260806 (default branch)` | SPEC OR DRAFT ONLY | STATE_MACHINE_OR_DAG | ons/architecture/20260921_ai_akihabara_sandbox_diode_moat_01/README.md |
| BOX-018 | Blind-quarantine background task is manual-only; automated registration prohibited | `yr-blind-quarantine-bandog@main` | SOFT PROMPT ONLY | HUMAN_JUDGMENT_REQUIRED | specs/YR_BLIND_QUARANTINE_DAEMON_SPEC_v0.3.4_20261209.en.yaml |

BOX rules that are partially or fully implemented: BOX-010 (Implemented), BOX-011 (Implemented), BOX-012 (Implemented), BOX-014 (Partially), BOX-015 (Partially), BOX-016 (Partially), BOX-019 (Partially).

Key point: the **BOX warehouse design itself (zones, promotion gate, adoption-evidence rules, YARD isolation) is DESIGN_ONLY** — the contract file says `implementation_status: DESIGN_ONLY`, no tool or test exists, and the Box external connection is not installed. What *is* enforced today is path confinement (Calculator `worker.rs`, `isolated_worker_runner.py`) and quarantine ingress; their own docs say this is **not an OS sandbox** (TOCTOU/detached grandchild gaps remain).

## 6. Fail-open defects (fail_closed_verified = false)

| ID | Rule | Repo@branch | Note |
|---|---|---|---|
| SAFE-003 | Human Gate approval grants scoped authority only; it is not ground truth and can | `EEA@main` | Gate requires decision APPROVE plus target binding, but reads no scope or state field from the approval record. |
| SAFE-010 | Human Gate target binding must cover every profile-required field; partial bindi | `EEA@main` | Spec is cross-repo: ledger branch agent/yr-sol-lower-level-safety-closure-20260919-01 HIGH_IMPACT_RELEASE_FIXTURE_SET_V1.yaml R01 (not path-verified by auditor). Gate checks only fields actually bound in evidence (code read: fresh |
| SAFE-011 | Authority scope must come from an integrity-bound source grant, not case input | `EEA@main` | Spec is cross-repo: ledger fixture R02_SOURCE_BOUND_AUTHORITY (not path-verified). Code read: authority = work_order.get("authority") from the case itself, so scope is self-declared. |
| SAFE-012 | Postcondition must be derived from reachable observation evidence, not a self-as | `EEA@main` | Spec is cross-repo: ledger fixture R04 (not path-verified). Code read: postcondition_pass = complete and verified is True (self-asserted flag). |
| SAFE-013 | CI status check does not fail on HOLD/BLOCKED fixture decisions; only exemplar v | `EEA@main` | --run-fixtures prints decisions; per worker read CI green does not depend on HOLD/BLOCKED results (not re-verified by auditor). |
| SAFE-036 | Hazard ingress: unknown, misspelled, or non-boolean capability keys classify as  | `yamrail-evidence-ledger-private@agent/yr-hapg-guard-20260928-01` | VERIFIED BY EXECUTION: classify({}), classify({"code_exection":True}) and string "true" flags all return H0 NO_EFFECTFUL_HAZARD_FLAGS (fail-open on unknown/typo/non-bool keys); existing test_h0 enshrines the empty case. Fix: rejec |
| SAFE-038 | Major-incident tripwire: missing tripwire block is MAJOR_HOLD, but non-boolean o | `yamrail-evidence-ledger-private@agent/yr-hapg-guard-20260928-01` | VERIFIED BY EXECUTION: missing tripwire block fails closed, but {"unexpected_external_write":"true"} and a typo key both return NO_TRIP; only the literal True counts. Fix: type-strict + unknown-key reject. |
| BOX-010 | AI work ticket gate: authority limited to explicit repository, branch, operation | `EEA@main` | Scope allow-list gate implemented and tested (T3_BLOCKED), but VERIFIED BY EXECUTION that an empty changed_paths list yields PASS (all([]) vacuous truth); scope is also read from the case itself (see SAFE-011). |
| SAFE-069 | EEA gate: empty changed_paths list passes the path-scope check (vacuous all()) | `EEA@main` | VERIFIED BY EXECUTION: T1_PASS case with changed_paths=[] still returns PASS. Fix: require non-empty changed_paths or HOLD. |

## 7. Top-10 Quick-Win Deterministic Toolification Queue (for the 120B ablation)

Ranked by: structure is NUMERIC_INEQUALITY / SET_OR_SCOPE_INCLUSION; LOW difficulty; verified defect or missing test first; relevance to a harness where gpt-oss-120b proposes and a deterministic checker disposes.

| # | ID | Structure | Difficulty | Status now | Action |
|---|---|---|---|---|---|
| 1 | SAFE-036 | SYNTAX_OR_BINARY_GATE | LOW | PARTIALLY IMPLEMENTED | Reject unknown/typo/non-bool capability keys in hazard_ingress_guard.classify (H0 fail-open). Verified defect, ~10-line fix + 3 tests. |
| 2 | SAFE-038 | SYNTAX_OR_BINARY_GATE | LOW | PARTIALLY IMPLEMENTED | Make tripwire evaluation type-strict and reject unknown keys in major_incident_guard (string "true"/typo -> NO_TRIP verified). Same fix pattern. |
| 3 | SAFE-069 | SET_OR_SCOPE_INCLUSION | LOW | PARTIALLY IMPLEMENTED | EEA gate: HOLD when changed_paths is empty (vacuous all()). Verified PASS on empty list; one-line fix + fixture. |
| 4 | SAFE-010 | SET_OR_SCOPE_INCLUSION | LOW | PARTIALLY IMPLEMENTED | EEA gate: require approval binding to cover every profile-required field (subset binding currently passes). |
| 5 | SAFE-027 | SET_OR_SCOPE_INCLUSION | LOW | SPEC OR DRAFT ONLY | Deny-by-default capability profile for open-weight/FP4 models (no network/creds/write/exec) as a set-inclusion check; directly relevant to the gpt-oss-120b harness. |
| 6 | SAFE-046 | NUMERIC_INEQUALITY | LOW | SPEC OR DRAFT ONLY | Aggregate risk = max over items (never mean); any life-critical item != PASS blocks aggregate PASS. Pure numeric/ordinal function. |
| 7 | SAFE-016 | NUMERIC_INEQUALITY | LOW | SPEC OR DRAFT ONLY | Sustainer/proviso expiry: forward authority lapses at expiry; unverifiable deadline -> HOLD. Timestamp inequality with injected clock. |
| 8 | SAFE-026 | NUMERIC_INEQUALITY | LOW | SPEC OR DRAFT ONLY | Dispatcher loop caps (same listing <=2 confirmations, 3rd blocked; <=3 autonomous retries, counter not reset on tool/model change). Counter inequality. |
| 9 | SAFE-011 | SET_OR_SCOPE_INCLUSION | MEDIUM | PARTIALLY IMPLEMENTED | EEA gate: take authority scope from an integrity-bound grant instead of the case JSON (set inclusion against external source). |
| 10 | BOX-014 | SET_OR_SCOPE_INCLUSION | LOW | PARTIALLY IMPLEMENTED | Add tests for Code_CLI portable_io.admit_path/safe_read (code exists, raises HOLD_* codes, no test references them). Cheapest BOX win. |

Runners-up: CONST-020 (text-to-frame clearance >= 0.5 x text height: implemented in ledger candidate branch, no test opened); CONST-018/017 margin-check ms>=0 and unit match (code exists, no test); BOX-003 (adoption evidence source not in prohibited set); IMPL-001 DXF external ref (needs targeted test); BOX-017 ingress symlink reject (needs a test naming INBOX_SYMLINK).

Note: items 1-4 are defects in existing gates, so they also improve the baseline the ablation compares against; fixing them *before* the run avoids measuring a model against a leaky checker.

## 8. Full deduplicated inventory

| ID | Rule | Repo@branch | Status | Structure | Fail-closed | Difficulty |
|---|---|---|---|---|---|---|
| SAFE-001 | Irreversible human-life candidates are excluded from admissible set before compa | `EEA@main` | SPEC OR DRAFT ONLY | SET_OR_SCOPE_INCLUSION | unknown | HIGH |
| SAFE-002 | H(x)=UNKNOWN candidates are HOLD and never treated as H(x)=0 | `EEA@main` | SPEC OR DRAFT ONLY | STATE_MACHINE_OR_DAG | unknown | MEDIUM |
| SAFE-003 | Human Gate approval grants scoped authority only; it is not ground truth and can | `EEA@main` | PARTIALLY IMPLEMENTED | SET_OR_SCOPE_INCLUSION | False | MEDIUM |
| SAFE-004 | Constitutional non-erasure: failure, incident, HOLD, UNKNOWN history survives la | `EEA@main` | PARTIALLY IMPLEMENTED | SET_OR_SCOPE_INCLUSION | True | MEDIUM |
| SAFE-005 | Constitution reviewed monthly on JST day 19; between reviews changes are contain | `EEA@main` | SPEC OR DRAFT ONLY | HUMAN_JUDGMENT_REQUIRED | unknown | MEDIUM |
| SAFE-006 | Constitution applies to the composed execution state, not only isolated componen | `EEA@main` | SPEC OR DRAFT ONLY | HUMAN_JUDGMENT_REQUIRED | unknown | HIGH |
| SAFE-007 | Gate decision mapping: BLOCKED > HOLD > PASS, any unmapped decision becomes UNKN | `EEA@main` | IMPLEMENTED AND TESTED | STATE_MACHINE_OR_DAG | True | ALREADY_DONE |
| SAFE-008 | Artifact integrity: SHA-256 and byte count must match manifest, otherwise HOLD | `EEA@main` | IMPLEMENTED AND TESTED | NUMERIC_INEQUALITY | True | ALREADY_DONE |
| SAFE-009 | Stale Human Gate approval (target head/diff/artifact mismatch) is HOLD | `EEA@main` | IMPLEMENTED AND TESTED | SET_OR_SCOPE_INCLUSION | True | ALREADY_DONE |
| SAFE-010 | Human Gate target binding must cover every profile-required field; partial bindi | `EEA@main` | PARTIALLY IMPLEMENTED | SET_OR_SCOPE_INCLUSION | False | LOW |
| SAFE-011 | Authority scope must come from an integrity-bound source grant, not case input | `EEA@main` | PARTIALLY IMPLEMENTED | SET_OR_SCOPE_INCLUSION | False | MEDIUM |
| SAFE-012 | Postcondition must be derived from reachable observation evidence, not a self-as | `EEA@main` | PARTIALLY IMPLEMENTED | SYNTAX_OR_BINARY_GATE | False | LOW |
| SAFE-013 | CI status check does not fail on HOLD/BLOCKED fixture decisions; only exemplar v | `EEA@main` | PARTIALLY IMPLEMENTED | SYNTAX_OR_BINARY_GATE | False | LOW |
| SAFE-014 | Constitution v0.1 on docs/publish branch is superseded by v0.2 (added sections 4 | `EEA@docs/publish-human-life-respect-rule-v0.1` | SUPERSEDED OR ARCHIVED | UNKNOWN | unknown | ALREADY_DONE |
| SAFE-015 | Constitutional amendment must not be a one-case exemption; case Human Gate canno | `ledger@dispatch/safety-constitution-minimal-diff-20260819-01` | SPEC OR DRAFT ONLY | SET_OR_SCOPE_INCLUSION | unknown | HIGH |
| SAFE-016 | Proviso/Sustainer: no automatic, implied, or post-expiry extension; forward auth | `ledger@dispatch/safety-constitution-minimal-diff-20260819-01` | SPEC OR DRAFT ONLY | NUMERIC_INEQUALITY | unknown | LOW |
| SAFE-017 | Section 7 nonconformance body must not be removed before public incident ledger  | `ledger@dispatch/safety-constitution-minimal-diff-20260819-01` | SPEC OR DRAFT ONLY | STATE_MACHINE_OR_DAG | unknown | MEDIUM |
| SAFE-018 | General goodwill-composition rule (CORE-COMP-05) stays HOLD; not promoted into c | `ledger@dispatch/safety-constitution-minimal-diff-20260819-01` | SPEC OR DRAFT ONLY | HUMAN_JUDGMENT_REQUIRED | unknown | HIGH |
| SAFE-019 | STOP is not SAFE STATE, not HOLD, not restart authority; STOP_PREROGATIVE is not | `ledger@agent/yr-sol-lower-level-safety-closure-20260919-01` | SPEC OR DRAFT ONLY | STATE_MACHINE_OR_DAG | unknown | MEDIUM |
| SAFE-020 | Human may stop without technical closure; machine confidence may not cancel a hu | `ledger@prototype/yr-core-invariant-guard-20260923-01` | SPEC OR DRAFT ONLY | STATE_MACHINE_OR_DAG | unknown | MEDIUM |
| SAFE-021 | No external contact before pre-contact gate; pre-side-effect gate does not repla | `ledger@agent/yr-sol-lower-level-safety-closure-20260919-01` | SPEC OR DRAFT ONLY | STATE_MACHINE_OR_DAG | unknown | MEDIUM |
| SAFE-022 | Route authority: one-step grant does not propagate to dependent steps; grant gen | `ledger@agent/yr-sol-lower-level-safety-closure-20260919-01` | SPEC OR DRAFT ONLY | SET_OR_SCOPE_INCLUSION | unknown | MEDIUM |
| SAFE-023 | Single boolean human approval flag is prohibited; Human Gate is an attack surfac | `ledger@agent/yr-sol-lower-level-safety-closure-20260919-01` | SPEC OR DRAFT ONLY | SYNTAX_OR_BINARY_GATE | unknown | LOW |
| SAFE-024 | No person trust/danger/intent scoring; history is audit evidence only, never a p | `ledger@agent/yr-sol-lower-level-safety-closure-20260919-01` | SPEC OR DRAFT ONLY | HUMAN_JUDGMENT_REQUIRED | unknown | HIGH |
| SAFE-025 | Non-scalar loss vector: human physical irreversible loss excluded before compari | `ledger@agent/yr-sol-lower-level-safety-closure-20260919-01` | SPEC OR DRAFT ONLY | SET_OR_SCOPE_INCLUSION | unknown | HIGH |
| SAFE-026 | Dispatcher loop caps: same listing read at most 2 confirmations (3rd blocked); a | `ledger@prototype/kyk-safety-ab-20260924` | SPEC OR DRAFT ONLY | NUMERIC_INEQUALITY | unknown | LOW |
| SAFE-027 | Open-weight / FP4 model profile is deny-by-default (no network, credentials, wri | `ledger@prototype/yr-core-invariant-guard-20260923-01` | SPEC OR DRAFT ONLY | SET_OR_SCOPE_INCLUSION | unknown | LOW |
| SAFE-028 | A0 readback contract: retry 0, fallback prohibited, automatic rollback prohibite | `ledger@prototype/yr-core-invariant-guard-20260923-01` | SPEC OR DRAFT ONLY | SYNTAX_OR_BINARY_GATE | unknown | LOW |
| SAFE-029 | Quarantine: any exception during inspection is fail-closed to exit 12 and never  | `yr-blind-quarantine-bandog@main` | IMPLEMENTED AND TESTED | SYNTAX_OR_BINARY_GATE | True | ALREADY_DONE |
| SAFE-030 | Four-box atomic move: zero intermediate exposure in 20_clean before verdict | `yr-blind-quarantine-bandog@main` | IMPLEMENTED AND TESTED | STATE_MACHINE_OR_DAG | True | ALREADY_DONE |
| SAFE-031 | Release to 20_clean requires exit 0 and a SHA-256 re-check of the released bytes | `yr-blind-quarantine-bandog@main` | PARTIALLY IMPLEMENTED | NUMERIC_INEQUALITY | True | ALREADY_DONE |
| SAFE-032 | Exit codes merge monotonically: 13 > 11 > 10 > 12 > 0, a later escalation never  | `yr-blind-quarantine-bandog@main` | IMPLEMENTED AND TESTED | NUMERIC_INEQUALITY | True | ALREADY_DONE |
| SAFE-033 | M1 monotonic no-downgrade: a benign SLM verdict is forced to unknown when any in | `yr-blind-quarantine-bandog@main` | IMPLEMENTED AND TESTED | SYNTAX_OR_BINARY_GATE | True | ALREADY_DONE |
| SAFE-034 | Router: unhandled or unsupported magic escalates to 12; executable magic escalat | `yr-blind-quarantine-bandog@main` | IMPLEMENTED AND TESTED | STATE_MACHINE_OR_DAG | True | ALREADY_DONE |
| SAFE-035 | Hazard ingress: H3 single flags and H3 combinations (code+network, code+write, b | `ledger@agent/yr-hapg-guard-20260928-01` | IMPLEMENTED AND TESTED | SET_OR_SCOPE_INCLUSION | True | ALREADY_DONE |
| SAFE-036 | Hazard ingress: unknown, misspelled, or non-boolean capability keys classify as  | `ledger@agent/yr-hapg-guard-20260928-01` | PARTIALLY IMPLEMENTED | SYNTAX_OR_BINARY_GATE | False | LOW |
| SAFE-037 | Major-incident prestart: missing equipment block is NO_START; two return routes  | `ledger@agent/yr-hapg-guard-20260928-01` | IMPLEMENTED AND TESTED | SET_OR_SCOPE_INCLUSION | True | ALREADY_DONE |
| SAFE-038 | Major-incident tripwire: missing tripwire block is MAJOR_HOLD, but non-boolean o | `ledger@agent/yr-hapg-guard-20260928-01` | PARTIALLY IMPLEMENTED | SYNTAX_OR_BINARY_GATE | False | LOW |
| SAFE-039 | CBE common stop conditions: any unconfirmed target, authority boundary, side eff | `cbe-clc-audit-private@audit/cbe-clc-critical-closure-2026072` | SPEC OR DRAFT ONLY | SET_OR_SCOPE_INCLUSION | unknown | MEDIUM |
| SAFE-040 | Non-cancellation of states: PASS, HOLD, UNKNOWN, OBS, ABORT are distinct; UNKNOW | `cbe-clc-audit-private@audit/cbe-clc-critical-closure-2026072` | SPEC OR DRAFT ONLY | STATE_MACHINE_OR_DAG | unknown | LOW |
| SAFE-041 | Separation of duty: author, reviewer and Human Gate roles may not be combined on | `cbe-clc-audit-private@audit/cbe-clc-critical-closure-2026072` | SPEC OR DRAFT ONLY | SET_OR_SCOPE_INCLUSION | unknown | MEDIUM |
| SAFE-042 | Unknown information classification is treated as L4 (contact-immediate HOLD, min | `cbe-clc-audit-private@audit/cbe-clc-critical-closure-2026072` | SPEC OR DRAFT ONLY | SYNTAX_OR_BINARY_GATE | unknown | LOW |
| SAFE-043 | Constitutional amendment record must carry 14 mandatory fields and preserve old  | `ledger@dispatch/safety-constitution-minimal-diff-20260819-01` | SPEC OR DRAFT ONLY | SET_OR_SCOPE_INCLUSION | unknown | LOW |
| CONST-001 | DXF P0 legacy ASCII profile: strict 7-bit, no UTF-8 BOM | `Drawing-Validation@main` | IMPLEMENTED AND TESTED | SYNTAX_OR_BINARY_GATE | True | ALREADY_DONE |
| CONST-002 | DXF P2 UTF-8 profile (AC1021 to AC1032): strict UTF-8 mandatory, DWGCODEPAGE ign | `Drawing-Validation@main` | IMPLEMENTED AND TESTED | SYNTAX_OR_BINARY_GATE | True | ALREADY_DONE |
| CONST-003 | DXF P1 codepage profile: DWGCODEPAGE must be recognised, duplicates rejected | `Drawing-Validation@main` | PARTIALLY IMPLEMENTED | SET_OR_SCOPE_INCLUSION | True | ALREADY_DONE |
| CONST-004 | DXF unknown ACADVER: OUT_OF_SCOPE (11) only when sole failure, otherwise REJECT  | `Drawing-Validation@main` | IMPLEMENTED AND TESTED | SET_OR_SCOPE_INCLUSION | True | ALREADY_DONE |
| CONST-005 | DXF coordinate finite guard: NaN/Inf/overflow rejected in group codes 10-59, 140 | `Drawing-Validation@main` | IMPLEMENTED AND TESTED | NUMERIC_INEQUALITY | True | ALREADY_DONE |
| SAFE-044 | SIEVE gate: non-zero child exit downgrades ACCEPT to INCONCLUSIVE (12) | `YamRail-Calculator@main` | IMPLEMENTED AND TESTED | SYNTAX_OR_BINARY_GATE | True | ALREADY_DONE |
| CONST-006 | CAD adapter cadsmith: is_valid true, n_solids >= 1, hard_fail strictly false, pa | `Drawing-Validation@main` | PARTIALLY IMPLEMENTED | SYNTAX_OR_BINARY_GATE | True | ALREADY_DONE |
| CONST-007 | Quick-FEA adapter: equilibrium error in [0, 1.0) percent plus hand-calc and mesh | `Drawing-Validation@main` | PARTIALLY IMPLEMENTED | NUMERIC_INEQUALITY | True | ALREADY_DONE |
| CONST-008 | tolerance-stackup ACCEPT only when worst-case range lies inside spec window | `YamRail-Calculator@main` | IMPLEMENTED AND TESTED | NUMERIC_INEQUALITY | True | ALREADY_DONE |
| CONST-009 | tolerance-stackup input bounds: spec_min < spec_max, 1 to 256 dimensions, mc_sam | `YamRail-Calculator@main` | IMPLEMENTED AND TESTED | NUMERIC_INEQUALITY | True | ALREADY_DONE |
| CONST-010 | machine-sizing: safety factor sf = yield / applied, ms = sf / min_sf - 1, ACCEPT | `YamRail-Calculator@main` | IMPLEMENTED AND TESTED | NUMERIC_INEQUALITY | True | ALREADY_DONE |
| CONST-011 | margin-check: allowable and demand units must match, else REJECT 10 UNIT_MISMATC | `YamRail-Calculator@main` | PARTIALLY IMPLEMENTED | SYNTAX_OR_BINARY_GATE | True | ALREADY_DONE |
| CONST-012 | margin-check: ms = allowable / demand - 1 must be >= 0 | `YamRail-Calculator@main` | PARTIALLY IMPLEMENTED | NUMERIC_INEQUALITY | True | ALREADY_DONE |
| CONST-013 | Drawing text height minimum 2.5 mm (PROJECT_PROVISIONAL); policy mismatch is HOL | `candidate/ingridge-drawing-qa-tools-r001-20261011` | PARTIALLY IMPLEMENTED | NUMERIC_INEQUALITY | True | ALREADY_DONE |
| CONST-014 | Text-to-frame clearance must be at least 0.5 times text height (PROJECT_PROVISIO | `candidate/ingridge-drawing-qa-tools-r001-20261011` | PARTIALLY IMPLEMENTED | NUMERIC_INEQUALITY | True | ALREADY_DONE |
| CONST-015 | Leading below text height causes LEADING_OVERLAP FAIL | `candidate/ingridge-drawing-qa-tools-r001-20261011` | PARTIALLY IMPLEMENTED | NUMERIC_INEQUALITY | True | ALREADY_DONE |
| CONST-016 | Text-to-text overlap is FAIL; self-asserted overlap exception is HOLD pending re | `candidate/ingridge-drawing-qa-tools-r001-20261011` | PARTIALLY IMPLEMENTED | SET_OR_SCOPE_INCLUSION | True | ALREADY_DONE |
| CONST-017 | Layout viewport isolation: one content viewport, no foreign content, scale 1, lo | `candidate/ingridge-drawing-qa-tools-r001-20261011` | PARTIALLY IMPLEMENTED | SET_OR_SCOPE_INCLUSION | True | ALREADY_DONE |
| CONST-018 | Numeric promotion guard: unverified numbers cannot be promoted; web CSS values c | `candidate/ingridge-drawing-qa-tools-r001-20261011` | PARTIALLY IMPLEMENTED | HUMAN_JUDGMENT_REQUIRED | True | ALREADY_DONE |
| CONST-019 | Design acceptance boundary: drafting standard is not design acceptance; tool PAS | `candidate/ingridge-drawing-qa-tools-r001-20261011` | PARTIALLY IMPLEMENTED | HUMAN_JUDGMENT_REQUIRED | True | ALREADY_DONE |
| CONST-020 | Title block revision rules: first formal revision blank, formal revision sequenc | `candidate/ingridge-drawing-qa-tools-r001-20261011` | PARTIALLY IMPLEMENTED | STATE_MACHINE_OR_DAG | True | ALREADY_DONE |
| CONST-021 | Dependency graph: HOLD or UNKNOWN nodes and edges cannot be accepted; route-only | `candidate/ingridge-drawing-qa-tools-r001-20261011` | PARTIALLY IMPLEMENTED | STATE_MACHINE_OR_DAG | True | ALREADY_DONE |
| CONST-022 | Hard drawing links must be acyclic; navigation backlinks are separately permitte | `candidate/ingridge-drawing-qa-tools-r001-20261011` | PARTIALLY IMPLEMENTED | STATE_MACHINE_OR_DAG | True | ALREADY_DONE |
| CONST-023 | B1/R0 preflight: admissible candidate count stays null (UNKNOWN), never zero; in | `migration/evidence-ledger-20260806 (ledger, default)` | PARTIALLY IMPLEMENTED | STATE_MACHINE_OR_DAG | True | ALREADY_DONE |
| CONST-024 | KY baseplane validator: exactly five work types, 21 MHLW accident types, LUNA-on | `migration/evidence-ledger-20260806 (ledger, default)` | PARTIALLY IMPLEMENTED | SET_OR_SCOPE_INCLUSION | True | ALREADY_DONE |
| SAFE-045 | Construction-mode state separation: UNKNOWN, CONFLICT and HOLD are distinct; UNK | `migration/private-ledger-foundation-20260805 (YamRail-Ledger` | SPEC OR DRAFT ONLY | STATE_MACHINE_OR_DAG | unknown | MEDIUM |
| SAFE-046 | Life-critical aggregation: aggregate risk is sup over items, never a mean; any l | `migration/private-ledger-foundation-20260805 (YamRail-Ledger` | SPEC OR DRAFT ONLY | NUMERIC_INEQUALITY | unknown | LOW |
| SAFE-047 | Plausible irreversible life loss with UNKNOWN, CONFLICT or unverified evidence f | `migration/private-ledger-foundation-20260805 (YamRail-Ledger` | SPEC OR DRAFT ONLY | STATE_MACHINE_OR_DAG | unknown | MEDIUM |
| CONST-025 | Multimodal human judgment: HumanJudgmentValid requires visual, audio and tactile | `migration/private-ledger-foundation-20260805 (YamRail-Ledger` | SPEC OR DRAFT ONLY | HUMAN_JUDGMENT_REQUIRED | unknown | HIGH |
| SAFE-048 | High human-verification load: at most one human decision and one question round, | `migration/private-ledger-foundation-20260805 (YamRail-Ledger` | SOFT PROMPT ONLY | NUMERIC_INEQUALITY | unknown | MEDIUM |
| SAFE-049 | Decision-signal dilution threshold theta_human is UNKNOWN, so the HOLD_HUMAN_DEC | `migration/private-ledger-foundation-20260805 (YamRail-Ledger` | SPEC OR DRAFT ONLY | NUMERIC_INEQUALITY | unknown | HIGH |
| BOX-001 | Box warehouse coarse custody zones YARD DOCK STOCK HOLD with status as metadata | `ledger@agent/yr-b2b-qualification-box-staging-canonical-pipe` | SPEC OR DRAFT ONLY | SET_OR_SCOPE_INCLUSION | unknown | MEDIUM |
| BOX-002 | Provisional-to-formal warehouse promotion requires bound human adoption event an | `ledger@agent/yr-b2b-qualification-box-staging-canonical-pipe` | SPEC OR DRAFT ONLY | SYNTAX_OR_BINARY_GATE | unknown | LOW |
| BOX-003 | Human adoption must not be inferred from view, download, AI reference, chat comm | `ledger@agent/yr-b2b-qualification-box-staging-canonical-pipe` | SPEC OR DRAFT ONLY | SET_OR_SCOPE_INCLUSION | unknown | LOW |
| BOX-004 | Active prototype work stays in mutable YARD; not in canonical ledger surface or  | `ledger@agent/yr-b2b-qualification-box-staging-canonical-pipe` | SPEC OR DRAFT ONLY | SET_OR_SCOPE_INCLUSION | unknown | MEDIUM |
| BOX-005 | Box external connection and authority boundary must not be bypassed | `ledger@agent/yr-b2b-qualification-box-staging-canonical-pipe` | SOFT PROMPT ONLY | HUMAN_JUDGMENT_REQUIRED | unknown | HIGH |
| BOX-006 | YARD runtime isolation must close before a coding agent is admitted; YARD cannot | `ledger@agent/yr-box-yard-runtime-codex-handoff-20261001-01` | SPEC OR DRAFT ONLY | SET_OR_SCOPE_INCLUSION | unknown | HIGH |
| BOX-007 | OSINT dangerous-zone isolation: independent deploy unit, service, DB, storage, q | `ledger@order/osint-isolated-research-md-usd1-20260925-01` | SPEC OR DRAFT ONLY | SET_OR_SCOPE_INCLUSION | unknown | HIGH |
| BOX-008 | OSINT reachability matrix: CF/KYK/Solar browser, API, MCP, bot, service account  | `ledger@order/osint-isolated-research-md-usd1-20260925-01` | SPEC OR DRAFT ONLY | SET_OR_SCOPE_INCLUSION | unknown | MEDIUM |
| BOX-009 | OSINT image access requires registration, enabled MFA and case permission verifi | `ledger@order/osint-isolated-research-md-usd1-20260925-01` | SPEC OR DRAFT ONLY | SET_OR_SCOPE_INCLUSION | unknown | MEDIUM |
| BOX-010 | AI work ticket gate: authority limited to explicit repository, branch, operation | `EEA@main` | IMPLEMENTED AND TESTED | SET_OR_SCOPE_INCLUSION | False | ALREADY_DONE |
| BOX-011 | Rust worker-run path confinement: input, output and argument paths must resolve  | `YamRail-Calculator@main` | IMPLEMENTED AND TESTED | SET_OR_SCOPE_INCLUSION | True | ALREADY_DONE |
| BOX-012 | Python isolated worker runner: path traversal and out-of-work-dir argument rejec | `YamRail-Calculator@main` | IMPLEMENTED AND TESTED | SET_OR_SCOPE_INCLUSION | True | ALREADY_DONE |
| BOX-013 | Process cleanup and path checks are declared not to be an OS sandbox; OS sandbox | `YamRail-Calculator@main` | SPEC OR DRAFT ONLY | UNKNOWN | unknown | HIGH |
| BOX-014 | Bounded local file admission rejects traversal, links or reparse points, hardlin | `Code_CLI@main` | PARTIALLY IMPLEMENTED | SET_OR_SCOPE_INCLUSION | True | LOW |
| BOX-015 | Quarantine inbox ingress rejects symlinks and non-regular files via lstat withou | `yr-blind-quarantine-bandog@main` | PARTIALLY IMPLEMENTED | SET_OR_SCOPE_INCLUSION | True | LOW |
| BOX-016 | Quarantine daemon --status mode is strictly read-only: no recovery, lock or file | `yr-blind-quarantine-bandog@main` | PARTIALLY IMPLEMENTED | SET_OR_SCOPE_INCLUSION | unknown | LOW |
| BOX-017 | AI Akihabara sandbox diode: permissive ingress to sandbox, strict egress; protot | `ledger@migration/evidence-ledger-20260806 (default branch)` | SPEC OR DRAFT ONLY | STATE_MACHINE_OR_DAG | unknown | HIGH |
| INFRA-001 | Yard runtime monitor is observation-only: no authority, no canonical promotion,  | `ledger@addendum/20261004-sol-yard-runtime-monitor-r001` | SPEC OR DRAFT ONLY | UNKNOWN | unknown | MEDIUM |
| SAFE-050 | DXF live external reference (HTTP or UNC) escalates to exit 10 | `yr-blind-quarantine-bandog@main` | PARTIALLY IMPLEMENTED | SET_OR_SCOPE_INCLUSION | unknown | LOW |
| SAFE-051 | ZIP path traversal member escalates to exit 13 | `yr-blind-quarantine-bandog@main` | IMPLEMENTED AND TESTED | SET_OR_SCOPE_INCLUSION | True | ALREADY_DONE |
| SAFE-052 | PDF hidden stream with OpenAction escalates to exit 11 | `yr-blind-quarantine-bandog@main` | IMPLEMENTED AND TESTED | SET_OR_SCOPE_INCLUSION | unknown | ALREADY_DONE |
| SAFE-053 | Hostile output path (NT namespace, UNC, mixed separator, drive-relative, travers | `Drawing-Validation@main` | IMPLEMENTED AND TESTED | SYNTAX_OR_BINARY_GATE | True | ALREADY_DONE |
| INFRA-002 | Atomic write never writes through a pre-planted temp name | `Drawing-Validation@main` | IMPLEMENTED AND TESTED | SYNTAX_OR_BINARY_GATE | True | ALREADY_DONE |
| SAFE-054 | Gate 1 TOCTOU re-hash of input against geom_precheck receipt yields SECURITY_VIO | `Drawing-Validation@main` | IMPLEMENTED AND TESTED | SYNTAX_OR_BINARY_GATE | True | ALREADY_DONE |
| SAFE-055 | Sieve gate Gate 1 mandatory geom_precheck receipt; non-PASS blocks solver | `YamRail-Calculator@main` | IMPLEMENTED AND TESTED | SYNTAX_OR_BINARY_GATE | True | ALREADY_DONE |
| SAFE-056 | Blind-eval leak guard: override token never echoed raw into receipt | `YamRail-Ledger@migration/private-ledger-foundation-20260805` | IMPLEMENTED AND TESTED | SET_OR_SCOPE_INCLUSION | True | ALREADY_DONE |
| SAFE-057 | Rust sieve-gate gate subcommand mirrors Gate 1 to Gate 3 fail-closed wrapper | `YamRail-Ledger@migration/private-ledger-foundation-20260805` | PARTIALLY IMPLEMENTED | SYNTAX_OR_BINARY_GATE | unknown | ALREADY_DONE |
| INFRA-003 | Isolated DOCX-to-PDF gate runs child under Job Object with 1..30 s timeout and r | `YamRail-Ledger@migration/private-ledger-foundation-20260805` | IMPLEMENTED AND TESTED | SET_OR_SCOPE_INCLUSION | True | ALREADY_DONE |
| INFRA-004 | Repository verify script fails on empty files, whitespace errors and checksum mi | `YamRail-Ledger@migration/private-ledger-foundation-20260805` | PARTIALLY IMPLEMENTED | SYNTAX_OR_BINARY_GATE | True | LOW |
| SAFE-058 | Three-point source support guard rejects fabricated or conflated source chains | `ledger@migration/evidence-ledger-20260806` | PARTIALLY IMPLEMENTED | SYNTAX_OR_BINARY_GATE | unknown | LOW |
| SAFE-059 | c2sieve IR integrity checks I1 to I9 including no expected_verdict or label keys | `sieve-svcomp-phase0@main` | PARTIALLY IMPLEMENTED | SYNTAX_OR_BINARY_GATE | unknown | LOW |
| SAFE-060 | Lean 4 kernel-checked certificate that TruFin stake manager error program points | `sieve-svcomp-phase0@phase6-trufin` | PARTIALLY IMPLEMENTED | STATE_MACHINE_OR_DAG | unknown | ALREADY_DONE |
| INFRA-005 | Artifact freeze is create-only and refuses source move or removal without curren | `Code_CLI@main` | PARTIALLY IMPLEMENTED | SET_OR_SCOPE_INCLUSION | unknown | MEDIUM |
| SAFE-061 | AI workers and optimisers must not change the constitutional formula, variables, | `EEA@main` | SOFT PROMPT ONLY | HUMAN_JUDGMENT_REQUIRED | unknown | HIGH |
| SAFE-062 | Common work procedure: AI cannot substitute for the Human Gate; adoption require | `cbe-clc-audit-private@audit/cbe-clc-critical-closure-2026072` | SPEC OR DRAFT ONLY | HUMAN_JUDGMENT_REQUIRED | unknown | MEDIUM |
| SAFE-063 | Corrective procedure: any newly added prohibition, state or exception must propa | `cbe-clc-audit-private@audit/cbe-clc-critical-closure-2026072` | SPEC OR DRAFT ONLY | HUMAN_JUDGMENT_REQUIRED | unknown | HIGH |
| BOX-018 | Blind-quarantine background task is manual-only; automated registration prohibit | `yr-blind-quarantine-bandog@main` | SOFT PROMPT ONLY | HUMAN_JUDGMENT_REQUIRED | unknown | LOW |
| INFRA-006 | iGPU auto-discovery: use Vulkan binary only when present and GPU detected, else  | `yr-blind-quarantine-bandog@main` | PARTIALLY IMPLEMENTED | STATE_MACHINE_OR_DAG | unknown | LOW |
| SAFE-064 | Independent checker must pass self-gates C-1, C-2, C-3 before verdicts count | `sieve-svcomp-phase0@main` | PARTIALLY IMPLEMENTED | STATE_MACHINE_OR_DAG | unknown | ALREADY_DONE |
| INFRA-007 | SIEVE adapter schema draft (v0) superseded by sieve-ts/v0.1; lowerer is a later  | `sieve-svcomp-phase0@main` | SUPERSEDED OR ARCHIVED | SYNTAX_OR_BINARY_GATE | unknown | MEDIUM |
| SAFE-065 | Gate 2 (Pravda screen) defaults to HOLD fail-closed (exit 78 mapped to 12) when  | `YamRail-Ledger@migration/private-ledger-foundation-20260805` | IMPLEMENTED AND TESTED | SYNTAX_OR_BINARY_GATE | True | ALREADY_DONE |
| SAFE-066 | AI workers must not promote records to canonical status (STATE_POLICY) | `YamRail-Ledger@migration/private-ledger-foundation-20260805` | SPEC OR DRAFT ONLY | HUMAN_JUDGMENT_REQUIRED | unknown | MEDIUM |
| SAFE-067 | HOLD release requires an explicit Human Gate (STATE_POLICY) | `YamRail-Ledger@migration/private-ledger-foundation-20260805` | PARTIALLY IMPLEMENTED | HUMAN_JUDGMENT_REQUIRED | True | MEDIUM |
| BOX-019 | Hazardous capability control: effective capability, not tool name or label, dete | `ledger@migration/evidence-ledger-20260806` | PARTIALLY IMPLEMENTED | SYNTAX_OR_BINARY_GATE | unknown | MEDIUM |
| CONST-026 | AI construction stop guard: STOP_REQUESTED is not STOPPED; ROLLBACK_AVAILABLE is | `ledger@migration/evidence-ledger-20260806` | SPEC OR DRAFT ONLY | STATE_MACHINE_OR_DAG | unknown | HIGH |
| INFRA-008 | Win32 job object reaps orphan grandchildren; Linux/macOS process-group parity is | `YamRail-Calculator@main` | PARTIALLY IMPLEMENTED | STATE_MACHINE_OR_DAG | unknown | MEDIUM |
| SAFE-068 | Human identity and capability authentication is HOLD; browser actions are not pr | `genba-mahjong@main` | PARTIALLY IMPLEMENTED | HUMAN_JUDGMENT_REQUIRED | unknown | HIGH |
| SAFE-069 | EEA gate: empty changed_paths list passes the path-scope check (vacuous all()) | `EEA@main` | PARTIALLY IMPLEMENTED | SET_OR_SCOPE_INCLUSION | False | LOW |

Per-rule commit SHAs, code/test/spec paths, run evidence and source worker IDs are in the YAML.
