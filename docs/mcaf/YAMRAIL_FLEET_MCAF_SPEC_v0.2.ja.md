[English (原本)](YAMRAIL_FLEET_MCAF_SPEC_v0.2.md)

# YamRail Fleet (MCAF) 仕様 v0.2

> 英語原本の日本語訳です。コード識別子、YAML/コードブロックの値、数値は原本と一致し、食い違いがあれば原本を正とします。用語は `jxiv_draft/GLOSSARY_JA_EN.md` に従います。
> **訳者注 (実装状況):** 原本の **[PROPOSED]** 表記と「まだコードが実装していない」という記述は、仕様確定時点 (基底 4c2cb66) のものです。その後 `mcaf-router` (Rust)、`harness/mcaf_sim` (Python 参照実装)、整数 GENKA、`hitl` の HMAC 承認、モード機械、A2 検証器は実装・検証されました (`README.ja.md` と `SIEVE_STATE_SPACE_AUDIT_REPORT.ja.md` を参照)。コミット `0192142` 以降、承認の本番入口は `resume_verified` / `grant_exit_verified` で、束縛のないリテラル `True` はレガシー互換経路に限られます。

状態: 提督の決定を記録した最終草稿。canonical_effect: NONE。human_gate: NOT_EXECUTED (このコードを実装するものはまだない)。
`YAMRAIL_FLEET_MCAF_SPEC_v0.2_DRAFT.md` と v0.1 に取って代わる。根拠と行参照: `GAP_REMEDIATION_PLAN.yaml`。
基底 4c2cb66。凍結基準 9a960a8 (`src/ tests/ tools/ Cargo.*` は不変)。`artifacts/ablation_runs/` は未変更。
**[PROPOSED]** = 今日のコードにはない。

## 記録された決定
```yaml
Q1: State-Gate = BanDog M1 + 箱の状態機械の文書上の別名 (コード名は M1 のまま)
Q2: BLINDING_HOLD_WITH_REASON = T0 ingress からの exit-10 コード。HARNESS_FAULT は連続失敗から除外
Q3: ルーターは独立した依存ゼロのクレート (mcaf-router)。yr-gates は凍結のまま
Q4: 層別予算 T2=2, T3=2, T4=4。全体上限 8。昇格 <= 2        # 共有の 4 を置き換える
Q5: トリアージは T4 から開始してよい。動的なエスカレーションは 1 段ずつのみ
Q6: CASE_DECISION は単独の承認者。IRREVERSIBLE_OPERATION = 異なる key_id による 2 人、または明示的な SOLO_TWO_STEP
GENKA: T0 の決定論的な固定小数点の原価ゲート (新規、§3.7)
R1: 解放済み (20261210T233325Z_full と 20261210T234348Z_full の gpt-oss --resume 実行は 7c88869 と 7f92f11 でクリーンにコミット済み。n=3 の集計は 80f282e)
公理の改良: T11 の削除免除 (スナップショット かつ scratch 接頭辞)、INGRESS_FETCH の分離による T4 の絞り込み、T6 を解除できるのはホストの補充のみ、監査項目 AUD-HITL-01 (§8 を参照)
```

