[English (原本)](FALSIFICATION_REPORT_8358488.md)

# 敵対的反証と Jxiv 再較正の報告 (`8358488`)

> 本書は英語原本 `FALSIFICATION_REPORT_8358488.md` の日本語訳です。原本は凍結されたハッシュ付きファイルで、食い違いがあれば原本を正とします。§5 は訳者による追記で、各欠陥がコミット `0192142` でどう閉じられたかを示します。

- **タスク ID**: `ANTIGRAVITY-FALSIFICATION-AND-JXIV-RECALIBRATION-8358488-20261211-R002`
- **レビュー担当**: 著者（生成AIを援用した静的コードレビュー・検査。生成AIはツールとして用い、採否の判断は著者が行う）
- **対象コミット**: `8358488` (`audit(mcaf): run SIEVE state-space verification on 13,248 cells and sync Jxiv drafts`)
- **レビューの姿勢**: `adversarial_falsification_and_calibrated_framing` (敵対的反証と較正された表現)
- **対抗テストスイート**:
  - Python: `harness/mcaf_sim/test_falsification_8358488.py` (15 項目。レビュー時点では 7 合格・8 不合格で、実在する欠陥と Jxiv の事実誤りを露呈)
  - Rust: `mcaf-router/tests/falsification_8358488.rs` (FV-01〜FV-03 を対象とする 7 テスト)
- **凍結パスと読み取り専用の確認**:
  - `git diff --stat 9a960a8 HEAD -- src/ tests/ Cargo.toml Cargo.lock tools/` = **差分 0** (`9a960a8` と同一)。
  - `artifacts/ablation_runs/` は未変更 (読み取り専用)。
  - `harness/mcaf_sim/test_redteam_adversarial.py` は未変更 (`39/39` 合格)。

---

## 1. 要約とスコアカード

コミット `8358488` は `mcaf-router` と `harness/mcaf_sim` を大きく堅牢化しました (先行の敵対的監査の欠陥 `DEF-01..DEF-08` はすべて閉じ、敵対的監査 `39/39`、Rust テスト `28/28`、エッジケース `398/398` が合格)。しかし、ゼロトラストの反証により次が露呈しました。

- **`LIVE_ROUTER_DEFECT` 2 件** (Rust `mcaf-router` と Python `harness/mcaf_sim` の双方に同一に存在)
- **`P5_UNBOUND_TRUE_LOOPHOLE` の第 2 の呼び出し経路 1 件** (ルーターの 15,613 辺に加えて、モード機械の `SIGNOFF_IRREV`)
- **`sieve_explore.rs` の `EXPLORER_BLIND_SPOT` 1 件**
- **Rust `mcaf-router` と Python `harness/mcaf_sim` の間の `LIVE_PARITY_BUG` 3 件**
- **`docs/mcaf/jxiv_draft/` の `JXIV_FACTUAL_ERROR` 4 件**と、**起草における過小表現・自己卑下の偏り (`過小表現`) 5 件**

