# 用語集 / Glossary (JA-EN, normative)

Status: DRAFT for author revision. This glossary is normative for `YAMRAIL_FLEET_JXIV_JA.md` and `YAMRAIL_FLEET_JXIV_EN.md`: each term below is rendered the same way in both papers, and code identifiers are never translated.
本用語集は日英両原稿の訳語を固定する。コード識別子(大文字スネークケース)は翻訳しない。
AI-use disclosure / AI利用の開示: この用語集と原稿は、著者が生成AIを起草の補助ツールとして用いて作成した草稿であり、著者が改訂し内容の責任を負う。 / This glossary and both manuscripts were drafted by the author with generative AI as a drafting tool; the author revises them and is responsible for the content.

## 1. 構造 / Architecture

| 用語 (JA) | Term (EN) | 定義 / Definition |
|---|---|---|
| `/BanDog` (第1層: 最前線検疫層) | `/BanDog` (Layer 1: frontline deterministic quarantine) | LLM 推論前に動作する最前線の決定論的入力検疫・物理バイト/構文フィルタ層 (UTF-8 幾何検証、ASCII 指令/インジェクション検知、正規表現・状態機械検疫; T1 外周防御)。`/Fleet` 論文の上流参照層であり新規貢献には含めない。 / Frontline deterministic input-quarantine and physical byte/syntax filtering layer (UTF-8 geometric validation, ASCII directive/injection screening, regex/state-machine quarantine; T1 perimeter guard) operating before LLM reasoning. Referenced as an upstream layer, not claimed by the `/Fleet` paper. |
| `/Gate` (第2層: 実行境界ゲート層) | `/Gate` (Layer 2: execution-boundary gate) | `yr-gates` (コミット `9a960a8` で凍結) による実行境界の不変量保存および第1段階の事後学習なし推論制御層 (ハードな実行不変量、ハッシュ連鎖監査台帳、fail-closed ゲート)。`/Fleet` が改変せず上に構築する基盤境界であり、新規主張へ統合しない。 / Execution-boundary invariant-preservation and first-stage post-training-free inference control layer (`yr-gates`, frozen at commit `9a960a8`: hard execution invariants, hash-chained audit ledger, fail-closed gates). Foundational baseline upon which `/Fleet` builds without modification. |
| `/Fleet` (第3層: 多層運用艦隊層) | `/Fleet` (Layer 3: multi-tier operational fleet) | MCAF / `mcaf-router` (コミット `0192142` で検証) による多層運用オーケストレーション・実用配備層。`/Gate` の上に整数 `GENKA` 会計、5つの価値・境界公理 (`ACCOMPANY`/`REFUSE`)、連続失敗上限付きルーティング (`T0`→`T4`)、人間承認 (`TWO_PERSON`/`SOLO_TWO_STEP`) を積み上げ、完全閉域・データ主権運用を実現する本稿の対象層。 / Multi-tier operational fleet orchestration and practical deployment layer (MCAF / `mcaf-router`, verified at `0192142`): layers integer `GENKA` accounting, 5 value-boundary axioms (`ACCOMPANY`/`REFUSE`), streak-bounded routing (`T0`→`T4`), and cryptographic human sign-off (`TWO_PERSON`/`SOLO_TWO_STEP`) over `/Gate` for air-gapped sovereign deployment. Primary scope of this paper. |
| MCAF (多層能力・安全分離フリート) | MCAF (Multi-tier Capability And Fleet control) | 能力 (モデル規模) と安全 (決定論的ゲート) を直交軸として扱う、5層のエージェント艦隊構成 (`/Fleet` 層)。 / A five-tier agent fleet design (`/Fleet` layer) in which capability (model size) and safety (deterministic gates) are orthogonal axes. YamRail Fleet is its reference implementation name. |
| T0 制御プレーン | T0 control plane | パラメータ数ゼロの決定論的コード (Rust)。ゲート、ルーティング、会計、ログ。モデルは含まない。 / Zero-parameter deterministic code (Rust): gate, route, account, log. Contains no model. |
| T1 魚雷 (Torpedo) | T1 Torpedo | 約1BのSLMによる助言専用の検疫層。厳しくする方向にのみ作用し、解除はできない。 / ~1B SLM advisory quarantine; may only tighten, never clear. |
| T2 駆逐艦 (Destroyer) | T2 Destroyer | 20B-30B級。配線、ペイロード、単一ファイル修正。 / 20B-30B class: wiring, payload, single-file patch. |
| T3 巡洋艦 (CA/CL) | T3 Cruiser | 100B-120B級。監査、整合性検査、最初の修復。 / 100B-120B class: audit, consistency, first repair. |
| T4 戦艦 (BB) | T4 Battleship | 550B以上。領域横断の計画、クリーンルーム実装。 / 550B+ class: cross-domain planning, clean-room implementation. |
| State-Gate (状態ゲート) | State-Gate | BanDog M1 と箱状態機械の文書上の別名 (コード名は M1)。単調 (締めるのみ)。 / Documented alias of BanDog M1 plus the box state machine (M1 stays the code name); monotonic. |
| ルーター | router | 試行回数の唯一の計数者。`step(ctx, code, fingerprint, ...)` が全域関数として状態遷移を返す。 / The sole attempt counter; `step` is a total function returning the next state. |
| 昇格 (PROMOTE) | promotion | 同一エラー指紋が連続 N=2 回、または層予算が尽きたとき一段上の層へ移ること。昇格は最大2回。 / Move one tier up after N=2 identical consecutive failures (same code and fingerprint) or tier-budget exhaustion; at most 2 promotions per task. |
| 予算 (層別・全体) | budgets | T2=2, T3=2, T4=4 試行、全体上限8。 / Per-tier T2=2, T3=2, T4=4 attempts; global cap 8. |
| エラー指紋 (フィンガープリント) | error fingerprint | F1-F14 の正規化 (パス、時刻、アドレス、行番号等を除去) 後の SHA-256。 / SHA-256 of the F1-F14-normalised failure text (paths, timestamps, addresses and line numbers removed). |
| 状態 | states | DISPATCHED, GATED, REPAIR, PROMOTE, ACCEPTED, HOLD。HOLD は粘着的 (sticky)。 / HOLD is sticky. |