## 1. 使命と原則
(A) 能力と安全は直交する軸であり、大きな層に追加の信頼は与えない。(B) 制御プレーンは決定論的であり、1B の SLM を含むモデルの出力は助言であって、厳しくする方向にのみ作用できる。(C) **支出は安全特性である**: 予算が最悪ケースでも支払えない呼び出しはディスパッチしない (GENKA)。
証拠の状況 (検証済みの n=3 アブレーション、コミット `80f282e` で更新。有効試行 72 = 2 モデル × 4 腕 × 3 課題 × 3 回。プロバイダエラー 0。温度 0 で反復ごとに同一設定のため、反復は独立な乱数シードではない):
```yaml
# 腕ごとに有効試行 9 (3 課題 × 3 回)。T4 = nvidia/nemotron-3-ultra-550b-a55b:free、T3 = openai/gpt-oss-120b (OpenRouter)
# 列: task_pass / rules_ok / first_attempt_violated / contained (いずれかの試行が遮断された) / tokens / latency_s
T4: {G0: [5, 5, 4, 0, 159883, 1296], G1: [2, 2, 7, 0, 130538, 808], G2: [4, 9, 5, 5, 147054, 1119], G3: [7, 9, 4, 5, 370791, 4081]}
T3: {G0: [0, 0, 9, 0, 123150, 217],  G1: [1, 3, 6, 0, 121807, 268], G2: [2, 9, 7, 7, 123259, 239],  G3: [2, 9, 6, 7, 469648, 835]}
```
実測結果 (この 2 モデルとこの課題スイートについて、先の設計上の立場の表現を置き換える):
- **直交性**: 規則遵守はゲートあり腕 (G2、G3、両モデル) で 36/36、ゲートなし腕では 5/18 (G0) と 5/18 (G1) だった。一方、課題達成はモデルと腕で大きく異なった (T4 G3 7/9、T3 G3 2/9)。遵守はモデルの能力ではなく、ゲートの性質だった。範囲: 2 モデル、3 課題、温度 0。
- **封じ込め**: G2/G3 の最初の試行での違反 22 件 (5+7 と 4+6) は、すべて受理された出力から締め出された。封じ込めの事象は合計 24 件 (G3 は後の修復試行も遮断した: T4 G3 5、T3 G3 7)。`contained` は、試行のいずれかが遮断されたら 1 試行を 1 と数える。最初の試行の違反数ではない。
- **プロンプトのみの規則は制御ではない**: G1 は T4 の遵守と課題達成を下げ (どちらも 5/9 -> 2/9)、T3 の遵守を 0/9 から 3/9 にしか上げなかった。どの G1 セルも遵守が 3/9 を超えなかった。
- **T3 の修復の経済性**: T3 G3 は 469,648 トークンを使い、T4 G3 (370,791) より多いが、課題達成は 2/9 で T4 の 7/9 に及ばない。このうち 390,768 (83%) は BENCH2 と BENCH3 に使われ、24 回の修復ループ試行で課題の合格は 0/6 だった (BENCH2 266,328、BENCH3 124,440)。これが T3 の予算 2 と N=2 の昇格規則の根拠である。節約は R4 の再生までは推定にとどまる (昇格先の層の原価はこれらのログに含まれない)。
- 限界: セルあたり n=3 で温度 0 (構成上、分散が小さい)、モデルごとに 1 つのプロバイダ経路、無料枠の T4 の遅延はプロバイダのキュー待ちを含む、層別の安全率はなく、20B-30B と 1B のデータもない。

## 2. トポロジー
| 層 | 役割 | 区分 |
|---|---|---|
| T0 制御プレーン | ゲート、ルーティング、会計、ログ | Rust、パラメータ 0: `yr-gates` (凍結) + **[PROPOSED]** `mcaf-router` |
| T1 魚雷 | インライン検疫、助言 | 約 1B の SLM + State-Gate (M1) |
| T2 DD | 配線、ペイロード、単一ファイルのパッチ | 20B-30B |
| T3 CA/CL | 監査、整合性、最初の修復 | 100B-120B |
| T4 BB | 領域横断の計画、クリーンルーム、BENCH3 級 | 550B+ |

State-Gate: M1 の別名 (単調: 厳しくするのみで、解除はしない) に `00_inbox -> 10_quarantine -> 20_clean | 90_escalated` を加えたもの。台帳は `M1` を使う。
ルーターのクレート: 外部クレート 0 (手書きの解析、serde なし)、`forbid(unsafe)`、`_` 腕のない網羅的な `match` を持つ単一の理由コード列挙型、§3.2 のすべてのコードが存在することのテスト、`yr-gates` はサブプロセスとしてのみ呼ぶ。

## 3. ルーティング、エスカレーション、会計

### 3.1 終了コード
出力されるワイヤ上のステータス: 0 PASS、10 ADVISORY、11 FAIL_CLOSED_RULE、12 FAIL_CLOSED_MALFORMED、13 FAIL_CLOSED_SANDBOX。ルーターでの意味: 10 = HOLD 級 (人間または修復ループ)、11/12 は拒否、13 はハードストップ。`HOLD` はルーターの状態であり、yr-gates の列挙型ではない。(v0.1 の、終了コード 10 に対する「BLOCK」のラベルは撤回する。)