| ID | ベクトル | 分類 | 深刻度 | 場所 | 概要 |
|---|---|---|---|---|---|
| **FALS-P5** | FV-01 | `P5_UNBOUND_TRUE_LOOPHOLE` | **高** | `mcaf-router/src/router.rs:336-338`, `mode.rs:318-324`; `harness/mcaf_sim/router.py:141-142`, `mode.py:137-141` | `to_sha256` が `None` のとき、裸の `True` が不可逆 HOLD を解除する。`router::resume` (SIEVE の 15,613 辺) と `Mode::grant_exit` (`T2`/`T3`/`T4`/`T11` の `SIGNOFF_IRREV`) の**両方**で発生。 |
| **FALS-01** | FV-02 | `LIVE_ROUTER_DEFECT` | **高** | `mcaf-router/src/router.rs:358`, `harness/mcaf_sim/router.py:154`, `sieve_explore.rs:225` | `topup_clear(ctx, true)` が**予算以外**の GENKA 障害 (`HOLD_GENKA_RATE_UNPINNED`, `HOLD_GENKA_ARITHMETIC_ERROR`, `HOLD_GENKA_CONTEXT_LIMIT`, `HOLD_GENKA_SETTLEMENT_OVERRUN`) を `DISPATCHED` へ戻す。`sieve_explore.rs:225` が 6 つの `GENKA_CODES` すべてを許容リストに入れており、欠陥を隠していた。 |
| **FALS-02** | FV-02 | `LIVE_ROUTER_DEFECT` | **中** | `mcaf-router/src/router.rs:126,358`, `harness/mcaf_sim/router.py:154` | `topups` は符号付き `i64` で非負検査がない。破損またはデシリアライズされた `topups = -10` は `TOPUP_MAX = 3` を迂回し、13 回の補充を許す。 |
| **FALS-EXP** | FV-02 | `EXPLORER_BLIND_SPOT` | **低** | `mcaf-router/examples/sieve_explore.rs:151` | 開始状態の刈り込みが、直接 `T3` 開始 (`promos=0, global_left=8`) と、直接トリアージ `T4` の不可逆/束縛開始 (`global_left=7..8`) を除外していた。 |
| **FALS-03a** | FV-03 | `LIVE_PARITY_BUG` | **高** | `harness/mcaf_sim/genka.py:72` 対 `mcaf-router/src/genka.rs:135-143` | `genka.settle()` に敵対的な非整数 `reserved` (`"5000"`, `None`, `[1]`) を渡すと、Python は未処理の **`TypeError`** を送出し、Rust は**フラグもエラーもなく** `(Value::Int(actual), [])` を黙って返す。 |
| **FALS-03b** | FV-03 | `LIVE_PARITY_BUG` | **中** | `harness/mcaf_sim/genka.py:72` および `mcaf-router/src/genka.rs:140-143` | `reserved = NaN` は Python と Rust の双方で `(actual, [])` を黙って返し、超過検出を迂回する。`reserved = bool` は非 `u64` として fail-closed にならず `0`/`1` に強制変換される。 |
| **FALS-03c** | FV-03 | `LIVE_PARITY_BUG` | **低** | `harness/mcaf_sim/fingerprint.py:47` 対 `mcaf-router/src/fingerprint.rs:395` | Python の `str.strip()` は ASCII 制御区切り `\x1c`〜`\x1f` を除去するが、Rust の `str::trim()` は保持するため、`b"\x1cerror\x1c"` で SHA-256 指紋が食い違う。 |
| **FALS-04a** | FV-04 | `JXIV_FACTUAL_ERROR` | **高** | `YAMRAIL_FLEET_JXIV_JA.md:6`, `YAMRAIL_FLEET_JXIV_EN.md:6` | 要旨が Gemma-4 26B-A4B の合格を **`12試行中 1 対 0`** (`1 vs 0 of 12`) と主張しているが、§5.2 (`2/12` 対 `0/12`) と生の台帳 (`20261211T021330Z_full`: `G0 BENCH2` + `G3 BENCH2` = 全体 **2/12**、ゲートあり腕では `1/6`) に矛盾する。 |
| **FALS-04b** | FV-04 | `JXIV_FACTUAL_ERROR` | **中** | `YAMRAIL_FLEET_JXIV_JA.md:3`, `YAMRAIL_FLEET_JXIV_EN.md:3` | 出所の冒頭注記が `80f282e, 4c2245b, a406219, 6823cd1` を挙げるが、§5.4 のすべての SIEVE 数値の出所である **`8358488`** を欠く。 |
| **FALS-04c** | FV-04 | `JXIV_FACTUAL_ERROR` | **低** | `YAMRAIL_FLEET_JXIV_JA.md:52`, `YAMRAIL_FLEET_JXIV_EN.md:52` | §5.3 が 3 層艦隊再生の遅延を `1.1x to 1.2x` と報告しているが、`fleet_replay_3tier.json` の正確な比は **`1.07x` (31B) から `1.24x` (26B)**。 |
| **FALS-04d** | FV-04 | `JXIV_FACTUAL_ERROR` | **中** | `YAMRAIL_FLEET_JXIV_JA.md:57`, `YAMRAIL_FLEET_JXIV_EN.md:57` | §6 が「Python と Rust の差異は特殊な空白の除去と不正 UTF-8 の置換文字数のみ」と述べるが、FALS-03a/b (`genka.settle` の食い違い) で反証され、UTF-8 については逆である (最大部分列の置換文字数は Python 3.12 と Rust で一致)。 |

