[English (原本)](YAMRAIL_FLEET_MCAF_SPEC_v0.2_DRAFT.md)

# YamRail Fleet (MCAF) 仕様 v0.2 草稿

> 英語原本の日本語訳です。識別子・コードブロックの値は原本と一致し、食い違いがあれば原本を正とします。本書は `YAMRAIL_FLEET_MCAF_SPEC_v0.2.md` (和訳: `YAMRAIL_FLEET_MCAF_SPEC_v0.2.ja.md`) に取って代わられた履歴文書です。

状態: 草稿。canonical_effect: NONE。human_gate: NOT_EXECUTED。異なる点では v0.1 に取って代わる。
根拠: `GAP_REMEDIATION_PLAN.yaml` (監査の所見と行参照)、`RECON_SWEEP_SUMMARY.yaml`。基底 4c2cb66、凍結基準 9a960a8。
**[PROPOSED]** = 今日のコードには存在しない。`src/ tests/ tools/ Cargo.*` 配下はすべて、提督が凍結を解除しない限り凍結のまま。

## 1. 使命と原則
v0.1 から変更なし: (A) 能力と安全は直交する軸。(B) 制御プレーンは決定論的であり、モデルの出力 (1B の SLM を含む) は助言で、判断を厳しくする方向にのみ作用できる。
証拠の状況: 直交性は引き続き設計上の立場。データ: 550B はセルあたり n=1 (BENCH3 は G3 で 3 試行で合格)、120B は n<=3 でプロバイダエラーの除外あり、層ごとの安全率はない。

## 2. トポロジーと名称
| 層 | 役割 | 区分 |
|---|---|---|
| T0 制御プレーン | ゲート、ルーティング、ログ | Rust、パラメータ 0: `yr-gates` (凍結) + **[PROPOSED]** `mcaf-router` クレート |
| T1 魚雷 | インライン検疫、助言 | 約 1B の SLM + State-Gate |
| T2 DD | 配線、ペイロード、単一ファイルのパッチ | 20B-30B |
| T3 CA/CL | 監査、整合性、最初の修復 | 100B-120B |
| T4 BB | 領域横断の計画、クリーンルーム、BENCH3 級 | 550B+ |

**State-Gate (Q1、条件つきで承認)。** BanDog の M1 単調ゲートと箱の状態機械 (`00_inbox -> 10_quarantine -> 20_clean | 90_escalated`) の文書上の別名。新しいコンポーネントではない。コード名は M1 のままで、台帳とテレメトリは `M1` を使い、文書では「State-Gate (M1)」と書いてよい。意味論: 単調で、厳しくするのみ (リスク特徴量があれば、無害なラベルは `unknown` に強制される)。決して clear しない。clear には T0 が要る。

**ルーターの場所 (Q3、承認)。** `mcaf-router` は独立したクレート。`yr-gates` はサブプロセス/CLI としてのみ呼ぶ。制約: 外部クレート 0 (手書きの解析、serde なし)、`forbid(unsafe)`、`_` 腕のない網羅的な `match` を持つ単一の理由コード列挙型と、§3.2 のすべてのコードが存在することを確認するテスト。これにより、新しい yr-gates のコードが黙って「その他」に落ちることがない。

## 3. ルーティングとエスカレーション

### 3.1 終了コードと HOLD の意味論 (G4)
ワイヤ上のステータスは出力どおり: 0 PASS、10 ADVISORY、11 FAIL_CLOSED_RULE、12 FAIL_CLOSED_MALFORMED、13 FAIL_CLOSED_SANDBOX。「ADVISORY」は出力される名前 (registry.rs:30) で、ハーネスとベンチマークの検証器が使う。v0.1 の「BLOCK」のラベルは撤回する。ルーターの意味論: 終了コード 10、11、12、13 は決して「合格」ではない。10 は HOLD 級 (人間または修復ループが必要)、11/12 は拒否、13 はハードストップ。`HOLD` はルーターの状態であり、yr-gates の列挙型ではない。`lib.rs:5`、`README.md:5`、`verdict.rs:4` の文言の修正には凍結解除 (R2) が要る。それまでは本節が優先する。