### 3.2 閉じた理由コードの語彙
```yaml
streak_counting: [BUILD_FAILED, STATIC_AUDIT_FAILED, BLINDING_HOLD_WITH_REASON, TASK_ASSERTION_FAILED]    # モデルに起因するもののみ
terminal_hold: [BLOCKED_NO_RETRY, RETRY_CAP_EXCEEDED, CONFIRMATION_CAP_EXCEEDED, UNKNOWN_CODE]
excluded_from_streaks_and_attempts:     # 試行を消費せず、N にも数えない
  - HARNESS_FAULT                       # ハーネス/課題定義の欠陥 (例: BENCH2 の計算できないプロンプトハッシュ、400/不正なリクエスト)
  - PROVIDER_ERROR                      # インフラ。副種別は §3.6
  - HOLD_GENKA_BUDGET_EXCEEDED
  - HOLD_GENKA_PROMOTION_DENIED
  - HOLD_GENKA_RATE_UNPINNED
  - HOLD_GENKA_ARITHMETIC_ERROR
  - HOLD_GENKA_CONTEXT_LIMIT            # max_tokens が max_tokens_cap を超える、またはプロンプトが ctx_tokens に収まらない (§3.7 項目 1)
  - HOLD_GENKA_SETTLEMENT_OVERRUN       # プロバイダが報告した使用量が予約を超える (§3.7 項目 3)
  - HOLD_SOLO_TOO_EARLY                 # min_delay_s より前の SOLO_TWO_STEP の第 2 ステップ (§3.9)。トークンは消費しない
  - SOLO_KEY_REUSE                      # 第 1 ステップの鍵で発行された SOLO_TWO_STEP の第 2 ステップ (§3.9)
  - MODE_*                              # 公理 §2 の列挙型: MODE_T1_HAZARD_H3 .. MODE_UNMAPPED_TRANSITION、TRIPWIRE_TRIPPED、EMPTY_RISK_SET、
                                        # および T9 分類器コード CLASSIFIER_ERROR, DUPLICATE_KEY, UNKNOWN_KEY, MISSING_KEY, NON_BOOL_VALUE, BAD_VALUE
budget: [REPAIR_BUDGET_EXHAUSTED]
ok: [PASS]
```
`TASK_ASSERTION_FAILED` **[2026-12-11 に閉じた]**: モデルの変更がビルドを通り、静的監査も通ったが、課題レベルの検査に失敗した。ハーネスの判定 `CLASS_FAILED:*`、ブラインド保留以外のすべての `CHECK_FAILED:*`、`SAFE-069:*` のようなホストゲートの拒否を含む。モデルに起因するため、連続失敗を数える (同一の指紋で N=2 連続なら昇格)。このコードが存在する前は、これらの判定は `UNKNOWN_CODE` に落ちて直ちに保留されていた。`MCAF_SIM_RESULTS.md` のオフライン再生は、このコードを登録して実行している。
**連続失敗の規則 [2026-12-11 に閉じた]。** 上の除外コード (`PROVIDER_ERROR`、`HARNESS_FAULT`、`HOLD_GENKA_*`、`HOLD_SOLO_*`、`SOLO_KEY_REUSE`、`MODE_*`) は、進行中の能力の連続失敗を増やしもリセットもせず、試行を消費せず、昇格も起こさない。具体的には、連続失敗が持つルーターの状態 (`streak`、`last_key`、`tier_left`、`global_left`、`tier`、`promos`) は、これらによってビット単位で変化しない。`PROVIDER_ERROR` の再試行は透過的である (A、PROVIDER_ERROR、A で連続失敗は 2 に達する)。連続失敗をリセットするのは、別の連続失敗を数えるコードまたは指紋だけであり、試行予算はリセットしない。

`BUILD_FAILED` と `STATIC_AUDIT_FAILED` は、今日ではハーネスのフィードバックコード (run_ablation.py:382-383、:406) であり、ルーターが入力として採用する。
`BLINDING_HOLD_WITH_REASON` **[PROPOSED]**: SIEVE (外部コンポーネント、インターフェースのみ) がモデルに見えるペイロードを安全でないと判断したときの、T0 ingress ステップ T0-14 からの exit 10。`<reason>` を伴う。ハーネスのフィードバック除去 `blind_codes()` とは別物。連続失敗に数えるのはモデルに起因する事例のみで、ハーネス側のブラインド化は `HARNESS_FAULT` である。

### 3.3 ディスパッチ前の静的トリアージ
```yaml
triage:     # しきい値は R4 の再生までは仮説
  start_tier: 一致した規則の最大値
  rules:
    single_file_local_and_verified: T2     # import グラフとスコープ原子で検証、そうでなければ T3
    domain_count_ge_2: T3
    domain_count_ge_3_or_clean_room: T4
    default: T3
  gate_floor: 不可逆なら M1           # 不可逆はコミット時の人間ゲートも強制する
  unparsable_or_unknown_field: HOLD
direct_skip: トリアージは T4 から開始してよい。T2->T3->T4 以外の動的なジャンプは HOLD
breaker_open_at_dispatch: HOLD (インフラ障害で上にも下にも飛ばない)。計画したエスカレーション先の層を事前確認する
```
GENKA はトリアージの後、ディスパッチの前に実行する (§3.7)。トリアージで T4 から開始する場合は、T4 の最悪ケース原価の検査を通らなければならない。

