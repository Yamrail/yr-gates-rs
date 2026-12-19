# CIEP P018 Research Prototype — MCAF-Fleet Reference (`HOLD`)

> **Language Policy**: English is the **primary / authoritative** version. Japanese text is provided as a **secondary, non-authoritative** reference. If any discrepancy exists between English and Japanese, **English prevails** until reconciled.
>
> **言語ポリシー**：英語が**正本（authoritative）**であり、日本語は**副次的な参考訳（non-authoritative）**です。英日間に齟齬がある場合は、整合が取れるまで英語を優先します。

---

## 1. Governance State & Canonical Source / ガバナンス状態・正本参照

- **Governance State (EN)**: `verdict: HOLD` | `sieve_verdict: GO_HOLD` | `ivv_verdict: PARTIALLY_VERIFIED` | `human_review_required: true` | `canonical_production_status: false` | `production_integration_authorized: false` | `hold_release_authorized: false` | `authority_effect: NONE` | `d01_d06_adoption: HUMAN_HOLD` | `adaptive_routing_decision: DO_NOT_IMPLEMENT_SINGLE_PATH_ONLY` | `atg_theorem_claim: NOT_APPLICABLE`
- **ガバナンス状態 (JA)**: `HOLD` / Sieve: `GO_HOLD` / IV&V: `PARTIALLY_VERIFIED` / 人手ゲート必須 / 権限影響なし / 適応ルーティング不採用 / ATG 定理非適用
- **Historical HOLD Baseline (`X09`)**: [`Yamrail/ingridge-gen-os`](https://github.com/Yamrail/ingridge-gen-os/commit/d2dd5665531e94fe78cbd8a129c2c95578dec86d) at commit `d2dd5665531e94fe78cbd8a129c2c95578dec86d` (tag `v0.2.0-ciep-p018-hold-r2`), path `prototypes/yr-ciep-p018/` (`SHA256SUMS` SHA-256: `f9c346171b7d6655dafb8b169b9e07bf6ea82b2dac4e29af5c6124a9defe8028`, 46 files; core 22-file crate manifest `677502e03b89bf96e06e8877096f4edcb21833b227351166e9b7d2a70206dec2` unchanged).
- **Current Canonical Reference (`X09`)**: [`Yamrail/ingridge-gen-os`](https://github.com/Yamrail/ingridge-gen-os/commit/e9d05cdbce06472a41032bd07c7760f7dd06c860) at commit `e9d05cdbce06472a41032bd07c7760f7dd06c860`, path `prototypes/yr-ciep-p018/` (`SHA256SUMS` SHA-256: `6ed418371dcacde7fba76e03e2639824ea44101731bdc06ba84ca4264c651e2b`, 61 files including R002 fracture & R003/R004 UPS evidence).
- **Zero-Dependency Rust Core**: `std` only, `#![forbid(unsafe_code)]`, `cargo fmt --check` / `cargo clippy --all-targets --offline -- -D warnings` / `cargo test --release --offline` (**43 / 43 PASS**, 0 warnings, 4/4 mutants killed, F01–F14 hardened).

---

## 2. Boundary Statement / 境界サマリ

- **English (Primary)**:  
  Common-index optimization is strong on concentrated retries, hot-key spikes, and bursty event/telemetry ingestion (e.g., disaster/river monitoring bursts), while sparse/distributed workloads are dominated by mandatory boundary-validation fixed costs (`~5.24–5.60 us/record` in Group D; `~16.2 us/record` in MCAF 5,761-obs run).
- **日本語（副次参考）**:  
  共通添字最適化は集中リトライ・ホットキー急増・突発イベント／テレメトリ取込（例：防災・河川監視のバースト）に強く、疎／分散ワークロードでは必須の境界検証固定費（Group D で約 `5.24–5.60 us/件`、MCAF 5,761 件計測で約 `16.2 us/件`）が支配的となる。

---

## 3. 46-Cell Multi-Regime Breakeven & MCAF-Fleet IV&V Summary

Same-machine host: `Intel Core i5-8250U`, `rustc 1.100.1`, `-C opt-level=3` (`--offline`, zero external crates). Breakeven is a **multi-dimensional surface** — never a single scalar threshold.

| Regime / Workload | Measured Result (`B_NEW_SHARED_INDEX` vs `C_OLD_EQUIVALENT_VALIDATION`) |
|---|---|
| **Group D Mandatory Validation Cost** | **`5.236 – 5.596 us/record`** (flat across all 46 cells: 64-hex digest validation + 3x FIPS 180-4 SHA-256 ID re-derivation) |
| **R1 Single Hot Entity** | `r=1..4` `OLD_FASTER` (`0.70–0.80x`), `r=6..12` `TIE` (`0.956–0.985x`), **`r>=16` `NEW_FASTER`** (up to **`1,256.99x`** @ `r=200`) |
| **R2 Uniform (`E x r`)** | `E=128, r=4` **`NEW_FASTER` (`1.107x`)**; `E=16, r=64` **`NEW_FASTER` (`428.30x`)** |
| **R3 Skew (`N=500` fixed)** | `share=0.10` **`NEW_FASTER` (`2.286x`)**, `share=0.25` (**`63.26x`**); `B` stays flat at **`5.09 – 5.54 ms`** (`90k–98k rec/s`) |
| **R4 Read/Write Ratio (`20x20`)** | `100:0`..`10:90` **all `NEW_FASTER` (`3.71x – 12.39x`)** |
| **R5 Collision Density (`N=500`)** | `LOW(100x5)` **`1.375x`** -> `HIGH(5x100)` **`488.50x`** |
| **Same-Machine CIEP F01 (`n=400`)** | **`21,709.60x`** (`88,028.07 ms -> 4.055 ms`; collisions `79,800 -> 399`; `Theta(n^4)/Theta(n^2) -> Theta(n log n)/Theta(n)`). *(EN: Prior `3,192x` was cross-environment; `n=10` was `0.96x`. / JA: 既報の3,192倍は異機種比較であり、n=10は0.96x。)* |
| **Distributed MCAF-Fleet (`5,761` obs)** | **`93.558 ms`** median (`p95=121.176 ms`, `p99=200.611 ms`, `61,577.0 rec/s`, RSS `70.65 MB`; `0.122x` vs simplified unvalidated old) |
| **Equivalence & Safety** | **`0` mismatches**, **`0` `BOGUS`/`HOLD_GENKA` `PASS` leaks**, **`4/4` forged `PASS` rejected**, router transitions & GENKA `u64` values **unchanged** |

### Adaptive Routing & ATG Non-Applicability / 適応ルーティング不採用・ATG 非適用

- **Adaptive Routing (`DO_NOT_IMPLEMENT_SINGLE_PATH_ONLY`)**:
  - *EN*: Adaptive routing between legacy linear storage and the shared-index path is **explicitly rejected** (design study only; implementation forbidden). Cold-path advantage is at most `~3.1–3.8 us/record` (`0.66–0.88x`), whereas skew misprediction exposes `Theta(n^4)` algorithmic complexity DoS plus dual-path state-migration and audit-surface risk. Unconditional single-path `B_NEW_SHARED_INDEX` is strictly superior once Human Gate clears `BLOCKER-01..04`.
  - *JA*: 適応ルーティングは**不採用**（設計検討のみ・実装禁止）。冷間最大利得は `~3.1–3.8 us/件` に留まる一方、誤予測時の `Theta(n^4)` DoS および二経路監査複雑性を招くため、単一経路 `B_NEW_SHARED_INDEX` を採用方針とする。
- **ATG Theorem Claim (`NOT_APPLICABLE`)**:
  - *EN*: Speedup is classical data-structure remediation (`Vec` linear dedup -> `BTreeMap`/`BTreeSet` index), **not** an Arithmetic Tensor Geometry (ATG) lower-bound theorem proof.
  - *JA*: 本高速化は古典的データ構造改善であり、算術テンソル幾何学（ATG）の下界定理証明ではない。

---

## 4. MCAF-Fleet Step 5 Read-Only Shadow Replay & 1.2M Stress

- **Step 5 MCAF-Fleet Shadow Replay** (`router_step.jsonl` 4,452 transitions + `genka.jsonl` 1,000 integer cases + `ablation_runs/*` 175 files):
  - **5,761 / 5,761** real observations indexed (`26` Works -> `5,595` distinct Executions).
  - **Source Noninterference**: `0` files mutated, router transition sequence 100% identical, GENKA `u64` integer values 100% invariant.
  - **Fail-Closed Quarantine**: `0` silent `VERIFIED_PASS` leaks across `196` `BOGUS` + `995` `HOLD_GENKA_*` cases; all unmapped real vocabularies faithfully quarantined as `UNKNOWN`.
  - **Deterministic Replay**: 2 independent runs yielded bit-identical `dump_hash` (`bbf9b96454e4fa5d7c2c0e166c1cd1567a0b44113e97c5f8d339b45492b98627`, `266.8 ms`).
- **1.2M Dirty Real-Corpus Stress**: `1,207,343` heterogeneous public records (`28,210.6 rec/s`, Peak RSS `4,051.28 MB`, 0 panics, 0 authority amplification, 0 silent DENY loss, 0 forged PASS; zero raw third-party corpora redistributed).

---

## 5. Remaining Blockers (`BLOCKER-01..04` — All `OPEN`)

1. **EN**: `BLOCKER-01 (GOVERNANCE): D01-D06 canonical adoption and explicit HOLD release approval`  
   **JA**: `BLOCKER-01（ガバナンス）：D01-D06の正本採否および明示的なHOLD解除承認`
2. **EN**: `BLOCKER-02 (J-AISI 3.6 / GAP-01): Ed25519 caller authentication and SignedIngressEnvelope verification`  
   **JA**: `BLOCKER-02（J-AISI 3.6 / GAP-01）：Ed25519呼出元認証およびSignedIngressEnvelope検証`
3. **EN**: `BLOCKER-03 (J-AISI 3.11.2 / GAP-03): Read-only CiepAdvisorySignal upstream control-plane integration`  
   **JA**: `BLOCKER-03（J-AISI 3.11.2 / GAP-03）：上流制御プレーンとの読み取り専用CiepAdvisorySignal連携`
4. **EN**: `BLOCKER-04 (ADAPTER VOCABULARY): Approval of ADAPTER_CONTRACT_DRAFT_20261218.yaml mappings`  
   **JA**: `BLOCKER-04（アダプタ語彙）：ADAPTER_CONTRACT_DRAFT_20261218.yaml マッピングの承認`