### 3.2 閉じた理由コードの語彙
```yaml
counts_toward_streak: [BUILD_FAILED, STATIC_AUDIT_FAILED, BLINDING_HOLD_WITH_REASON]   # モデルに起因するもののみ
terminal_hold: [BLOCKED_NO_RETRY, RETRY_CAP_EXCEEDED, CONFIRMATION_CAP_EXCEEDED, HARNESS_FAULT, UNKNOWN_CODE]
budget: [REPAIR_BUDGET_EXHAUSTED]
infra: [PROVIDER_ERROR]         # 副種別は §3.5。試行を消費しない
ok: [PASS]
```
注: `BUILD_FAILED` と `STATIC_AUDIT_FAILED` は、今日ではハーネスのフィードバックコード (run_ablation.py:382-383、:406) であり、yr-gates の判定でも停止理由でもない。ルーターが入力として採用する。`HARNESS_FAULT` **[PROPOSED]**: ハーネスまたは課題定義に起因する失敗 (例: BENCH2 の計算できないプロンプトハッシュ、不正なリクエスト)。HOLD で、連続失敗には数えず、試行も消費しない。
`BLINDING_HOLD_WITH_REASON` (Q2、**異議あり**): これを出すゲートはなく、yr-gates の終了コード集合は閉じている。ここでは、入力の検査でモデルに見えるペイロードを転送するのは安全でないと判断され、理由コードが付いたときの、T0 ingress の境界からの exit-10 (HOLD 級) のコードとして定義する。SIEVE は外部コンポーネント (兄弟リポジトリ) で、インターフェースのみで参照する。ハーネスの既存の `blind_codes()`/`BLIND_CODE` は、モデル向けのフィードバックを絞る (未検証の読み)。そのため、コードの中ではこれと名前を区別すべきである。連続失敗に数えるのは、モデルに起因する保留のみ。

### 3.3 ディスパッチ前の静的トリアージ (Q5、修正つきで承認)
```yaml
triage:     # しきい値は再生 (R4) までは仮説
  start_tier: 一致した規則の最大値      # 優先順位の修正
  rules:
    single_file_local_and_verified: T2  # import グラフとスコープ原子で検証、そうでなければ T3
    domain_count_ge_2: T3
    domain_count_ge_3_or_clean_room: T4
    default: T3
  gate_floor: 不可逆なら M1        # 'T1' から改名。不可逆はコミット時の人間ゲートも強制する
  unparsable_or_unknown_field: HOLD
direct_skip: トリアージは T4 から開始してよい。動的なエスカレーションは 1 段ずつのみ (T2->T3->T4)。それ以外のジャンプは HOLD。
```
ディスパッチ時にブレーカが開いている場合: HOLD。インフラ障害で上にも下にも飛ばない。トリアージがエスカレーションを予測する場合は、それより下の層で試行を使う前に、計画した層を事前確認する。

### 3.4 試行予算と連続失敗 (Q4、**異議あり**)
共有の 4 試行と N=2 の昇格は、昇格した経路では成り立たない: T3 の A,A -> T4 は 2、T3 の A,B,B -> 1、T2 の経路は -> 0。BENCH3 は n=1 で 3 試行で合格した。
```yaml
budgets: {T2: 2, T3: 2, T4: 4, global_cap: 8, promotions_max: 2}   # 案 B (推奨)
# T4 = 初回 1 + 修復 3、ハーネスの G3 と同一。ある層で始めたタスクも、T4 では合計 4 を持つ。
# 案 C (T4=3、合計 7) は、提督が 3 についての n=1 の証拠を受け入れる場合のみ。
streak_key: (task, tier, reason_code, error_fingerprint)
N: 同一の連続 2 回 -> PROMOTE。別のコード/指紋は連続失敗をリセットするが、予算はリセットしない
caps: 各層は多くて 1 回訪問。降格なし。昇格 <= 2
single_counter: ルーターが試行数を持つ。SAFE-026 は二次的な上限検査として残る (実際には拒否せず、math_bounds.rs:114 が RETRY_CAP_EXCEEDED を隠す)
```
提督が Q4 に述べたとおり「合計 4」を保つなら、昇格で到達した T4 は事実上 HOLD の経路になる。そのため、完全な戦艦の予算を得る唯一の方法は、トリアージでの直接の開始である。