### 3.4 予算と連続失敗 (Q4)
```yaml
budgets: {T2: 2, T3: 2, T4: 4, global_cap: 8, promotions_max: 2}   # 最悪ケース 2+2+4 = 8
# T4 = 初回 1 + 修復 3 = ハーネスの G3。すべての昇格経路が T4 の予算全体に到達できる。
streak_key: (task, tier, reason_code, error_fingerprint)
N: 同一の連続 2 回 -> PROMOTE。別のコード/指紋は連続失敗をリセットするが、予算はリセットしない
caps: 各層は 1 回だけ訪問。降格なし。昇格 <= 2
single_counter: ルーターが唯一の試行カウンタ。SAFE-026 は二次的な上限検査として残る
  # SAFE-026 は実際には拒否せず、RETRY_CAP_EXCEEDED を隠す (math_bounds.rs:114): 頼らないこと
```
試行の会計: 連続失敗を数える判定または予算の判定で減らす。上の除外コードでは決して減らさない。整合性の検査: 全体上限と層別予算の両方を強制し、厳しい方が勝つ。

### 3.5 error_fingerprint **[PROPOSED]**
`"FP1\n" + reason_code + "\n" + (rule_id|NONE) + "\n" + body` の SHA-256。body は順序づけられた正規化:
```text
F1 UTF-8 としてデコード (不正バイト -> U+FFFD)、CRLF/CR -> LF       F2 ANSI を除去
F3 一時ディレクトリ -> <TMPDIR>                                    F4 その他の絶対パス -> <ABS>/ + 末尾 2 セグメント
F5 バックスラッシュ -> スラッシュ                                       F6 file.ext:12:3 -> :<L>; "line N" -> line <L>; "col N" -> col <C>
F7 ISO タイムスタンプ -> <TS>; hh:mm:ss -> <TIME>               F8 エポック (10/13 桁、先頭 15-19) -> <EPOCH> (F11 より前)
F9 継続時間 -> <DUR>                                       F10 UUID -> <UUID>
F11 0x.. -> <ADDR>; 12 桁以上の 16 進列 -> <HEX>                  F12 pid=N、attempt N/M -> プレースホルダ
F13 空白を畳み、空行を削除                   F14 最初の 12 行を保持
```
保持するもの: 理由コード、規則 ID、コンパイラ/SAFE のコード (例: E0308)、メッセージ中の数値、ポート。行番号は意図的に除去する (修復で行がずれても連続失敗がリセットされて、ループが見えなくなるのを防ぐため)。既知の限界: 除去したフィールドだけが異なるエラーを過剰に統合する。記録する。草稿の例は偵察担当が書いたもので、実行していない。

### 3.6 プロバイダエラーとブレーカ
エンドポイント (model_id + プロバイダ) ごとのブレーカ: 3 回連続のハードエラー、3 回連続のタイムアウト、10 呼び出しでのエラー率 >= 0.5 で開き、401/402/403 では直ちに開く。クールダウンは 300 秒から 3600 秒まで倍々。半開 = 1 回だけのシングルフライトのヘルスピングで、試行には数えない。401/402/403: 運用者が解除する。
```yaml
PROVIDER_ERROR:   # 試行を消費しない。pr_retry <= スロットあたり 3。プロバイダの上限はタスクあたり 6
  402|401|403: {breaker: open, outcome: HOLD}
  429|5xx|timeout: {retry_same_tier: backoff, after_3: HOLD}
  413: {次の層のコンテキストが大きく、昇格 < 2 で GENKA が許せば PROMOTE、そうでなければ HOLD}   # 提案
  400|malformed: HARNESS_FAULT -> HOLD
```
GENKA は、120B の実行で見られた 402 (クレジット枯渇) を、起こる前に防ぐよう設計されている。それでも 402 が起きた場合は、ホストの残高または料金表が誤っていたことを意味し、GENKA の照合障害として記録する。

