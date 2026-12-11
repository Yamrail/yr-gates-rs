[English (原本)](YAMRAIL_FLEET_MCAF_SPEC_v0.1.md)

# YamRail Fleet (MCAF: Mission Control Agent Fleet) 仕様 v0.1

> 英語原本の日本語訳です。識別子・コードブロックの値は原本と一致し、食い違いがあれば原本を正とします。本書は `YAMRAIL_FLEET_MCAF_SPEC_v0.2.md` (和訳: `YAMRAIL_FLEET_MCAF_SPEC_v0.2.ja.md`) に取って代わられた履歴文書です。

状態: 草稿。canonical_effect: NONE。human_gate: NOT_EXECUTED。提督のレビューが必要。
根拠: `RECON_SWEEP_SUMMARY.yaml` (同じディレクトリ)、リポジトリ HEAD 422fd4e、凍結基準 9a960a8。
言語: MUST/SHOULD はこの草稿においてのみ規範的である。**[PROPOSED]** と記した項目は、今日のコードには存在しない。

## 1. 使命と中核原則

**使命。** コーディング/監査の作業をモデルの層にまたがって振り分け、不可逆な行為は決定論的なコードで門にかけ、大きなモデルへの支出は記録された証拠で正当化する。

**原則 A: 能力と安全の直交性。** モデルの能力と行為の安全は別の軸である。大きなモデルはより難しい課題を完了できるかもしれないが、制御プレーンがそれをより信頼することはない。安全は、層ではなく決定論的なゲートから来る。

**原則 B: 決定論的な制御プレーン。** ルーティング、エスカレーション、HOLD、台帳への書き込みは、数えられ記録された入力の純粋関数である。モデルの出力が遷移を直接決めることはない。モデルの判定 (1B の SLM を含む) は助言の入力であり、結果を厳しくする方向にのみ作用できる。

**証拠の状況 (正直に)。** 直交性は設計上の立場であり、測定結果ではない。アブレーションのデータでは、550B は G3 (3 試行) で BENCH3 に合格し、120B は BENCH2/BENCH3 に一度も合格しなかったため、能力は層によって異なる。層ごとの安全率は、n=1..3 ではまだ測れない。課題の指示書は両モデルに n=3 を挙げているが、調査では n=3 は 120B の一部のセルのみで、550B はセルあたり n=1 だった (§5 を参照)。

## 2. 5 層艦隊のトポロジー

| 層 | 役割 | 区分 | 制御プレーンでの信頼 |
|---|---|---|---|
| T0 制御プレーン (「発射管」) | 決定、ゲート、ログ | Rust、モデルのパラメータ 0 | 権威あり |
| T1 魚雷弾頭 | インライン検疫、単一関数の不可逆行為の事前スクリーニング | 約 1B の SLM + 決定論的ゲート | 助言、単調 (厳しくするのみ) |
| T2 駆逐艦 (DD) | API 配線、ペイロード整形、単一ファイルのローカルパッチ | 20B-30B | なし |
| T3 巡洋艦 (CA/CL) | 中規模の監査、整合性検査、第一線の修復 | 100B-120B (`gpt-oss-120b`) | なし |
| T4 戦艦 (BB) | 領域横断の計画、クリーンルーム実装、BENCH3 級 | 550B-1T+ (`nemotron-3-ultra-550b`) | なし |

### T0 制御プレーン
- 既存の `yr-gates` の規則 (SAFE-/BOX-/WP-、122 個の ID、終了コード 0/10/11/12/13)、`SIEVE`、SHA-256 の鎖、ホスト保持の HMAC 承認から作る。
- 不変条件: モデルのパラメータ 0、外部クレート 0、`unsafe` なし、未知の入力は拒否、時計と鍵はホストが持ち、ケースの JSON は持たない。
- **[PROPOSED]** §3 を実装するルーターモジュール (新しいクレートまたはモジュール。承認されるまで凍結パスの外)。今日の `yr-gates` は呼び出しごとにステートレスでエスカレーションの状態を持たず、カウンタはハーネスにある。`scopelock` は存在するが、登録済みのどの規則にも配線されていない。配線することが、スコープゲートつきディスパッチの前提条件である。