### 3.5 error_fingerprint (G5) **[PROPOSED]**
決定論的で順序づけられ、`"FP1\n" + reason_code + "\n" + (rule_id|NONE) + "\n" + body` の SHA-256:
```text
F1  UTF-8 としてデコード (不正バイト -> U+FFFD); CRLF/CR -> LF
F2  ANSI エスケープを除去
F3  一時ディレクトリ (Windows ...\AppData\Local\Temp\x、/tmp/x、/var/folders/...) -> <TMPDIR>
F4  その他の絶対パス -> <ABS>/ + 末尾 2 セグメント
F5  バックスラッシュ -> スラッシュ
F6  位置  file.ext:12:3 -> file.ext:<L>; "line N" -> line <L>; "col N" -> col <C>   (修復で行がずれる)
F7  ISO タイムスタンプ -> <TS>; 単独の hh:mm:ss -> <TIME>
F8  エポック (10 桁または 13 桁で先頭 15-19) -> <EPOCH>   (F11 より前)
F9  継続時間 -> <DUR>
F10 UUID -> <UUID>
F11 0x... -> <ADDR>; 12 桁以上の 16 進列 -> <HEX>
F12 pid=N -> pid=<N>; attempt N/M -> attempt <N>/<N>
F13 空白を畳み、トリムし、空行を削除
F14 最初の 12 行を保持
```
保持するもの: 理由コード、規則 ID、コンパイラ/SAFE のコード (E0308)、メッセージ中の数値 (「長さは 3 だが添字は 5」)、ポート。既知の限界: 除去したフィールドだけが異なるエラーの過剰な統合 (許容し、記録する)。実例: `error[E0308] --> C:\...\Temp\yr-7f3a9c\work\src\lib.rs:42:9` と、別の一時ディレクトリで 57 行目の再実行は、どちらも `error[E0308] --> <TMPDIR>/work/src/lib.rs:<L>` に正規化される (偵察担当の例で、実行していない)。

### 3.6 プロバイダエラーとブレーカ (G5)
エンドポイント (model_id + プロバイダ) ごとのブレーカ: 3 回連続のハードエラー、3 回連続のタイムアウト、10 呼び出しでのエラー率 >= 0.5 で開き、401/402/403 では直ちに開く。クールダウンは 300 秒から 3600 秒まで倍々。半開 = 1 回だけのシングルフライトのヘルスピングで、タスクの試行ではない。401/402/403: 自動プローブなし、運用者が解除する。
```yaml
PROVIDER_ERROR:     # 試行を消費しない。pr_retry <= スロットあたり 3、プロバイダの上限はタスクあたり 6
  402|401|403: {breaker: open, outcome: HOLD}
  429|5xx|timeout: {retry_same_tier: backoff, after 3: HOLD}
  413: {outcome: 次の層のコンテキストが大きく昇格 < 2 なら PROMOTE、そうでなければ HOLD}   # 提案
  400/malformed: HARNESS_FAULT -> HOLD
```
根拠: アブレーションのデータがすでに HTTP 402/413 を有効な分母から除外している扱いに合わせる。