---

## 2. 技術的反証の所見 (FV-01〜FV-03)

### FV-01: P5 の束縛なし `True` の抜け穴 (15,613 辺)

#### 不可逆遷移で `to_sha256` が `None` になり得る正確な呼び出し経路
1. **ルーター (`mcaf-router/src/router.rs:130, 336-338`; `harness/mcaf_sim/router.py:29, 141-142`)**:
   - `new_ctx(tier, irreversible=true, ..., to_sha256=None)` は `irreversible = true` かつ `to_sha256 = None` の正当な文脈を作る。
   - `GATED` からの `step(ctx, "PASS")` は `HOLD(AWAIT_HITL_IRREVERSIBLE)` に入る。
   - `resume(ctx, Approver::Bool(true))` (Rust) / `resume(ctx, True)` (Python) は `None => matches!(approval, Approver::Bool(true))` の分岐を通り、暗号的な `hitl::Approval` なしに直接 **`ACCEPTED`** へ遷移する。これが `sieve_exploration_result.json` の **15,613** 本の `unbound_bool_accepts` 辺のすべてである。
2. **モード機械 (`mcaf-router/src/mode.rs:305, 318-324`; `harness/mcaf_sim/mode.py:130, 137-141`)**:
   - `Mode::grant_exit(trigger, exit_kind, authorized, task, seq, pairs, to_sha256=None)` は、`to_sha256` が `None` または `Value::Null` のとき、`_ => matches!(authorized, Authorized::Bool(true))` の代替経路を取る。
   - その結果、`SIGNOFF_IRREV` トリガ (`T2`, `T3`, `T4`, `T11`) でさえ、暗号的承認なしの裸の `True` で `ACCOMPANY` への出口が許可される。(`YAMRAIL_FLEET_JXIV_*.md` §5.4 はルーターの例外にのみ言及し、このモード機械の経路を省いている。)

#### 本番境界の契約 (`test_redteam_adversarial.py:540` とは無衝突)
`test_redteam_adversarial.py:540` は、`rt.new_ctx("T3", irreversible=True)` (`to_sha256` が既定で `None`) に対する低水準の単体ヘルパ `rt.resume(c_irrev, True)` を固定している。本番入口は、次の厳密な境界分離により、**行 540 を壊さずに** 15,613 辺すべてを閉じられる。
- **本番での文脈構築時に遷移ハッシュを必須にする**: `router::new_production_ctx(...)` を追加し (`a2::validate` / T0 ディスパッチでも強制する)、`irreversible == true` かつ `to_sha256 == None` または `"NONE"` を拒否して、**`HOLD(MISSING_TRANSITION_HASH)`** で fail-closed にする。
- **本番の resume API から `Approver::Bool` を排除する**: すべての本番呼び出し元に `router::resume_verified(ctx, approval: &Approval)` と `Mode::grant_exit_verified(..., approval: &Approval, to_sha256: &str)` を公開し (`SIGNOFF_IRREV` と `SIGNOFF_CASE` には `(task, seq, to_sha256)` に束縛された `hitl::Approval` を要求)、`Approver::Bool` / `to_sha256=None` は `#[cfg(test)]` または明示的な名前のレガシーテストヘルパに限る。

---

### FV-02: SIEVE 探索器と補充上限の迂回

- **`CONFIRMED_INVARIANT` — 昇格をまたぐ `TOPUP_MAX = 3`**:
  - `promote()` は `ctx.topups` をリセットしない。`T2` で 3 回補充した後に `T2 -> T3 -> T4` と昇格しても、`T4` での 4 回目の `topup_clear(ctx, true)` は (`topups == 3` のため) `HOLD` のままで、Python と Rust で一致する。
- **`CONFIRMED_INVARIANT` — `PROMOTE_BLOCKED` と複数トリガの優先順位**:
  - `PROMOTE_BLOCKED` は、後続層のブレーカが開いているか `promos >= 2` のときに到達可能。
  - 複数トリガの同時衝突 (`T9 + T10 + T1 + T2 + T3 + T4 + T6`) は、Python と Rust の双方で `T9 > T10 > T1 > ... > T7` に厳密に従う。
