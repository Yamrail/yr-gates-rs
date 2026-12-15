# Adversarial Peer Review: Jxiv 6112 (`YAMRAIL_FLEET_JXIV`) & `YamRail/mcaf-fleet-benchmark`

- **Audit ID**: `YAMRAIL-ANTIGRAVITY-REDTEAM-Q011`
- **Date**: 2026-12-13
- **Reviewer Persona**: Strict Meta-Reviewer / Program Committee (ICML / NeurIPS / IEEE S&P)
- **Target Artifacts**:
  - `docs/mcaf/jxiv_draft/YAMRAIL_FLEET_JXIV_EN.md` (and `JA.md` companion)
  - `artifacts/ablation_runs/N3_SUMMARY.md`
  - `YamRail/mcaf-fleet-benchmark` (`README.md`, `CLAIMS_EVIDENCE_MAP.md`, `data/trial_summary_96.jsonl`, `data/fleet_replay_scenarios.jsonl`)
- **Final Judgment**: `HUMAN_REVIEW_REQUIRED` (Major Revision Recommended Prior to Top-Venue Submission)

---

## 1. Executive Summary of Reviewer Attack Surface

The manuscript makes a compelling systems-engineering argument for **post-training-free deterministic external control** around unmodified open-weight models. Its strongest asset is its unusual candor in scoping claims (e.g., `CLAIMS_EVIDENCE_MAP.md` and acknowledging Queen & Zou 2026 on LLM shelf life). However, under ICML / NeurIPS / IEEE S&P review criteria, a hostile reviewer can reject the paper on **five high-impact axes**:

1. **Statistical Power & Pseudoreplication**: Only 3 synthetic tasks at temperature 0, contradictory wording on "independent runs", and non-significant `N=1` T2 margins (`2/12` vs `0/12`, Fisher exact $p = 0.48$).
2. **Claim–Result Inversion on Compute Optimization**: Abstract/§1 highlight "per-tier compute resource optimization", yet §5.3's 3-tier replay is **strictly worse** than `T4` alone on tokens (`1.80x–2.13x`), latency (`1.07x–1.24x`), and task acceptance (`6/9` vs `7/9`).
3. **Missing Formal Threat Model & Adaptive Adversary Gap**: No TCB vs. Untrusted boundary table; `mode.rs` relies on an unverified upstream feature extractor; all 39 red-team tests are static unit tests rather than end-to-end adaptive LLM attacks.
4. **Code-vs-Paper Discrepancies Found in Audit**: Four concrete `mcaf-router` defects (`FLEET-01`..`FLEET-04`) directly falsify specific claims in §3, §4, and §6 of the draft.
5. **Safety–Availability (DoS) & Air-Gapped Economics Gaps**: Permanent `NO_EXIT` halts and `HOLD_GENKA_SETTLEMENT_OVERRUN` freezes are analyzed without availability/false-stop costs, and air-gapped sovereignty is claimed despite 100% cloud API evaluation.

---

## 2. Detailed Reviewer Critique (Attack Points)

### Attack 1 (Fatal at ICML/NeurIPS): Pseudoreplication, Tiny Task Suite, and Internal Contradiction
- **Where**: `YAMRAIL_FLEET_JXIV_EN.md` §5.1, §5.2, §6; `artifacts/ablation_runs/N3_SUMMARY.md:3`.
- **Reviewer Objection**:
  - `N3_SUMMARY.md:3` states *"temperature 0, three independent runs per cell"*, directly contradicting `YAMRAIL_FLEET_JXIV_EN.md` §5.1 (*"not independent random seeds"*) and §6 (*"near-deterministic replays, not independent samples"*).
  - The entire empirical evaluation rests on **3 synthetic tasks** (`BENCH1`–`BENCH3`), where `gpt-oss-120b` scored `0/3` on `BENCH2` and `0/3` on `BENCH3` across all arms (`G0`–`G3`), and `nemotron-3-ultra` scored `0/3` on `BENCH3` in `G0`–`G2`.
  - No confidence intervals or exact hypothesis tests are reported. While the rule-compliance jump (`36/36` gated vs `10/36` ungated) is statistically overwhelming (Fisher exact $p < 10^{-10}$), the `N=1` T2 comparison (`2/12` vs `0/12`) yields Fisher exact $p = 0.48$ (completely indistinguishable from random noise).