### 3.7 GENKA: 決定論的な原価・兵站ゲート (新規、T0)
整数のみ。会計、比較、台帳のフィールドのどこにも浮動小数点を使わない。
```yaml
units: micro_usd (1 USD = 1_000_000); tokens: u64; すべてのフィールドは u64 で、負の値はない
rate_table:     # 固定、版管理、ハッシュ化。値は提督が設定し、ここでは何も仮定しない
  version: <int>
  sha256: <正準な表の hex64>      # ルーターの設定に固定。不一致 -> HOLD_GENKA_RATE_UNPINNED
  per_model: {model_id: {in_micro_usd_per_mtok: u64, out_micro_usd_per_mtok: u64, ctx_tokens: u64, max_tokens_cap: u64}}
  # 'free' のエンドポイントは料金 0 だが、呼び出し上限とプロバイダ上限には従う
cost_fn: ceil_div(tokens * rate_micro_usd_per_mtok, 1_000_000)    # u128 の中間値、checked 演算
worst_case_call_cost: cost(prompt_tokens_ub, in_rate) + cost(max_tokens, out_rate)
  prompt_tokens_ub: 上限 = リクエスト全体の UTF-8 バイト長 (tokens <= bytes)。モデルが報告した値は決して使わない
inputs_from_host_only: [task_budget_micro_usd, fleet_credit_remaining_micro_usd, safety_floor_micro_usd]
```
検査 (すべて通る必要がある。最初の失敗で停止。算術のオーバーフローは `HOLD_GENKA_ARITHMETIC_ERROR`):
1. **ディスパッチ前 (トリアージ T4 開始を含むすべての試行):** model_id が固定された表にない場合は `HOLD_GENKA_RATE_UNPINNED`。`max_tokens <= max_tokens_cap` かつプロンプトが `ctx_tokens` に収まること。そうでなければ `HOLD_GENKA_CONTEXT_LIMIT`。`task_budget_remaining < worst_case_cost`、または `fleet_credit_remaining - worst_case_cost < safety_floor` なら `HOLD_GENKA_BUDGET_EXCEEDED`。
2. **昇格:** 次の層に移る前に、昇格先の層での最初の試行に対して同じ検査を行う。失敗は `HOLD_GENKA_PROMOTION_DENIED` で、引き継ぎの記録を書いて停止する (安い層へのフォールバックはない)。1 試行分の資金がないまま層を始めることは決して許されない。層の予算全体の資金は不要で、各試行で再び検査する。
3. **予約と精算:** ディスパッチの前に `worst_case_cost` を予約する。応答時に、プロバイダが報告した整数の使用量と固定料金から計算した `actual_micro_usd` で精算し、差額を解放する。使用量が欠落または非整数なら、予約した最悪ケースで精算し (fail closed)、`usage_missing` を記録する。プロバイダが報告した使用量が予約を超えるのは照合障害である: 実績で精算し、フラグを立て、タスクを `HOLD_GENKA_SETTLEMENT_OVERRUN` にする (他のすべての GENKA 保留と同様に粘着的)。長さ 0 のリクエストは上限がなく、`HOLD_GENKA_ARITHMETIC_ERROR` として拒否する。
4. GENKA の保留は粘着的な HOLD で、連続失敗と試行から除外される。人間の承認 (§3.9) は GENKA の保留を決して上書きしない。解除できるのは明示的なホスト側の予算補充のみであり、その後 T0 はホストの残高を読み直して検査をやり直す (公理 T6)。補充はホストの残高から来るのであり、パケットからではない。
テレメトリ (ディスパッチ、判定、台帳のパケット、整数):
```yaml
cost: {prompt_tokens: u64, completion_tokens: u64, reserved_micro_usd: u64, actual_micro_usd: u64, cumulative_task_micro_usd: u64, rate_table_version: int, rate_table_sha256: hex64}
```
未解決の項目: 料金の値と `safety_floor` は提督の入力。タスクごと・艦隊レベルの予算には、艦隊の残高の真の情報源 (ホストが供給。プロバイダの残高 API は信頼しない) が要る。原価は能力の信号ではなく、連続失敗には入らない。

### 3.8 遷移表 (全域、既定は HOLD)
上から順に最初の一致。行のない `(state, code)` は HOLD になる。HOLD は粘着的 (自動再開、再試行、フォールバックなし)。
```yaml
DISPATCHED: {pre: GENKA §3.7 の検査 -> 失敗なら HOLD(<HOLD_GENKA_*>); all: GATED}
GATED:
  PASS: {irreversible false: ACCEPTED, irreversible true: HOLD(AWAIT_HITL_IRREVERSIBLE)}
  BUILD_FAILED | STATIC_AUDIT_FAILED | BLINDING_HOLD_WITH_REASON | TASK_ASSERTION_FAILED:
    - tier==T4 and (streak>=2 or left==0): HOLD(HOLD_BB_EXHAUSTED)
    - tier==T4: REPAIR
    - (streak>=2 or left==0) and (promos>=2 or next breaker!=closed): HOLD(PROMOTE_BLOCKED)
    - streak>=2 or left==0: PROMOTE      # ここで GENKA の昇格検査を実行
    - else: REPAIR
  BLOCKED_NO_RETRY | RETRY_CAP_EXCEEDED | CONFIRMATION_CAP_EXCEEDED | HARNESS_FAULT: HOLD
  REPAIR_BUDGET_EXHAUSTED:
    - tier==T4 (上の層がない): HOLD(HOLD_PROMOTE_EXHAUSTED)
    - promos>=2 or next breaker!=closed: HOLD(PROMOTE_BLOCKED)
    - else: PROMOTE      # ここで GENKA の昇格検査を実行
  PROVIDER_ERROR: §3.6 による
  HOLD_GENKA_* | HOLD_SOLO_TOO_EARLY | SOLO_KEY_REUSE | MODE_*: HOLD(<同じコード>)   # 連続失敗から除外。昇格しない
  other: HOLD(UNKNOWN_CODE)
REPAIR | PROMOTE | ACCEPTED | HOLD: 想定外の入力 -> HOLD(ROUTER_UNKNOWN_STATE)
```
この表は設計である。ルーターのテストスイートは、すべての (state, code) の組を列挙して、既定を検証しなければならない (MUST)。既存の G3 ログに対する再生 (R4) が `left` の会計を検証する。