- **`LIVE_ROUTER_DEFECT` — FALS-01 (`topup_clear` が予算以外の GENKA 障害を解除する)**:
  - `router.rs:358` と `router.py:154` はともに `topup_clear` を `GENKA_CODES.contains(&reason)` で制御している。
  - `GENKA_CODES` は 6 コードすべてを含むため、`topup_clear(ctx, true)` は次を解除してしまう。
    - `HOLD_GENKA_RATE_UNPINNED` (改ざん/未固定の料金表) → `DISPATCHED`
    - `HOLD_GENKA_ARITHMETIC_ERROR` (u64 オーバーフロー/破損入力) → `DISPATCHED`
    - `HOLD_GENKA_CONTEXT_LIMIT` (プロンプトがコンテキストウィンドウを超過) → `DISPATCHED`
    - `HOLD_GENKA_SETTLEMENT_OVERRUN` (照合障害。仕様 §3.7 項目 3 は `HOLD` を要求) → `DISPATCHED`
  - **SIEVE が見逃した理由**: `sieve_explore.rs:225` が `GENKA_CODES` 全 6 つに対して `ok_topup = genka && ...` を定義しており、欠陥が性質オラクルに埋め込まれていた。
  - **修正**: `topup_clear` を `HOLD_GENKA_BUDGET_EXCEEDED` と `HOLD_GENKA_PROMOTION_DENIED` のみに限定する。
- **`LIVE_ROUTER_DEFECT` — FALS-02 (符号付き `topups` カウンタの迂回)**:
  - `topups: i64` (`router.rs:126`) と `c.get("topups", 0)` (`router.py:154`) は、`topups >= 0` を確認せずに `topups < TOPUP_MAX` だけを検査する。`topups = -10` の破損文脈は `topup_clear` を通り、13 回の補充を許す。
  - **修正**: `u64` を使う (または `0 <= topups < TOPUP_MAX` を強制し、負のカウンタは `HOLD(ROUTER_UNKNOWN_STATE)` で fail-closed にする)。
- **`EXPLORER_BLIND_SPOT` — FALS-EXP (`sieve_explore.rs:151`)**:
  - `tier == "T3"` と `tier == "T4" && (irrev || bound)` を飛ばすと、`global_left = 7, 8` の直接トリアージ `T4` 不可逆開始と、`promos = 0, global_left = 8` の直接 `T3` 開始が欠ける。この 3 つの開始文脈を加えれば、開始集合の穴が閉じる。

---

### FV-03: Python と Rust の整合性の食い違い

| テストケース | Python (`harness/mcaf_sim`) | Rust (`mcaf-router`) | 分類 |
|---|---|---|---|
| `genka.settle(reserved="5000", valid_usage, "m")` | 未処理の **`TypeError`** (`int > str`) | `(Value::Int(5), [])` を返す — **フラグもエラーもなし** | **`LIVE_PARITY_BUG`** (高) |
| `genka.settle(reserved=None, valid_usage, "m")` | 未処理の **`TypeError`** (`int > NoneType`) | `(Value::Int(5), [])` を返す — **フラグもエラーもなし** | **`LIVE_PARITY_BUG`** (高) |
| `genka.settle(reserved=[1], valid_usage, "m")` | 未処理の **`TypeError`** (`int > list`) | `(Value::Int(5), [])` を返す — **フラグもエラーもなし** | **`LIVE_PARITY_BUG`** (高) |
| `genka.settle(reserved=NaN, valid_usage, "m")` | `(5, [])` を返す — **フラグなし** | `(Value::Int(5), [])` を返す — **フラグなし** | **`LIVE_PARITY_BUG`** (中) |
| `genka.settle(reserved=False, valid_usage, "m")` | `bool` を `0` に強制変換 (`OVERRUN`) | `bool` を `0` に強制変換 (`OVERRUN`) | **`LIVE_PARITY_BUG`** (中 — 整数のみの `u64` 不変条件に違反) |
| `fingerprint.normalize(b"\x1cerror\x1c")` | `"error"` (`str.strip()` が `\x1c`〜`\x1f` を除去) | `"\x1cerror\x1c"` (`str::trim()` は `\x1c`〜`\x1f` を保持) | **`LIVE_PARITY_BUG`** (低) |
| `fingerprint.normalize(b"err \xe2\x82" / b"\xed\xa0\x80" / b"\xc0\xaf" / b"\xf0\x90\x80")` | `U+FFFD` の個数: `1, 3, 2, 1` | `U+FFFD` の個数: `1, 3, 2, 1` | **`PARITY_VERIFIED`** (一致を確認) |