- **Required Fix**: Synchronize `N3_SUMMARY.md` wording immediately; add exact Fisher $p$-values and Wilson intervals; explicitly reframe §5 as **mechanistic ablation evidence** verifying boundary enforcement rather than a general capability benchmark.

### Attack 2 (Fatal at NeurIPS/MLSsys): Pillar 1 ("Compute Optimization") Contradicted by §5.3 Replay
- **Where**: Abstract, §1 (Pillar 1), §5.1, §5.3.
- **Reviewer Objection**:
  - Abstract and §1 advertise *"per-tier compute resource optimization"*. Yet in §5.3, the 3-tier fleet replay consumed **1.80x–2.13x more tokens**, took **1.07x–1.24x longer**, and solved **fewer tasks** (`6/9` vs `7/9`) than running `T4` alone.
  - Even the 46.9% `T3` token cut in §5.1 came at the cost of dropping **1 passing trial per model**.
- **Required Fix**: Reframe Pillar 1 from *"compute resource optimization"* to **"worst-case compute governance and spend containment"**, noting candidly that net token savings require calibrated triage thresholds and a capable `T2` tier (which §5.3 shows is not yet achieved on `BENCH2`/`BENCH3`).

### Attack 3 (Fatal at IEEE S&P): Missing Threat Model & Adaptive Adversary Blind Spots
- **Where**: §1, §3, §4, §5.4.
- **Reviewer Objection**:
  1. **No formal Threat Model**: A security paper must explicitly separate the Trusted Computing Base (host OS, host clock, host key store, deterministic feature extractor) from Untrusted Components (open-weight model weights/outputs, provider usage telemetry, external inputs).
  2. **Upstream Feature-Extraction Bottleneck**: `mode.rs` is attribute-blind only *after* an external component extracts 16 structured features (`hazard`, `irreversible`, `egress`, `intent`, etc.). An adaptive adversary targeting the LLM or upstream parser can induce semantic misclassification (e.g., disguising destructive/egress actions as benign `WRITE`) without triggering `T9`.
  3. **No End-to-End Adaptive Red-Teaming**: The 39 red-team tests and 407 edge cases test `mcaf-router` APIs directly; they do not evaluate adaptive prompt-injection, multi-turn tool-misuse, or rephrase-reissue attacks against the live `/BanDog` + `/Gate` + `/Fleet` + LLM loop.
  4. **Symmetric HMAC Trust Boundary**: Both `/Gate` (`src/gate.rs`) and `/Fleet` (`mcaf-router/src/hitl.rs`) hold raw symmetric HMAC keys inside the verifier. A compromised verifier host can forge `TWO_PERSON` or `SOLO_TWO_STEP` approvals without leaving cryptographic evidence of forgery.

### Attack 4 (Fatal at IEEE S&P / Formal Methods): Overstated Verification Scope & Falsified Code Claims
- **Where**: §3.7 (`GENKA`), §4 (`value.rs`), §5.4 (BFS state-space), §6 (`Mode::grant_exit`).
- **Reviewer Objection**:
  - §5.4 reports `2,639,937` states and `234,954,393` transitions with 0 violations of `P1`–`P6`. However, the BFS explores **only `router.rs` in isolation** from well-formed start states—not the composed `(Mode × Router × Verifier × Genka)` product state space, and not corrupt/deserialized `Ctx` states (`FLEET-05`).
  - Four concrete code findings from this audit directly contradict statements in the frozen draft:
    - `FLEET-01`: `genka::settle` never verifies `table_sha256 == pinned` and misclassifies overflow/negative usage as `usage_missing`.
    - `FLEET-02`: `mcaf-router/src/value.rs` silently overwrites duplicate JSON keys and accepts `1e999` (`inf`) and raw control chars, contradicting §4's claim of *"a strict JSON reader"*.
    - `FLEET-03`: `SOLO_TWO_STEP` (`hitl.rs:318`) never removes `(task, seq, diff)` from `self.step1`, enabling zero-delay subsequent step-2 approvals.
    - `FLEET-04`: Default `Mode::grant_exit` (`mode.rs:331-340`) still accepts unbound `Authorized::Bool(true)` for `SIGNOFF_CASE` (`T4F`, `T5`).