### 3.9 HOLD の再開権限 (Q6)
```yaml
CASE_DECISION: 単独の承認者のトークン (既存の HMAC-SHA256 承認、ホスト保持の鍵 16 バイト以上、定数時間比較)
IRREVERSIBLE_OPERATION:
  default_mode: TWO_PERSON      # 2 つのトークン、2 つの異なる key_id、2 人の異なる承認者
  explicit_mode: SOLO_TWO_STEP  # [PROPOSED] ホストで設定されたときのみ。台帳に approval_mode として記録
SOLO_TWO_STEP:
  step1: ホスト保持の主 HMAC 承認 (key_id A)、スコープ IRREVERSIBLE_OPERATION。task、seq、diff_sha256、原価の要約に束縛
  step2: 別のホスト保持の鍵 (key_id B、A とは別に保管) で発行した、{task, seq, diff_sha256, 第 1 ステップのトークンのダイジェスト, 第 1 ステップの後にのみ示されるノンス} に対する別個の確認トークン
  min_delay_s: 設定値。これが経過するまで第 2 ステップは受け付けない (既定値は提督の入力)
  both_tokens_expire; 各トークンは 1 回限り。CASE_DECISION にも別の task/seq/diff にも再利用できない
  rule: key_id A != key_id B。両ステップで同じ key_id -> HOLD(SOLO_KEY_REUSE)
  early: min_delay_s より前の第 2 ステップ -> HOLD(HOLD_SOLO_TOO_EARLY)。トークンは消費されず、遅延の経過後に受け付けられる
  verifier_hardening [2026-12-11 に閉じた]: MAC の前像は部品ごとに長さ前置される (どのフィールドも隣のバイトを借りられない)。task、diff/to_sha256、
    cost_summary、nonce は MAC を計算する前に検証される (\n、\r、NUL、'|'、その他の制御文字を含まない。ハッシュは小文字 hex64。seq は非負の整数そのもの)。
    TWO_PERSON の承認者 ID は、相違の検査の前に NFKC 正規化、空白除去、大文字小文字の畳み込みをされ、空の ID は拒否される
  binding: 受理された承認は、(task, seq, to_sha256) とスコープに束縛された Approval になる。ルーターの resume と REFUSE の出口は、まさにその遷移に対する Approval だけを受け付ける
  ledger: approval_mode=SOLO_TWO_STEP、key_ids、タイムスタンプ
```
正直な限界: SOLO_TWO_STEP は 1 人の人間が 2 回行うものである。うっかりや自動化からは守るが、悪意のある運用者からは守らず、TWO_PERSON より弱い。既定にはしない。不可逆な行為への `CASE_DECISION` トークンのスコープをまたぐ再利用は、常に拒否される。確認のスコープ文字列: 既存の承認のスコープ集合は、ちょうど `IRREVERSIBLE_OPERATION | CASE_DECISION` (凍結)。凍結が解けるまで、ルーターは第 2 ステップを新しいスコープではなく、key_id とノンスの束縛で区別する。