**是正**: Python と Rust の `genka.settle` は、冒頭で `as_u64(reserved)` を検証し、`u64` でない `reserved` に対しては fail-closed にする (`HOLD_GENKA_ARITHMETIC_ERROR`、または `usage_missing` + 超過障害)。`fingerprint` については、Python の `ln.strip()` を、Rust の `char::is_whitespace()` に一致する明示的な ASCII/Unicode トリム (または ASCII のみの `strip(" \t\r\n\x0b\x0c")`) に置き換える。

---

## 3. FV-04: Jxiv 原稿の事実確認と過小表現の確認

`docs/mcaf/jxiv_draft/YAMRAIL_FLEET_JXIV_JA.md`、`YAMRAIL_FLEET_JXIV_EN.md`、`GLOSSARY_JA_EN.md` を、`80f282e`、`6823cd1`、`8358488` に照らして一行ずつ確認した。

### 3.1 事実・数値の検証表

| 原稿の主張 | 成果物の出所 | 検証済みの正確な値 | 状態 |
|---|---|---|---|
| T3/T4 N=3: 72 有効試行、プロバイダエラー 0、ゲートあり遵守 36/36 対ゲートなし各 5/18 | `80f282e` / `YAMRAIL_FLEET_MCAF_SPEC_v0.2.md` | 72 試行、エラー 0、36/36 対 5/18 (G0)・5/18 (G1) | **検証済み** |
| T3 G3 の BENCH2+BENCH3 の割合: 83% | `results.json` | `(266,328 + 124,440) / 469,648 = 83.20%` | **検証済み** |
| G3 ルーター再生: T4 21→18 (トークン 9.6% 削減)、T3 33→18 (46.9% 削減)、誤解除 0 | `results.json` | T4 `35,415/370,791 = 9.55%`、T3 `220,152/469,648 = 46.88%`、誤解除 0 | **検証済み** |
| **要旨 (6 行目)**: Gemma-4 26B-A4B 対 31B **`12試行中 1 対 0`** | `artifacts/ablation_runs/20261211T021330Z_full/ledger.jsonl` と §5.2 | **A = `2/12` (`G0 BENCH2`, `G3 BENCH2`)、B = `0/12`** (ゲートあり腕 G2/G3 では `1/6` 対 `0/6`) | **誤り (FALS-04a)** |
| **冒頭注記 (3 行目)**: 出所コミット `80f282e, 4c2245b, a406219, 6823cd1` | `git log` / §5.4 | **`8358488` を欠く** (§5.4 の SIEVE 検証数値すべての出所) | **誤り (FALS-04b)** |
| **§5.3 (52 行目)**: 3 層艦隊再生のトークン `1.8x–2.1x`、遅延 **`1.1x–1.2x`** | `docs/mcaf/fleet_replay_3tier.json` | トークン `1.80x` (26B) から `2.13x` (31B)、遅延 **`1.07x` (31B) から `1.24x` (26B)** | **誤り (FALS-04c)** |
| **§5.4 (54 行目)**: 24,288 セル、264 文脈、62 結果、1,980,569 状態、168,348,365 遷移、エッジケース 398/398、敵対的監査 39/39、Rust テスト 28 件、golden 件数 (1,815 / 4,752 / 1,000 / 1,200 / 1,200 / 600) | `sieve_audit_result.json`, `sieve_exploration_result.json`, `results.json`, `mcaf-router/tests/golden/*.jsonl` | すべて正確に一致 (注: `sha_hmac.jsonl` が言及のない 132 ベクトルを追加している) | **検証済み** |
| **§6 (57 行目)**: 「Python と Rust の移植は、特殊な空白の除去と不正 UTF-8 の置換文字数のみで異なる」 | FV-03 の実測 | **偽**: 敵対的な非整数 `reserved` で `genka.settle` が食い違う。UTF-8 の最大部分列の置換文字数は一致する (`1,3,2,1`) | **誤り (FALS-04d)** |