- **Required Fix**: Patch `FLEET-01..04` prior to Jxiv freeze, and narrow §5.4's claim explicitly to `router.rs` single-module BFS.

### Attack 5 (Major): Safety–Availability (DoS) Tradeoff & Air-Gapped Sovereignty Gap
- **Where**: Abstract, §1, §5, §6, §7.
- **Reviewer Objection**:
  - **Availability / Overrun Freeze Tradeoff**: Permanent `NO_EXIT` triggers (`T1`/`T8`/`T9`/`T10`), `TOPUP_MAX = 3`, and `HOLD_GENKA_SETTLEMENT_OVERRUN` create a severe self-DoS / denial-of-workflow surface under noisy provider telemetry or adversarial inputs. The paper reports safety compliance (`36/36`) without quantifying false-stop rates or operational recovery cost.
  - **Cloud-Only Evaluation vs. Air-Gapped Claim**: Air-gapped on-premises sovereignty is a headline pillar, yet 100% of empirical runs used OpenRouter cloud APIs (with a free-tier `T4` route and zero `T1`/`/BanDog` measurements). On-premises hosting of a 550B + 120B + 26B open-weight fleet is governed by GPU memory/CapEx/batching economics rather than per-token micro-USD rates.

---

## 3. Ready-to-Insert Strengthening Text (Limitations & Rebuttal Paragraphs)

### 3.1 Suggested New Subsection `§2.1 Threat Model and Trust Boundaries` (English)

> **Threat Model and Trust Boundaries.** YamRail Fleet enforces deterministic execution invariants under an explicit split between its Trusted Computing Base (TCB) and untrusted components. The TCB comprises the host OS, monotonic/wall-clock host time, host-side signing key storage, the `/Gate` and `/Fleet` Rust binaries, and the upstream deterministic feature extractor that populates `Mode` inputs. Open-weight model weights and generations (`T1`–`T4`), remote provider usage telemetry, and external document inputs are treated as untrusted and potentially adversarial. Two residual trust boundaries remain outside the current prototype's formal guarantees: (i) *semantic misclassification upstream of `mode.rs`*, where an adaptive adversary induces a benign structured feature vector for a hazardous intent without triggering `T9`; and (ii) *verifier-host compromise*, because the current HMAC-SHA256 sign-off verifier holds symmetric keys (migrating to asymmetric Ed25519 public-key verification is planned for non-repudiation).

### 3.2 Suggested Additions to `§6 Limitations` (English)