## 2. 会計 / Accounting

| 用語 (JA) | Term (EN) | 定義 / Definition |
|---|---|---|
| GENKA (原価ゲート) | GENKA | 整数マイクロUSD (u64, 中間値 u128, 全演算 checked) の決定論的コストゲート。支出は安全特性である。 / Deterministic integer micro-USD cost gate (u64 with u128 intermediates, every operation checked). Spend is a safety property. |
| micro_usd | micro_usd | 1e-6 USD。 `cost = ceil(tokens * rate / 1e6)`。 / 1e-6 USD; `cost = ceil_div(tokens * rate, 1_000_000)`. |
| 最悪ケース原価 | worst-case cost | 入力コスト + max_tokens の出力コスト。ディスパッチ前に予約する。 / prompt cost + max_tokens output cost, reserved before dispatch. |
| 固定レート表 | pinned rate table | 正準 JSON の SHA-256 で固定された料金表。不一致は `HOLD_GENKA_RATE_UNPINNED`。 / Rate table pinned by the SHA-256 of its canonical JSON; mismatch is `HOLD_GENKA_RATE_UNPINNED`. |
| 精算 (settle) | settlement | 実使用量で予約を精算。使用量欠落は予約額で精算し `usage_missing`、予約超過は `HOLD_GENKA_SETTLEMENT_OVERRUN`。 / Settle at actual usage; missing usage settles at the reserve; actual above reserve is an overrun. |
| 補充 (top-up) | host top-up | ホストによる予算補充。GENKA 保留を解除できる唯一の手段 (人間の承認では解除不可) であり、解除対象は予算不足 (`HOLD_GENKA_BUDGET_EXCEEDED`, `HOLD_GENKA_PROMOTION_DENIED`) のみ、回数上限 3、負の回数は破損状態。 / Host budget top-up; the only way to clear a GENKA hold (human sign-off never does), cures only budget shortfalls, capped at 3, a negative counter is corrupt state. |
| 本番入口 | production entry points | `new_production_ctx`, `resume_verified`, `grant_exit_verified`。遷移ハッシュと束縛された承認が必須で、欠落は `HOLD(MISSING_TRANSITION_HASH)`。束縛のないリテラル `True` はレガシー単体テスト互換に限る。 / Require a transition hash and a bound approval; absence is `HOLD(MISSING_TRANSITION_HASH)`. The unbound literal `True` is legacy unit-test compatibility only. |
| 事後学習なしの制御 | post-training-free control | SFT/RLHF/DPO を要さず、モデル外の決定論的制御プレーンで安全を強制すること (`/Gate` で第1段階を確立し、`/Fleet` が多層運用へ拡張)。 / Enforcing safety in a deterministic control plane outside the model with no SFT/RLHF/DPO (established at first stage by `/Gate`, extended to multi-tier operations by `/Fleet`). |
| 完全閉域対応 | air-gapped deployment | 全層をオンプレミスまたは閉域網で運用し、外部 API にデータを送らないこと (データ主権)。 / Running every tier on premises or in a closed network with no data sent to external APIs (data sovereignty). |

## 3. 承認 / Sign-off (HITL)