### 3.2 起草における過小表現・自己卑下の偏り (`過小表現`)

1. **中核となる 3 本柱の課題設定の欠落 (要旨と §1)**:
   - 現行の草稿は MCAF を「信頼をモデル規模に結び付けない」ことに狭く位置づけ、要旨でベンチマークの範囲を詫びることに費やしている。MCAF が解決する**3 つの具体的な工学課題**を完全に欠いている。
     1. **事後学習なしのオープンウェイト制御 (`事後学習なしのオープンウェイト制御`)**: 重みへの SFT/RLHF/DPO を要さず、ハードな実行境界、属性非依存ハザードゲート、暗号的承認を決定論的 Rust (`mcaf-router`) で外部から強制する。
     2. **階層別の計算資源最適化 (`階層別の計算資源最適化`)**: フロンティアモデルへの過剰投入と無統制の小規模モデル修復ループを、整数 `GENKA` 会計と、`T0 -> T1 (1B) -> T2 (26B/31B) -> T3 (120B) -> T4 (550B)` にわたる連続失敗上限付きルーティングに置き換える。
     3. **完全閉域対応によるデータ主権の保持 (`完全閉域対応によるデータ主権の保持`)**: 全層 `T0–T4` を商用の外部 API から切り離し、社会インフラ・製造・公共領域の組織が多層艦隊全体をオンプレミスまたは閉域網に配備できるようにする。
2. **経験的範囲と制御プレーンの形式的保証の混同 (要旨 6 行目)**:
   - 要旨を「結論はこの課題群、温度0、モデルごとに1つのプロバイダ経路に限定される」で締めると、**決定論的なアーキテクチャ上の保証** (パラメータ数ゼロの `mcaf-router` の全域性、`NO_EXIT` の吸収性、198 万状態・1.68 億遷移の検証、長さ前置 HMAC、`u64`/`u128` の GENKA、誤解除 0) が、あたかも温度 0 や OpenRouter に依存するかのように不当に弱められる。課題達成・遅延の経験的指標は範囲に縛られるが、決定論的な制御プレーンの不変条件は縛られない。
3. **状態空間検証の自己卑下による弱体化 (§5.4, 54 行目)**:
   - 「検査器は外部ソルバではなく自作のゼロ依存ツールで」と書くと、**本番 Rust 遷移関数に対する網羅的な具体的幅優先探索** (1,980,569 状態、168,348,365 遷移、P1–P6 で違反 0) が弱い代用品のように見える。直接の具体実行は、モデルからコードへの翻訳ずれを排除する。まず強みを述べ、次に正確な範囲 (固定の開始集合、文書化済みの P5 束縛なし `True` の例外) を簡潔に述べるべきである。
4. **T3 のトークン 46.9% 削減の埋没 (§5.1, 48 行目)**:
   - 検証済みの T3 G3 再生結果を「トークンは T4 で 9.6%、T3 で 46.9% を使わずに済んだ」と書くと、連続失敗上限付きルーティングの定量的な効果 (試行 `33 -> 18`、T3 で総トークン `46.9%` 削減、誤解除 `0`) が見えなくなる。誠実な 3 層艦隊再生の所見 (`1.80x–2.13x` のトークン超過。T3 の打ち切りの厳格化を動機づける) と並べて明確に示すこと。
5. **N=1 スクリーニングへの過剰に謙遜した「逸話的」という表現 (§6, 57 行目)**:
   - 24 試行・エラー 0・ハッシュ連鎖の T2 スクリーニングを「逸話的」と呼ぶのは、統制された決定論的スクリーニング実験を過小に表す。正確には**「N=1 の決定論的スクリーニング比較 (N=3 と合算せず、統計的に有意な順位づけには不十分)」**と呼ぶ。

---

## 4. Jxiv 草稿への具体的な改訂文案

以下は、`YAMRAIL_FLEET_JXIV_EN.md` と `YAMRAIL_FLEET_JXIV_JA.md` への較正済みの差し替え案で、4 つの事実誤り (`FALS-04a..d`) をすべて修正し、3 本柱の課題設定を明確に打ち出し、自己卑下の偏りを除き、厳密な科学的較正 (`N=3` と `N=1` の分離、`1.80x–2.13x` の 3 層超過の透明性、P5 の例外) を保つ。原本の §4.1 (英語) と §4.2 (日本語) に全文があり、ここでは各項目の要点を訳す。