> **Safety–Availability Tradeoff and Overrun Freeze.** Fail-closed stops (`NO_EXIT` triggers `T1`/`T8`/`T9`/`T10`, `TOPUP_MAX = 3`, and `HOLD_GENKA_SETTLEMENT_OVERRUN`) prioritize invariant preservation over liveness. In our §5.1 ablation, tightening `T3` token caps cut token spend by 46.9% at the cost of one passing trial per model, and in §5.3 the 3-tier replay accepted 6/9 tasks versus 7/9 for `T4` alone. Under noisy provider telemetry or adaptive adversarial inputs that repeatedly trigger `HOLD` or `NO_EXIT`, strict fail-closed freezing can degrade workflow availability. Production deployments must therefore pair deterministic freezes with out-of-band human thaw procedures, bounded alert escalation, and telemetry anomaly separation.
>
> **Verification Scope and Adaptive Red-Teaming.** The 2,639,937-state BFS verification in §5.4 establishes invariants `P1`–`P6` for `router.rs` in isolation from well-formed initial states; it does not yet verify the composed `(Mode × Router × Verifier × Genka)` product state space or deserialized corrupt contexts. Likewise, our 39 adversarial checks test deterministic boundary APIs rather than end-to-end adaptive attacks against a live LLM+`/BanDog`+`/Gate`+`/Fleet` loop.
>
> **On-Premises Sovereignty vs. Cloud Measurement.** Air-gapped sovereignty is established here as an *architectural compatibility* property (zero-dependency Rust binaries and unmodified open-weight checkpoints), not as an on-premises GPU benchmark. All 96 empirical trials ran over cloud API endpoints (including a zero-cost free-tier `T4` route), and `GENKA` micro-USD rates serve as a proxy accounting unit rather than a direct model of amortized on-premises GPU cluster CapEx and queuing latency.

### 3.3 補強文案：`§6 限界と今後の課題`（日本語伴走稿用）

> **安全性と可用性（オーバラン凍結）のトレードオフ．** `NO_EXIT` トリガ（`T1`/`T8`/`T9`/`T10`）、`TOPUP_MAX = 3`、および `HOLD_GENKA_SETTLEMENT_OVERRUN` によるフェイルクローズ停止は、可用性（活性）よりも不変条件の厳守を優先する設計である。§5.1 のアブレーションでは `T3` トークン上限の引き締めにより消費量を 46.9% 削減した反面、各モデルで合格試行が 1 件ずつ減少し、§5.3 の 3 層再生でも `T4` 単独（7/9）に対し受理件数は 6/9 に留まった。不安定なプロバイダ計量や適応的攻撃者が意図的に `HOLD`・`NO_EXIT` を誘発する環境では、過度な凍結による業務停止（自己 DoS）リスクが生じるため、運用時には帯域外の人間による解凍（thaw）手順とアラート分離が不可欠である。
>
> **検証範囲・適応的攻撃耐性・オンプレミス経済性の限界．** §5.4 の 2,639,937 状態探索は、正当な初期状態からの `router.rs` 単体の網羅検証であり、`(Mode × Router × Verifier × Genka)` の合成状態空間や破損コンテキストのデシリアライズは対象外である。また、39 件の敵対的検査は決定論 API 単体の検証であり、LLM と `/BanDog`・`/Gate`・`/Fleet` を結合したエンドツーエンドの適応的攻撃評価は今後の課題である。さらに、エアギャップ主権性は外部依存ゼロの Rust 実装とオープンウェイト互換性というアーキテクチャ上の性質であり、96 試行の実測はすべてクラウド API 経由で取得したものであるため、オンプレミス GPU クラスタでの実測遅延・償却コストへの換算は別途評価を要する。

---

## 4. Pre-Submission Checklist (Minimum Bar for R005 / Jxiv Freeze)

- [ ] Close `FLEET-01` (`genka::settle` pin check + arithmetic error vs `usage_missing` separation).
- [ ] Close `FLEET-02` (`value.rs` reject duplicate keys, non-finite floats, raw control chars).
- [ ] Close `FLEET-03` (`hitl.rs` `solo_step2` consume `step1` entry + `max_step1_age_s`).
- [ ] Close `FLEET-04` (`mode.rs` block unbound `Bool(true)` for `SIGNOFF_CASE` on default `Mode::new()`).
- [ ] Fix `N3_SUMMARY.md:3` ("three independent runs" -> "three repeated deterministic replays at temperature 0").
- [ ] Reframe Abstract / §1 Pillar 1 from "compute resource optimization" to "worst-case compute governance and spend containment".
- [ ] Add `§2.1 Threat Model` and the two `§6 Limitations` subsections above.