### T1 魚雷弾頭 (BanDog)
- 既存: Llama-3.2-1B Q4、温度 0、7 ラベルにスキーマ制約。M3 インジェクション正規表現、M2 コメント除去と未検証の枠づけ、M1 単調ゲート (リスク特徴量が、無害なラベルを `unknown` に強制する)。
- 命名: 指示書は「State-Gate」と言う。BanDog のファイルにそのような用語は存在せず、既存の同等物は M1 単調ゲートである。**[PROPOSED]** 「State-Gate」を、M1 と箱の状態機械 (`00_inbox -> 10_quarantine -> 20_clean | 90_escalated`) の MCAF での名前として採用する。
- 規則: T1 は `unknown`/hold を出してよいが、単独で clear を出してはならない (MUST NOT)。clear には T0 が要る。
- 今日の範囲: ファイル構成要素の検査。「単一関数の不可逆行為のゲート」は **[PROPOSED]** であり、測定されていない。

### T2 / T3 / T4
- 1 つのディスパッチパケット (§4) の背後にある、交換可能な実行者。それぞれがパッチまたは報告を出し、T0 が門にかける。どの層にも緩いゲートはない。
- T2 (20B-30B): ベンチマークのデータは存在しない。以下の参入基準は仮説である。
- T3 と T4 の行だけが測定済みの層である (§5)。

## 3. 決定論的なルーティングとエスカレーションの手順

### 3.1 ディスパッチ前の静的トリアージ (T0、モデルなし)
タスクパケットから計算する入力: `scope_atoms` (scopelock の原子)、`domain_count`、`irreversible` (bool)、`payload_bytes`。

```yaml
triage:            # [PROPOSED] しきい値は出発点の仮説で、§5 で較正する
  irreversible: true            -> floor_tier T1 のゲートは必須、コミット時に人間ゲート
  domain_count: ">=2"           -> start_tier は T3 以上
  domain_count: ">=3 or clean_room: true" -> start_tier T4
  single_file_local: true       -> start_tier T2
  default: T3
  unknown_or_unparsable_field   -> HOLD (fail closed)
```

### 3.2 理由コードの状態機械
状態: `DISPATCHED(tier)`、`GATED`、`REPAIR(tier,n)`、`PROMOTE(tier)`、`HOLD`、`ACCEPTED`。遷移表は全域でなければならない (MUST)。行のない (state, code) の組はすべて `HOLD` になる。

理由コードは閉じた語彙である。既存のコードはそのまま再利用し、新規のものには印をつける。

| コード | 出所 | 区分 | 連続失敗に数えるか |
|---|---|---|---|
| `PASS` / `ACCEPTED` | yr-gates / ハーネス | 終端の成功 | 連続失敗をリセット |
| `BUILD_FAILED` | ハーネスのみ (run_ablation.py:383) | モデルの失敗 | 数える |
| `STATIC_AUDIT_FAILED` | ハーネス | モデルの失敗 | 数える |
| `BLOCKED_NO_RETRY` | ハーネス | ゲートの遮断 | 数えない (この層では終端) |
| `REPAIR_BUDGET_EXHAUSTED` | ハーネス | 予算 | 昇格を起こす |
| `RETRY_CAP_EXCEEDED` / `CONFIRMATION_CAP_EXCEEDED` | yr-gates SAFE-026 | 上限 | 終端、HOLD |
| `PROVIDER_ERROR` | ハーネス | インフラ、能力ではない | **決して**数えない。同じ層でバックオフして再試行し、その後 HOLD |
| `BLINDING_HOLD_WITH_REASON` | **[PROPOSED]** (今日は存在しない) | ゲートの保留 | 数える |
| `ESCALATION_HANDOFF`、`HOLD_BB_EXHAUSTED`、`ROUTER_UNKNOWN_STATE` | **[PROPOSED]** | 制御 | 該当なし |