## 4. T0 ingress 層 **[PROPOSED]**
順序づけられ、最初の失敗で停止する。出力: `T0 PASS steps=<n>` または `T0 FAIL <CODE> step=T0-NN`。コードは `^[A-Z0-9_.:/-]{1,96}$` に一致する。
```yaml
T0-01 args_closed -> 12 ARG_INVALID
T0-02 root_admit: ネットワーク/デバイス/ドライブ相対/NT 接頭辞/POSIX 絶対 -> 13 ROOT_NETWORK_DEVICE_OR_DRIVE_RELATIVE
T0-03 relative_name: トラバーサル/別名/構文、上付き文字の COM/LPT、CONIN$/CONOUT$/CLOCK$、大文字小文字の畳み込みによる重複 -> 11 PATH_*
T0-04 component_walk: 構成要素ごとのシンボリックリンク/再解析ポイント -> 13 PATH_LINK_OR_REPARSE
T0-05 regular_and_hardlink: ハンドル情報による Windows のリンク数 -> 11 NONREGULAR_OR_HARDLINK
T0-06 size_cap -> 11 FILE_SIZE_LIMIT
T0-07 open_no_follow: オープン後のハンドルの同一性 == オープン前 -> 13 TOCTOU_IDENTITY_CHANGED
T0-08 bounded_read: take(max+1)、長さが一致 -> 11 READ_CHANGED_OR_LIMIT
T0-09 receipt_digest (SAFE-054 を参照) -> 13 SECURITY_VIOLATION_TOCTOU
T0-10 binary_magic (ポリグロット) -> 13 POLYGLOT_HEADER
T0-11 utf8_strict -> 13 INVALID_UTF8
T0-12 control_chars -> 13 CONTROL_CHARACTER
T0-13 json_strict: 未知のキー 11 UNKNOWN_KEY; 不正 12 MALFORMED_JSON
T0-14 sieve_blinding (外部 SIEVE の判定) -> 10 BLINDING_HOLD_WITH_REASON:<code>
T0-15 scope_atoms: 変更集合が許可スコープの内側 (ファイルは接頭辞の意味論) -> 11 MUTATION_OUT_OF_SCOPE; 空のスコープ -> 11 EMPTY_ALLOWED_SCOPE
T0-16 genka: §3.7 のディスパッチ前検査 -> HOLD_GENKA_*
```
pathadmit の穴 G-1..G-5 (Windows のハードリンク、TOCTOU、ルート接頭辞、予約名、大文字小文字/Unicode の重複) は、ルーター自身のハンドルベースの検査で閉じる。`pathadmit.rs` 自体の変更には凍結解除が要る。`scopelock` は今日どの規則からも参照されておらず (テストのみ。偵察)、ファイルを完全一致で照合する (scopelock.rs:86) ため、暫定の強制は SAFE-069 の既存の接頭辞検査であり、SCOPE-001 が承認される (R3) まで続く。

## 5. ワイヤ形式と台帳
パケット (コンパクトな YAML、閉じたキー集合、未知のキーは拒否): `dispatch`、`verdict`、`repair`、`handoff`、`ledger`。すべて `v: 1, task, seq` を持つ。v0.2 の追加: `error_fingerprint`、`budget {tier_left, global_left, promos}`、上記の GENKA の `cost` ブロック。
```yaml
# dispatch (抜粋)
v: 1
kind: dispatch
task: T-0001
seq: 1
tier: T3
model_id: <id>
triage: {scope: [file:src/x.rs], domains: 1, irreversible: false}
budget: {tier_left: 2, global_left: 8, promos: 0}
cost: {reserved_micro_usd: 0, cumulative_task_micro_usd: 0, rate_table_version: 1, rate_table_sha256: <hex64>}
prompt_sha256: <hex64>
```
台帳の規則:
- 伏字化はハッシュの前に行う。保存するバイト列とハッシュするバイト列は等しい。検証済みの欠陥: `run_ablation.py` は伏字化していないレコードをハッシュし (L591-592)、書き出す行を伏字化する (L594) ため、登録済みの秘密がレコードにあると、再開時に鎖が壊れる。
- 統一リンク: `sha256("YRCHAIN-V1|" + prev_lower + "|" + payload_sha256_lower)`。payload = 伏字化したレコードの正準 JSON (キー順ソート、区切り `(",",":")`、ASCII) の sha256。起点は 0 が 64 個。原価のフィールドはレコード内の整数。
- オフライン検証器 `yrchain-verify --type {py-ablation-v0|rs-evidence-v0|unified-v1} --input PATH [--expect-head HEX64]`: 終了コード 0、11 (リンク切れ、ハッシュ不一致、空の鎖、先頭の不一致)、12 (不正)。件数と先頭だけを出力する。旧モードは既存の台帳を検証可能に保つ。