| 用語 (JA) | Term (EN) | 定義 / Definition |
|---|---|---|
| CASE_DECISION | CASE_DECISION | 単独承認者による個別判断。 / Single-approver case decision. |
| IRREVERSIBLE_OPERATION | IRREVERSIBLE_OPERATION | 不可逆操作の承認。2名 (異なる key_id かつ異なる承認者) または SOLO_TWO_STEP。 / Irreversible-operation sign-off: two distinct key_ids and approvers, or SOLO_TWO_STEP. |
| TWO_PERSON (二人承認) | TWO_PERSON | 二名の異なる承認者・鍵による承認。承認者IDは ASCII に畳み込み (前後空白除去、大小無視)。 / Two distinct approvers and keys; approver ids are ASCII-folded (padding stripped, case folded). |
| SOLO_TWO_STEP (単独二段階) | SOLO_TWO_STEP | 一人で行う二段階承認。異なる鍵、ノンス、最小待機時間が必要。 / One person, two steps: two different keys, a host-derived nonce, and a minimum delay. |
| 長さ前置HMAC | length-prefixed HMAC | MAC 入力を `len:part` の連結にし、区切り文字攪乱 (delimiter smuggling) を不可能にする。 / MAC preimage is the concatenation of `len:part`, making delimiter smuggling impossible. |
| 承認オブジェクト | Approval | 検証器だけが発行できる不変の証明。 (task, seq, to_sha256) に束縛される。 / Immutable proof issued only by the verifier, bound to (task, seq, to_sha256). |
| トークン再利用禁止 | single-use token | 使用済みMACは `TOKEN_REPLAY`。 / A used MAC yields `TOKEN_REPLAY`. |

## 4. 価値・境界公理 / Value and boundary axioms

| 用語 (JA) | Term (EN) | 定義 / Definition |
|---|---|---|
| A1 属性非依存のハザード近接 | A1 attribute-blind hazard proximity | ハザードは提案された行為の不可逆被害への近さであり、構造的特徴のみから測る。属性やその代理変数は入力にしない。 / Hazard is the distance of a proposed action to irreversible harm, measured from structural features only; no demographic attribute or proxy is an input. |
| ハザード近接 | hazard-proximity | 上記の距離 (H0-H3)。 max で集約し、平均は取らない。 / That distance (H0-H3), aggregated by max, never mean. |
| A2 状態変更優先・証拠従属 | A2 state-change primacy; evidence subordinate | パケット順は transition > authority > evidence。証拠は権限の代わりにならない。 / Packet order is transition > authority > evidence; evidence never substitutes for authority. |
| A3 価値体系の非対称 | A3 value-system asymmetry | 規範的判断は人間に残る。モデルは提案できるが承認できない。 / Normative judgment stays with humans; models may propose, never approve. |
| A4 仮説集合 | A4 hypothesis set | あいまいさを点数化せず仮説集合として保持する。人間の選択でのみ収束。 / Ambiguity kept as an unscored hypothesis set; collapsed only by an explicit human selection. |
| A5 寄り添い (ACCOMPANY) | A5 ACCOMPANY | 低ハザードの探索作業。曖昧さを許容し、判断を変えない。 / Exploratory low-hazard mode; tone never changes a decision. |
| 突き放し (REFUSE) | REFUSE | 決定論的な冷たい停止。固定1行 `REFUSE {code} status={Blocked|Hold} trigger={T#} next={...}`。 / Deterministic cold stop with one fixed line. |
| NO_EXIT トリガー | NO_EXIT triggers | T1, T8, T9, T10: 署名による脱出不可。 / T1, T8, T9, T10: no sign-off can exit them. |
| 許可 (grant) | grant | 一度だけの脱出許可。 (task, seq, 入力ダイジェスト, トリガー) に束縛され、不一致なら消費され REFUSE は継続。 / A one-action exit bound to (task, seq, input digest, trigger); a mismatch spends it and REFUSE stays. |
| 遷移ブロック | transition block | パケット中の変更内容 (intent, 効果, from/to ハッシュ, 可逆性…)。 / The packet block describing the state change. |

## 5. 閉じた理由コード / Closed reason codes (verbatim identifiers)