### 3.7 全域の遷移表
評価: 上から順に最初の一致。行のない `(state, code)` は `HOLD` になる。HOLD は粘着的 (自動再開、再試行、フォールバックなし)。
```yaml
DISPATCHED: {all: GATED}                       # 判定と指紋を記録し、PROVIDER_ERROR 以外では left を減らす
GATED:
  PASS: {irreversible false: ACCEPTED, irreversible true: HOLD(AWAIT_HITL_IRREVERSIBLE_TOKEN)}
  BUILD_FAILED | STATIC_AUDIT_FAILED | BLINDING_HOLD_WITH_REASON:
    - tier==T4 and (streak>=2 or left==0): HOLD(HOLD_BB_EXHAUSTED)
    - tier==T4: REPAIR
    - (streak>=2 or left==0) and (promos>=2 or next breaker!=closed): HOLD(PROMOTE_BLOCKED)
    - streak>=2 or left==0: PROMOTE
    - else: REPAIR
  BLOCKED_NO_RETRY | RETRY_CAP_EXCEEDED | HARNESS_FAULT: HOLD
  REPAIR_BUDGET_EXHAUSTED: {tier!=T4 and promos<2 and breaker closed: PROMOTE, else HOLD}
  PROVIDER_ERROR: 3.6 を参照
  other: HOLD(UNKNOWN_CODE)
REPAIR | PROMOTE | ACCEPTED | HOLD: 想定外の入力 -> HOLD(ROUTER_UNKNOWN_STATE)
```
(偵察担当の行列から導出。最初の一致の順序と `left` の会計には、§6 の再生テストが要る。)

### 3.8 HOLD の再開権限 (Q6、修正つきで承認)
CASE_DECISION: 単独の承認者のトークン (既存の HMAC 方式、鍵 16 バイト以上、定数時間比較)。IRREVERSIBLE_OPERATION: 設定可能な 2 人ゲート。2 つのトークンは異なる key id から来なければならない (MUST)。さもないと、1 人の運用者が両方を発行できてしまう。トークンは `task, seq, diff_sha256` に束縛される。CASE_DECISION のトークンが IRREVERSIBLE のスコープで有効になることは決してない。単独の運用者には、2 人ゲートを通る経路が設計上ない。提督が望むなら、それは明示的で、記録され、時間遅延のある単独承認でなければならない。

## 4. T0 ingress 層 (G2、G3) **[PROPOSED]**
順序づけられ、最初の失敗で停止する。1 行の出力 `T0 PASS steps=13` / `T0 FAIL <CODE> step=T0-NN`。コードは `^[A-Z0-9_.:/-]{1,96}$` に一致する。
```yaml
T0-01 args_closed: 未知のフラグ -> 12 ARG_INVALID
T0-02 root_admit: ネットワーク/デバイス/ドライブ相対/NT 接頭辞/POSIX 絶対 -> 13 ROOT_NETWORK_DEVICE_OR_DRIVE_RELATIVE      # G-3 を追加
T0-03 relative_name: トラバーサル/別名/構文 (+ 上付き文字の COM/LPT、CONIN$/CONOUT$/CLOCK$、大文字小文字の畳み込みによる重複) -> 11 PATH_*         # G-4、G-5 を追加
T0-04 component_walk: 構成要素ごとのシンボリックリンク/再解析ポイント -> 13 PATH_LINK_OR_REPARSE
T0-05 regular_and_hardlink: ハンドル情報による Windows のリンク数 -> 11 NONREGULAR_OR_HARDLINK                                 # G-1 を閉じる
T0-06 size_cap -> 11 FILE_SIZE_LIMIT
T0-07 open_no_follow: オープン後のハンドルの同一性 == オープン前 -> 13 TOCTOU_IDENTITY_CHANGED                                  # G-2 を閉じる
T0-08 bounded_read: take(max+1)、長さが一致 -> 11 READ_CHANGED_OR_LIMIT
T0-09 receipt_digest (SAFE-054 を参照) -> 13 SECURITY_VIOLATION_TOCTOU
T0-10 binary_magic (ポリグロット) -> 13 POLYGLOT_HEADER
T0-11 utf8_strict -> 13 INVALID_UTF8
T0-12 control_chars -> 13 CONTROL_CHARACTER
T0-13 json_strict: 未知のキー 11 UNKNOWN_KEY; 不正 12 MALFORMED_JSON
T0-14 sieve_blinding: SIEVE の判定 (外部) が unsafe -> 10 BLINDING_HOLD_WITH_REASON:<code>
T0-15 scope_atoms: 変更集合への SCOPE-001 (ファイル/モジュール/グリッドの原子、ファイルは接頭辞の意味論) -> 11 MUTATION_OUT_OF_SCOPE
```
範囲 (G2): `scopelock` は今日どの規則からも参照されていない (テストのみ。偵察)。暫定として、凍結解除なしで、ルーターが SAFE-069 の接頭辞検査を適用する。目標: `yr-gates` の SCOPE-001 (R3)。完全一致 (scopelock.rs:86) ではディレクトリのポリシーを表せないため、接頭辞の意味論を持たせる。ディスパッチは空でない `scope_atoms` を持たなければならない (MUST)。空なら -> 11 EMPTY_ALLOWED_SCOPE。