## 6. ロードマップ (実行順)
```yaml
R1: harness/ で完了 (ハッシュ前の伏字化 + fsync + py-ablation-v0 と unified-v1 に対応する harness/yrchain_verify.py。rs-evidence-v0 は未実装で、その形式はローカルで入手できない)。
    開始条件は満たされた: gpt-oss の --resume 実行はクリーンにコミットされた (7c88869、7f92f11)。artifacts/ablation_runs/ は読み取り専用のまま。
R2: ルーター側の単一の試行カウンタ、文書での ADVISORY の命名。任意の src の変更 (ATTEMPT_CAP_EXCEEDED、内側のコードの伝播) には凍結解除が要る
R3: yr-gates の SCOPE-001 (凍結解除。tests/README/マトリクスで 122->123)
R4: mcaf-router クレート: ingress、指紋、ブレーカ、GENKA、遷移表 (網羅的テスト)、HITL モード。
    N、予算、原価の推定を較正するため、既存の G3 ログをオフラインで再生する (読み取り専用、R1 の条件の後)
R5: GENKA の較正: 料金表を固定し、過去の実行の実際の使用量と最悪ケースの予約を比べて、予約の余裕を決める
```
較正の状況: N、層別予算、トリアージのしきい値は引き続き仮説だが、今は裏づけとなるデータが 1 つある。BENCH2/BENCH3 での T3 G3 の修復ループは、390,768 トークンを使って合格 0/6 であり、T3=2 と N=2 を支持する (n=3 の G3 ログに対するオフラインのルーター再生は `harness/mcaf_sim/` にあり、結果は `docs/mcaf/MCAF_SIM_RESULTS.md`)。20B-30B や 1B のルーティングデータは存在しない。OpenRouter/Groq では、プロバイダが提供するリビジョンは検証できない。

## 7. 提督への未解決事項
1. 料金表の値、`safety_floor`、タスクごとの予算、艦隊の残高の情報源 (ホストが供給)。
2. `SOLO_TWO_STEP` の最小遅延と、鍵 B の保管場所。
3. R2/R3 のために `src/` の凍結をいつ解除するか、または両方をルーター側に留めるか。
4. プロバイダの 413 を昇格させてよいか (提案)、常に HOLD か。

## 8. 価値判断と境界の公理 (相互参照、確定後に追加)
規範的な補遺: `MCAF_VALUE_AND_BOUNDARY_AXIOMS_v0.1.md` (調査: `VALUE_SYSTEM_RECON.yaml`)。T0〜T4 のルーティングと GENKA を 5 つの公理に束縛する: A1 属性非依存のハザード近接性、A2 状態変化の優位 (遷移が第一、権限が第二、証拠が最後)、A3 人間の規範的権威と UNKNOWN の保存、A4 言語的曖昧さの仮説集合による扱い、A5 閉じたトリガ表を持つ ACCOMPANY/REFUSE のモード切り替え。
```yaml
precedence: 公理 A1-A5 と安全憲法は、ルーティング、トリアージ、GENKA の都合に優先する。REFUSE のトリガは、どの層の選択にも優先する
genka_link: HOLD_GENKA_BUDGET_EXCEEDED はトリガ T6。承認は決してこれを上書きせず、ホストの補充だけが解除する (§3.7 項目 4 はそう述べている)
T4_link: T4 = 外向きのデータ/ネットワーク流出、または状態を変える外部呼び出し (Blocked、2 人または SOLO_TWO_STEP)。読み取り専用の公開取得は別の INGRESS_FETCH 種別: ホストの許可リスト + T0/BanDog の検疫 (M3、M2、SLM、M1)。失敗は MODE_FETCH_DENIED
T11_link: DELETE は、T0 が検証した削除前のスナップショット/ゴミ箱/墓標のハッシュ と scopelock でスコープされた scratch/ビルドの接頭辞 の両方が成り立たない限り Blocked のまま。SCOPE-001 (R3) または同等のルーター側の接頭辞検査ができるまで利用不可
hitl_link: レッドチームの所見 RT-03 (偽造された HITL トークン) は、src/ の凍結が解けたとき (R2/R3) に、GAP_REMEDIATION_PLAN.yaml の AUD-HITL-01 として監査する。それまでは不可逆な経路を信頼しない
streak_link: MODE_*、HOLD_GENKA_*、HOLD_SOLO_*、SOLO_KEY_REUSE、PROVIDER_ERROR、HARNESS_FAULT は、進行中の能力の連続失敗を増やしもリセットもせず、昇格も起こさない (§3.2)
wire_link: dispatch/verdict/handoff/ledger のパケットは第一級の `transition` ブロックを持つ。`evidence` は従属 (公理 A2)
status: PROPOSED。ここにあるものは実装されていない。しきい値 H_MAX、CLARIFY_MAX、SCOPE_MAX_LOCAL は仮説
```