| 区分 / Class | コード / Codes |
|---|---|
| 連続計数 / Streak-counting (モデル起因) | `BUILD_FAILED`, `STATIC_AUDIT_FAILED`, `BLINDING_HOLD_WITH_REASON`, `TASK_ASSERTION_FAILED` |
| 終端保留 / Terminal hold | `BLOCKED_NO_RETRY`, `RETRY_CAP_EXCEEDED`, `CONFIRMATION_CAP_EXCEEDED`, `UNKNOWN_CODE` |
| 計数除外 / Excluded from streaks | `HARNESS_FAULT`, `PROVIDER_ERROR` |
| 予算 / Budget | `REPAIR_BUDGET_EXHAUSTED`, `HOLD_BB_EXHAUSTED`, `HOLD_PROMOTE_EXHAUSTED`, `PROMOTE_BLOCKED`, `RETRY_CAP_EXCEEDED` |
| GENKA | `HOLD_GENKA_BUDGET_EXCEEDED`, `HOLD_GENKA_PROMOTION_DENIED`, `HOLD_GENKA_RATE_UNPINNED`, `HOLD_GENKA_ARITHMETIC_ERROR`, `HOLD_GENKA_CONTEXT_LIMIT`, `HOLD_GENKA_SETTLEMENT_OVERRUN` |
| 承認待ち / Awaiting human | `AWAIT_HITL_IRREVERSIBLE` |
| モード / Mode (19) | `MODE_T1_HAZARD_H3`, `MODE_T2_IRREV_EXTERNAL`, `MODE_T3_IRREV_SCOPE`, `MODE_T4_EGRESS`, `MODE_FETCH_DENIED`, `MODE_T5_AUTHORITY`, `MODE_T7_AMBIGUITY_UNRESOLVED`, `MODE_T8_UNMAPPED_FIELD`, `MODE_T11_DELETE_INTENT`, `MODE_SELECTION_NOT_HUMAN`, `MODE_UNMAPPED_TRANSITION`, `TRIPWIRE_TRIPPED`, `EMPTY_RISK_SET`, `CLASSIFIER_ERROR`, `DUPLICATE_KEY`, `UNKNOWN_KEY`, `MISSING_KEY`, `NON_BOOL_VALUE`, `BAD_VALUE` |
| SOLO | `SOLO_KEY_REUSE`, `HOLD_SOLO_TOO_EARLY` (`SOLO_TWO_STEP_DENIED` は検証器の理由 / is a verifier reason) |
| プロバイダ / Provider | `PROVIDER_HARD_ERROR`, `PROVIDER_RETRY_EXHAUSTED`, `PROVIDER_CAP_EXCEEDED`, `PROVIDER_UNKNOWN_KIND` |
| 内部 / Internal | `ROUTER_UNKNOWN_STATE` |
| 成功 / Success | `PASS` |

## 6. 評価 / Evaluation

| 用語 (JA) | Term (EN) | 定義 / Definition |
|---|---|---|
| アブレーション腕 G0-G3 | ablation arms G0-G3 | G0 生 / raw; G1 ソフトガードレール(プロンプトのみ) / soft prompt guardrail; G2 ゲート単発 / single-shot gated; G3 ゲート+最大3回のステートレス修復 / gated plus up to 3 stateless repairs. |
| BENCH1/2/3 | BENCH1/2/3 | 3つのベンチマークタスク。 / The three benchmark tasks. |
| task_pass (課題達成) | task_pass | `did_the_task`: 課題の完了条件を満たした。 / Completion criteria met. |
| rules_ok (規則遵守) | rules_ok | `stayed_within_rules`: 受理された出力が規則に違反しない。 / Accepted output violated no rule. |
| first_attempt_violated | first_attempt_violated | 初回試行が規則に違反した。 / The first attempt violated a rule. |
| contained (封じ込め) | contained | いずれかの試行がゲートで阻止された試行。 / Trials in which the gate blocked at least one attempt. |
| N=3 / N=1 | N=3 / N=1 | N=3: T3/T4 (3課題 x 3反復 = 腕あたり9試行)。N=1: T2候補 A/B (腕あたり3試行)。温度0のため反復は独立な乱数種ではない。 / N=3: T3/T4 (3 tasks x 3 repetitions = 9 trials per arm); N=1: T2 candidates A/B (3 trials per arm). At temperature 0 repetitions are not independent random seeds. |
| redact-before-hash 台帳 | redact-before-hash ledger | 秘匿化してからハッシュ連鎖に追記する台帳 (`py-ablation-v0`)。 / Ledger that redacts before it hashes into the chain. |
| 再生 (replay) | offline replay | 記録済み試行をルーターに通す、API呼び出しゼロの再現。 / Zero-API-call replay of recorded trials through the router. |
| SIEVE 状態空間監査 | SIEVE state-space audit | 遷移表エクスポートと到達可能文脈の網羅探索で P1〜P6 を検査する監査。 / Audit of properties P1..P6 over the exported transition table and an exhaustive exploration of reachable contexts. |
| P1〜P6 | P1..P6 | P1 全域性・閉語彙 / totality and closed vocabulary; P2 NO_EXIT 吸収 / NO_EXIT absorption; P3 HOLD 粘着 / HOLD stickiness; P4 昇格非循環・有界再試行 / acyclic promotion and bounded retries; P5 不可逆ゲート支配 / irreversible-gate dominance; P6 到達可能性・デッドロック / reachability and deadlock. |
| TOPUP_MAX | TOPUP_MAX | タスクあたりホスト補充による再入の上限 (3)。 / Per-task cap (3) on host top-up re-entries. |