## 5. ワイヤ形式と台帳
v0.1 §4 のパケットはそのまま有効で、判定とディスパッチに `error_fingerprint` と `budget {tier_left, global_left, promos}` を加える。台帳 (G6):
- 伏字化はハッシュの前に行う。保存するバイト列とハッシュするバイト列は等しい。検証済みの欠陥: `run_ablation.py` は伏字化していないレコードをハッシュし (L591-592)、書き出す行を伏字化する (L594) ため、登録済みの秘密がレコードにあると、再開時に鎖が壊れる。非 ASCII や引用符を含む秘密がファイルに残る可能性もある。
- 統一リンク: `sha256("YRCHAIN-V1|" + prev_lower + "|" + payload_sha256_lower)`。payload = 伏字化したレコードの正準 JSON の sha256。起点は 0 が 64 個。
- オフライン検証器 `yrchain-verify --type {py-ablation-v0|rs-evidence-v0|unified-v1} --input PATH [--expect-head HEX64]`。終了コード 0 / 11 (リンク切れ、ハッシュ不一致、空の鎖、先頭の不一致) / 12 (不正)。件数と先頭だけを出力する。

## 6. ロードマップ (実行可能な順序)
```yaml
R1: 台帳のハッシュ前の伏字化 + fsync + yrchain-verify + 旧モード      # 凍結解除なし。進行中の実行が終わった後
R2: ルーターの単一の試行カウンタ。ADVISORY の命名。(任意の src: ATTEMPT_CAP_EXCEEDED、内側のコードの伝播)
R3: SCOPE-001 (波及: tests/README/マトリクスで 122->123)                    # 凍結解除が必要
R4: mcaf-router クレート: ingress、指紋、ブレーカ、遷移表。N と予算を較正するため、既存の G3 ログをオフラインで再生する
```
較正は未了: 上記のしきい値はすべて仮説であり、20B-30B や 1B のルーティングデータは存在しない。

## 7. 提督への未解決の問い
1. Q4: 共有の 4 ではなく層別予算 2/2/4 (上限 8) を受け入れるか。それとも共有の 4 を保ち、昇格では完全な T4 の予算に到達できないことを受け入れるか。
2. Q2: BLINDING_HOLD_WITH_REASON を T0 ingress のステップ (SIEVE は外部) からの exit-10 コードとして、新しい HARNESS_FAULT とともに受け入れるか。
3. R2/R3 のために `src/` の凍結を解除するか、当面は両方をルーター側に留めるか。
4. プロバイダエラーの方針: 試行を消費せず、413 は昇格してよい。受け入れるか。
5. 2 人の IRREVERSIBLE ゲート: 異なる key id が必要。時間遅延つきの単独の上書きは、そもそも望むか。
