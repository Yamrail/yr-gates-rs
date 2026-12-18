# CIEP P018 Research Prototype — MCAF-Fleet Reference (`HOLD`)

- **Governance State**: `verdict: HOLD` | `sieve_verdict: GO_HOLD` | `human_review_required: true` | `canonical: false` | `production_integration_authorized: false` | `hold_release_authorized: false` | `authority_effect: NONE` | `d01_d06_adoption: HUMAN_HOLD`
- **Canonical Source**: [`Yamrail/ingridge-gen-os`](https://github.com/Yamrail/ingridge-gen-os) at commit `8a33c241b50a9368f9f3eff752779892e9a712ca` (tag `v0.2.0-ciep-p018-hold`), path `prototypes/yr-ciep-p018/` (`SHA256SUMS` SHA-256: `677502e03b89bf96e06e8877096f4edcb21833b227351166e9b7d2a70206dec2`, 22 files).
- **Zero-Dependency Rust Core**: `std` only, `#![forbid(unsafe_code)]`, `cargo fmt --check` / `cargo clippy --all-targets --offline -- -D warnings` / `cargo test --release --offline` (**43 / 43 PASS**, 0 warnings, 4/4 mutants killed, F01–F14 hardened).

## MCAF-Fleet Verification Summary (Read-Only Shadow Replay)
- **Step 5 MCAF-Fleet Shadow Replay** (against `router_step.jsonl` 4,452 transitions + `genka.jsonl` 1,000 integer cases + `ablation_runs/*` 175 files):
  - **5,761 / 5,761** real observations indexed (`26` Works -> `5,595` distinct Executions).
  - **Source Noninterference**: `0` files mutated, router transition sequence 100% identical, GENKA `u64` integer values 100% invariant.
  - **Fail-Closed Quarantine**: `0` silent `VERIFIED_PASS` leaks across `196` `BOGUS` + `995` `HOLD_GENKA_*` cases; all unmapped real vocabularies faithfully quarantined as `UNKNOWN`.
  - **Deterministic Replay**: 2 independent runs yielded bit-identical `dump_hash` (`bbf9b96454e4fa5d7c2c0e166c1cd1567a0b44113e97c5f8d339b45492b98627`, `266.8 ms`).
- **F01 Scaling (`n=400` revisions on 1 entity)**: `79,800 → 399` conflicts (**200x**), `28,152.4 ms → 8.819 ms` (**3,192x**), `21.76 MB → 0.56 MB` (**39.1x**).
- **1.2M Dirty Real-Corpus Stress**: `1,207,343` heterogeneous public records (`28,210.6 rec/s`, Peak RSS `4,051.28 MB`, 0 panics, 0 authority amplification, 0 silent DENY loss, 0 forged PASS; zero raw third-party corpora redistributed).

## Remaining Blockers (`BLOCKER-01..04`)
1. **BLOCKER-01 (GOVERNANCE)**: Human Gate sign-off on `D01–D06` canonical adoption and explicit `HOLD` release.
2. **BLOCKER-02 (J-AISI §3.6 / GAP-01)**: Implement Ed25519 caller authentication (`SignedIngressEnvelope` / `IngressVerifier`).
3. **BLOCKER-03 (J-AISI §3.11.2 / GAP-03)**: Wire read-only `CiepAdvisorySignal` consumption into upstream control planes (`FactoryGate` / `MCAF Router`) while keeping `authority_effect=NONE`.
4. **BLOCKER-04 (ADAPTER VOCABULARY)**: Human Gate approval of `ADAPTER_CONTRACT_DRAFT_20261218.yaml` before promoting unmapped real `raw_state` values out of `UNKNOWN`.