### 4.1 英語版の改訂 (`YAMRAIL_FLEET_JXIV_EN.md`) の要点

- **出所の冒頭注記 (3 行目)**: コミット `80f282e`, `4c2245b`, `a406219`, `6823cd1`, `8358488` を挙げる。用語は `GLOSSARY_JA_EN.md` に従う。査読前。
- **要旨 (6 行目)**: モデルを含まない決定論的 Rust 制御プレーンに実行境界を集約する 5 層アーキテクチャとして MCAF を示し、(1) 事後学習なしのオープンウェイト制御、(2) 階層別の計算資源最適化、(3) 完全閉域対応によるデータ主権、の 3 つの障壁を明記する。決定論的な制御プレーンの検証 (エッジケース 398、敵対的監査 39、Rust 整合・不変量テスト 28、1,980,569 状態・168,348,365 遷移の網羅探索、P1–P6 で違反 0。束縛のないレガシー文脈に対する文書化済みの P5 例外 1 件を除く) と、範囲に縛られる経験的結果 (N=3 の 72 有効試行、ゲートあり腕 36/36 対ゲートなし各 5/18、G3 再生で T3 試行 33→18・T3 トークン 46.9% 削減・誤解除 0、T2 の N=1 スクリーニング) を分けて述べる。
- **§1 背景と課題設定 (9 行目)**: 事後学習なしの制御、階層別の計算資源最適化、完全閉域対応という 3 つの結合した工学課題を、番号付きで述べる。
- **§5.3 と §5.4 の精度向上**: 遅延比を `1.1x to 1.2x` から **`1.07x (31B) から 1.24x (26B)`** に、トークン比を **`1.80x (26B) から 2.13x (31B)`** に更新し、この超過が BENCH2/BENCH3 でほとんど収束しなかった `T3` の修復試行に由来することを明記して、より厳格な `T3` 打ち切りまたはトリアージから `T4` への直接ルーティングの動機とする。§5.4 では「検査器は外部ソルバではなく自作のゼロ依存ツール」を、本番 Rust 遷移関数に対して直接実行される網羅的幅優先探索であり、抽象モデルからコードへの翻訳ずれを排除する、という強みから始める記述に置き換え、範囲 (9 開始文脈、85 イベント類、固定の開始集合) と文書化済みの P5 例外 (ルーター `resume` とモード `grant_exit` の `to_sha256 = None`、ルーターの 15,613 辺。本番入口は必須の遷移ハッシュで閉じる) を簡潔に述べる。
- **§6 較正された範囲と整合の記述 (57 行目)**: 経験的測定の範囲 (3 課題、温度 0、モデルごとに 1 経路、無料枠の T4 遅延にはキュー待ちを含む。`N=3` は温度 0 で独立標本ではなく決定論的再実行。`N=1` の T2 は N=3 と合算しないスクリーニング比較。T1 データ、層別安全率、有料 T4 原価は未測定。オフライン再生は層をまたぐステートレスな試行の転用を仮定する) と、制御プレーンの不変条件 (全域性、`NO_EXIT` の吸収性、`GENKA` の checked 算術、長さ前置 HMAC の束縛) が `mcaf-router` の決定論的性質であることを分けて述べ、コミット `8358488` の独立反証が次版に向けて残した整合・堅牢化の項目を挙げる。

### 4.2 日本語版の改訂 (`YAMRAIL_FLEET_JXIV_JA.md`) の要点

原本 §4.2 は日本語で書かれており、冒頭注記 (3 行目)、要旨 (6 行目)、§1 の 3 本柱の課題設定 (9 行目) の差し替え文を含む。内容は §4.1 と対応し、本書の §3.2 の指摘を反映している。

---

## 5. 訳者追記: 各欠陥がコミット `0192142` でどう閉じられたか

以下は、本書の指摘に対する修正の対応表です (実装と検証は `0192142`、論文原稿の最終ロックは `2e2edf3`)。