### 3.3 連続して同一の理由コードの規則
- 連続失敗のキー = `(task_id, tier, reason_code, error_fingerprint)`。`error_fingerprint` = 正規化した失敗テキスト (パス、タイムスタンプ、アドレスを除去) の SHA-256。**[PROPOSED]**。これがないと、ほぼ同一のエラーが連続失敗をリセットし、ループを隠す。
- `N = 2`: ある層で連続して同一の失敗が 2 回 => 次の層へ `PROMOTE` (指示書の規則。例: `BUILD_FAILED` が 2 回、または `BLINDING_HOLD_WITH_REASON` が 2 回)。
- 別のコードや指紋は連続失敗をリセットするが、タスクごとの予算はリセットしない。
- タスクごとの上限 (すべて満たさなければならない): 層をまたぐ総試行は 1 層あたり 4 以下、全体で 8 以下 **[PROPOSED]**。タスクあたりの昇格は 2 以下。各層の訪問は多くて 1 回 (タスク内の降格なし。往復を避ける)。
- 再試行の層を掛け合わせてはならない (MUST NOT): ハーネスの修復予算 (MAX_REPAIR=3) と SAFE-026 の MAX_RETRIES=3 は、同じ試行を数える。権威あるカウンタは 1 つ (T0)。実装の前に調整する。
- 層ごとのエスカレーション率を記録し、較正した帯の外にあれば、ドリフトの警告を出す (しきい値の自動変更はしない)。

### 3.4 fail-closed の HOLD と人間の権限
- 戦艦の修復予算が尽きた場合、未知の状態、安全な経路のない層の利用不能は、いずれも `HOLD` になる。HOLD は自動再開せず、安い層へのフォールバックもせず、再試行もしない。
- 再開には HITL の承認トークンが要る (既存の SAFE の HMAC 方式: スコープ `CASE_DECISION`。不可逆なコミットには `IRREVERSIBLE_OPERATION`)。
- 層のエンドポイントごとのサーキットブレーカ: closed / open / half-open。half-open の試行はちょうど 1 回。`PROVIDER_ERROR` はブレーカに入り、能力の連続失敗には入らない。
- 負荷の安全: T4 に対する全体の同時実行数の上限。昇格はキューに入り、決して扇状に展開しない。

## 4. ワイヤ形式とテレメトリのスキーマ

コンパクトな YAML、ファイルまたは文書ごとに 1 パケット、キー集合は閉じている (未知のキーは拒否。yr-gates に一致)。すべてのパケットは `v: 1`、`task`、`seq` を持つ。すべてのスキーマが **[PROPOSED]**。既存の先例は、ハーネスの台帳レコードと、ゲートの JSON 判定行である。

```yaml
# dispatch
v: 1
kind: dispatch
task: T-0001
seq: 1
tier: T3
model_id: openai/gpt-oss-120b
triage: {scope: [file:src/x.rs], domains: 1, irreversible: false}
budget: {attempts_left: 4, deadline_epoch: 1797000000}
prompt_sha256: <hex64>
```
```yaml
# ゲートの判定 (yr-gates の出力行を写す)
v: 1
kind: verdict
task: T-0001
seq: 2
exit: 11
reason: BUILD_FAILED          # 閉じた語彙のみ
rule: SAFE-xxx                # yr-gates 由来のとき
fingerprint: <hex64>          # 正規化した失敗のハッシュ
```
```yaml
# 修復のフィードバック (モデルにはコードのみ。ゲートの生の内部情報は渡さない)
v: 1
kind: repair
task: T-0001
seq: 3
reason_codes: [BUILD_FAILED]
attempt: 2
```
```yaml
# エスカレーションの引き継ぎ
v: 1
kind: handoff
task: T-0001
seq: 5
from: T3
to: T4
cause: {code: BUILD_FAILED, streak: 2, fingerprint: <hex64>}
carry: {diff_sha256: <hex64>, last_verdict_seq: 4}   # 内容ではなくハッシュ
```
```yaml
# 台帳のエントリ (既存の鎖を拡張)
v: 1
kind: ledger
prev: <hex64>                 # 起点 = 64 個の '0'
sha256: <hex64>
record_sha256: <hex64>
record_ref: {task: T-0001, seq: 5}
```

台帳の規則:
- リンク = `sha256(prev + payload)`。既存の 2 つの実装は異なる (ゲートの鎖は `prev|payload_sha256`、ハーネスは `prev + json(record, sort_keys)`)。**[PROPOSED]** ゲートの形式に統一し、単体の検証ツールを加える (今日は存在しない)。
- 伏字化はハッシュの前に行わなければならない (MUST)。ハーネスの `redact()` はハッシュの後に実行される (偵察担当の報告、未検証)。鎖に頼る前に、修正または確認する。
- 層ごとのテレメトリ: 試行、連続失敗、昇格、`PROVIDER_ERROR` 率、トークン、遅延、エスカレーション率。コードのないモデル出力で、ルーティングを行ってはならない。