| ID | 修正 (Rust と Python の双方) | 回帰テスト / 検証 |
|---|---|---|
| **FALS-01** | `TOPUP_CLEARABLE = {HOLD_GENKA_BUDGET_EXCEEDED, HOLD_GENKA_PROMOTION_DENIED}`。`topup_clear` が解除するのは予算不足のみで、`HOLD_GENKA_RATE_UNPINNED` / `_ARITHMETIC_ERROR` / `_CONTEXT_LIMIT` / `_SETTLEMENT_OVERRUN` は HOLD のまま fail-closed になる。探索器のオラクルも同じ集合に限定。 | 反証テスト (Python 15/15、Rust 7/7)、Rust `fals01_topup_only_cures_budget_shortfalls`、エッジケース EC-03 |
| **FALS-02** | 負 (または非整数) の `topups` は破損状態。稼働中の文脈は `HOLD(ROUTER_UNKNOWN_STATE)` になり、`topup_clear` は解除しない。 | Rust `fals02_corrupt_topups_fail_closed`、エッジケース EC-03 |
| **FALS-03a/b** | `genka.settle` は、`u64` 整数でない `reserved` (文字列、`None`、リスト、`NaN`/浮動小数、`bool`、負数、範囲外) に対し、例外も黙った通過もなく `HOLD_GENKA_ARITHMETIC_ERROR` で fail-closed になる。有用な使用量がなければ予約額を保ち `usage_missing` も付く。 | Rust `fals03_settle_rejects_every_non_u64_reserve`、エッジケース EC-03、golden `genka.jsonl` を再生成 |
| **FALS-03c** | 指紋正規化の行トリムを、Unicode White_Space (Rust の `char::is_whitespace()` と同じ集合) に揃えた。`\x1c`〜`\x1f` は両実装で保持される。不正 UTF-8 の置換文字数は元から一致。 | エッジケース EC-03、golden `fingerprint.jsonl` |
| **FALS-P5 / FV-01** | 本番入口 `new_production_ctx` (遷移ハッシュなしの不可逆文脈は `HOLD(MISSING_TRANSITION_HASH)` で生まれる)、`resume_verified`、`Mode::grant_exit_verified` を追加。既定の `Mode` は、束縛のない `SIGNOFF_IRREV` 出口を、リテラル `True` でも拒否する。束縛のないリテラル `True` は `Mode::new_legacy_unbound()` / `Mode(legacy_unbound=True)` と旧 `resume(True)` の単体テスト互換経路に隔離され、`test_redteam_adversarial.py:540` は変更なしで合格する。 | Rust `fv01_production_entry_points_require_the_transition_hash`、`fv01_mode_default_refuses_unbound_irreversible_exit`、エッジケース EC-05、SIEVE の P5 検査 |
| **FALS-EXP** | `sieve_explore.rs` の開始集合に、直接 `T3` (`promos=0, global_left=8`) と、直接トリアージ `T4` の可逆/不可逆/束縛 (`global_left` 8 と 7)、本番ビルダ開始 (`HOLD(MISSING_TRANSITION_HASH)`) を追加。探索イベントに `resume_verified(*)` を追加。 | 再探索: 到達可能 2,639,937 状態、234,954,393 遷移、P1〜P6 で違反 0。旧 `resume(True)` の束縛なし受理は 16,413 辺 (レガシー経路)、`resume_verified` は束縛なし文脈を 0 件受理 |
| **FALS-04a〜d** | 要旨を `2/12` 対 `0/12` (ゲートあり腕では `1/6` 対 `0/6`) に修正。出所に `8358488` と最終検証コミットを追加。再生比を `1.07x` / `1.24x` と `1.80x`〜`2.13x` に修正。§6 の整合の記述を、検証済みの正確な挙動に置換。3 本柱を要旨と §1 に配置。 | `test_falsification_8358488.py` の FV-04 検査、`docs/mcaf/jxiv_draft/` (凍結: `SHA256SUMS.txt`) |

最終的な検証結果: `cargo test` 40 件合格 (反証 7 + 整合・不変量 33)、警告 0、clippy 警告なし。Python 反証 15/15、敵対的監査 39/39、エッジケース 407/407、`tools/audit.sh` AUDIT PASS、`9a960a8` に対する凍結パスの差分は空。
