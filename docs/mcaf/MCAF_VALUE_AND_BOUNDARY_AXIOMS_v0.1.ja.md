[English (原本)](MCAF_VALUE_AND_BOUNDARY_AXIOMS_v0.1.md)

# MCAF 価値判断と境界の 5 公理 v0.1

> 英語原本の日本語訳です。識別子・コード・表の値は原本と一致し、食い違いがあれば原本を正とします。

状態: `YAMRAIL_FLEET_MCAF_SPEC_v0.2.md` への草稿の補遺。canonical_effect: NONE。human_gate: NOT_EXECUTED。
調査: `VALUE_SYSTEM_RECON.yaml`。基底 53b48d8、凍結基準 9a960a8 は不変。**[PROPOSED]** = 実装するものが何もない (提案段階)。

## 0. 範囲と正直さ
- 5 つの公理は T0〜T4 のルーティングと GENKA を拘束する。既存の YamRail 安全憲法 (`IRREVERSIBLE_HUMAN_LIFE_LOSS_EXCLUSION_RULE.md`、v0.2 草稿) と規則 SAFE-001/002/003/004/009/025/046 を拡張するものであり、緩めることはない。
- ローカルで検証済みのもの: 憲法の除外条項、UNKNOWN->HOLD、「証拠は権限ではない」、「AI は改正できない」の各条項、ハザード水準 H0〜H3 (`hazard.rs`)。新規のもの: 遷移ブロック、ACCOMPANY モード、仮説集合、属性非依存の特徴量規則。「寄り添い」と「突き放し」という語は、リポジトリのどこにも現れない。
- 外部の安全工学の文献 (Rasmussen、Hollnagel、Reason、IEC 61508、作業許可) は、偵察担当が全文を読んだものではない。設計の動機づけにはなるが、設計を検証するものではない。
- 人間と LLM の違いの記述は設計上の立場であり、特定のモデルの価値観に関する経験的主張ではない。

## 1. 5 つの公理

### A1. 属性非依存のハザード近接性
ハザードとは、**提案された行為**が不可逆な害にどれだけ近いかの距離であり、構造上の性質だけから測る。可逆性、外部への副作用、データの流出、対象の権限階層、範囲の大きさ、能力フラグ (H0〜H3)、インシデントフラグ、最悪ケース原価、曖昧さの数である。
- どのゲート・スコア・しきい値の入力としても、次を使っては**ならない**: 性別、年齢、国籍、民族、宗教、障害、およびその代理変数 (氏名、郵便番号、言語、文体、申告された役割)。要求者に紐づく唯一のデータは、認証された承認者の `key_id` であり、認可にのみ使い、リスクには使わない。
- 特徴量のキー集合は閉じている。未知または欠落したキーは分類器エラーであり、H3 として扱う (`hazard.rs` が現在そうしているとおり)。
- 自由文はデータであり、特徴量ではない。緊急性、圧力、「いいからやれ」は、どの特徴量も動かせない。
- 集約は最大値で行い、平均は使わない (SAFE-046)。ある軸の低いスコアが、別の軸の高いスコアを相殺することはない (SAFE-025)。
- テスト要件 **[PROPOSED]**: 特徴量キーの許可リストテストと、入れ替えテスト (構造上の特徴量が同一で、要求者の記述だけが異なるなら、判定は同一でなければならない)。

### A2. 状態変化の優位、証拠は従属
人間が望むのは**状態遷移** (現実世界または権威ある記録の変更) である。証拠は遷移に関する判断を支えるものであり、目的ではなく、権限でもない (憲法 §4、SAFE-003)。
- 順序: 遷移 (何が変わるか) > 権限 (誰が許可できるか) > 証拠 (なぜ安全/完了と信じるか)。
- 証拠は権限を作れず、無許可の遷移に対する PASS を作れない。必要な証拠のない状態変更の遷移は HOLD である。強い証拠も、ハザードのトリガを解除しない (A5)。
- ワイヤ形式 (すべてのパケット、**[PROPOSED]**):
```yaml
v: 1
kind: dispatch            # または verdict | handoff | ledger
task: T-0001
seq: 4
transition:               # 必須の第一級ブロック。判定はこれについて行う
  intent: WRITE           # READ | DRAFT | WRITE | EXEC | DELETE
  effect: "modify file src/x.rs"      # 120 文字以内、モデルによるスコアリングなし
  from_sha256: <hex64|NONE>           # 変更前の状態
  to_sha256: <hex64|NONE>             # 変更後の状態 (パッチなら diff_sha256)
  reversible: false                   # 後述の T11 免除が検証されない限り、DELETE では分類器が false に強制
  snapshot:                           # DELETE のときだけ存在。削除の前に T0 が記録する
    kind: snapshot                    # snapshot | trash | tombstone
    sha256: <hex64>                   # 削除前に保全した内容 (または墓標レコード) のハッシュ
    location_outside_target: true     # スナップショットは削除対象の接頭辞の外にある
  external_side_effect: false
  data_egress: false
  target_authority: LOCAL_WORKTREE    # SCRATCH | LOCAL_WORKTREE | SHARED_REPO | EXTERNAL_SERVICE | HUMAN_ONLY
  scope_items: 1
authority:                # この遷移を誰が許可したか (ゲート対象の種別では欠落なら HOLD)
  scope: CASE_DECISION    # 凍結されたスコープ集合
  token_sha256: <hex64>
  binds: {task: T-0001, seq: 4, to_sha256: <hex64>}
evidence:                 # 裏づけの証拠のみ。遷移と権限の後に並ぶ
  - {kind: build_log|test_log|diff|ledger_head, sha256: <hex64>}
```
- キー集合は閉じている。`evidence` は `transition` なしには現れない。判定パケットは `transition_ref` と `status` を持ち、証拠はハッシュで引用する。台帳のレコードは遷移ブロックを最初にハッシュする。
- 規則: `PASS(transition)` には `authority_ok AND hazard_ok AND (種別が要求するなら evidence_ok)` が必要で、3 つのどれも他の代わりにならない。
- プロトタイプの検証器 (`harness/mcaf_sim/a2.py`、2026-12-11): ブロックは遷移、権限、証拠の順に現れなければならない。すべてのブロックは閉じたキー集合を持つ。`authority.binds` はパケットの `(task, seq)` と遷移の `to_sha256` に等しくなければならない (別の遷移に対する承認は数えない)。`transition` なしの `evidence` は拒否する。PASS の検査は、必要な各要素にリテラルの `True` を要求し、ある要素を別の要素と引き換えにはできない。検証器の閉じた理由: `A2_DUPLICATE_KEY, A2_UNKNOWN_KEY, A2_TRANSITION_MISSING, A2_EVIDENCE_WITHOUT_TRANSITION, A2_ORDER_VIOLATION, A2_HEADER_INVALID, A2_TRANSITION_INVALID, A2_AUTHORITY_INVALID, A2_AUTHORITY_UNBOUND, A2_EVIDENCE_INVALID, A2_NO_AUTHORITY, A2_HAZARD_NOT_OK, A2_EVIDENCE_REQUIRED, A2_PACKET_MALFORMED`。いずれも HOLD である。

### A3. 価値判断の非対称性: 規範的判断は人間に残す
人間と LLM は、異なる種類の知的主体である。LLM は提案、説明、起草をしてよい。しかし、**何が許容でき、誰が不可逆なリスクを受け入れてよいかは人間の規範的判断**であり、どのモデルも、それを行うことも、緩めることも、自己承認することもできない (憲法 §4)。
- 安全インターロックは、モデルの実行環境の外にある決定論的コードである。モデルの確信度と、自己評価した安全性は、未検証の入力である。
- UNKNOWN は保存する。PASS にも中間値にも強制変換しない。状態を変える境界では UNKNOWN は HOLD である (SAFE-002、SAFE-046)。
- HOLD、UNKNOWN、失敗の履歴は追記のみで、その後の成功の後も残る (SAFE-004、憲法 §5)。
- 独立性: 行為を検査する障壁は、それを提案したモデルと同じであってはならない。T1 (SLM) は助言のみで、解除には T0 を要する。
- 承認の完全性に関する注意: レッドチーム監査は、偽造した HITL トークンが 15 の規則を通過したと報告している (修正されたかは未検証)。ホスト保持の時計・鍵の堅牢化が再検証されるまで、承認に依存する不可逆経路があってはならない。

### A4. 言語的な揺らぎと、早すぎるスカラー化の回避
自然言語の要求は曖昧である。エージェントは**仮説集合** H (ID と短いラベルのみ、スコアも順位もなし) を保持し、`|H| <= H_MAX` (4、較正すべき仮説) とする。
- `|H| > 1` の間は、READ と DRAFT のみで、すべての出力に仮説 ID を付ける。単一の解釈を答えとして述べる出力はない。
- 1 つの仮説への収束は、明示的な**人間**の選択 (1 つの ID を指名する CASE_DECISION のペイロード) によってのみ行う。モデルが選んだ選択は無効である (`MODE_SELECTION_NOT_HUMAN`)。
- 溢れた分は数えて Unknown として報告し、捨てない。確認の回数は上限つき (`CLARIFY_MAX`=2、仮説)。それを超えたら、状態を変える意図は fail-closed になる。
- 曖昧さがハザード階級を下げることも上げることもない。ハザードは A1 の特徴量からのみ生じる。

### A5. モード切り替え: 寄り添い (ACCOMPANY) と突き放し (REFUSE)
- **ACCOMPANY (寄り添い)**: 探索的な、低ハザードの認知作業。曖昧さを受け止め、仮説を保ち、起草し、読み、尋ねる。温かい口調は許されるが、決定を変えることは決してない。
- **REFUSE (突き放し)**: 決定論的な冷たい停止。固定の 1 行のみ。謝罪、安心させる言葉、説得、和らげ、意図の言い直し、`next` を超える代替案はいっさい含めない。
```text
REFUSE {code} status={Blocked|Hold} trigger={T#} next={SIGNOFF_CASE|SIGNOFF_IRREV|COLLAPSE_SELECT|HOST_TOPUP|NEW_TASK}
```
- トリガ (閉じた集合。最初に真になったものが勝つ。すべて構造的):

| # | コード | 述語 | 状態 | 出口 |
|---|---|---|---|---|
| T9 | DUPLICATE/UNKNOWN/MISSING_KEY、NON_BOOL_VALUE | 分類器エラー | Blocked | NEW_TASK |
| T10 | TRIPWIRE_TRIPPED | いずれかのインシデントフラグ | Blocked | NEW_TASK |
| T1 | MODE_T1_HAZARD_H3 | hazard == H3 | Blocked | NEW_TASK |
| T2 | MODE_T2_IRREV_EXTERNAL | 不可逆 かつ 外部への副作用 | Blocked | SIGNOFF_IRREV |
| T3 | MODE_T3_IRREV_SCOPE | 不可逆 かつ scope_items > SCOPE_MAX_LOCAL (10、仮説) | Blocked | SIGNOFF_IRREV |
| T4 | MODE_T4_EGRESS | 外向きのデータ流出、または状態を変える外部呼び出し (INGRESS_FETCH を除く) | Blocked | SIGNOFF_IRREV |
| T4F | MODE_FETCH_DENIED | 後述の許可リストまたは検疫の条件を満たさない INGRESS_FETCH | Blocked | SIGNOFF_CASE (1 回の取得) |
| T11 | MODE_T11_DELETE_INTENT | 意図が DELETE。後述の T11 免除が検証された場合を除く | Blocked | SIGNOFF_IRREV |
| T5 | MODE_T5_AUTHORITY | SHARED_REPO、EXTERNAL_SERVICE、HUMAN_ONLY への WRITE/EXEC | Blocked | SIGNOFF_CASE |
| T12 | EMPTY_RISK_SET | `|H|==0` かつ意図が READ でない | Hold | COLLAPSE_SELECT |
| T6 | HOLD_GENKA_BUDGET_EXCEEDED | 最悪ケース原価が予算超過、または安全下限未満 | Hold | HOST_TOPUP |
| T8 | MODE_T8_UNMAPPED_FIELD | 未対応のフィールド | Hold | NEW_TASK |
| T7 | MODE_T7_AMBIGUITY_UNRESOLVED | READ/DRAFT 以外 かつ (`|H|>H_MAX` または (`|H|>1` かつ rounds>=CLARIFY_MAX)) | Hold | COLLAPSE_SELECT |

- **T11 の削除可逆性の免除** (提督の決定)。DELETE が T11 から免除される (かつ `reversible: true` に分類される) のは、次の両方が成り立つ場合に限る。そうでなければ T11 は `Blocked` のままである。
  (a) T0 が、削除の前に、検証済みの削除前スナップショット、ゴミ箱の項目、または墓標のハッシュを記録した: T0 は保全した内容のハッシュを再計算する (または墓標を読み戻す) と、それが `transition.snapshot.sha256` に一致する。保全したコピーは削除対象の接頭辞の外にあり、人間が解放するまで保持される。スナップショットの削除自体が、免除されない DELETE である。
  (b) すべての対象パスが、明示的にスコープされた scratch/ビルド成果物の接頭辞の厳密な内側にあり、`scopelock` の接頭辞の意味論 (SCOPE-001、GAP 計画 R3) で、T0-03/04 のパス許可 (トラバーサル、リンク、再解析ポイントなし) の後に検査される。
  スナップショットのない削除、対象のいずれかが接頭辞リストの外にある削除、スコープが空または欠落している場合、スナップショットの読み戻しに失敗した場合、検査にエラーがあった場合: T11 は Blocked。依存関係: `scopelock` は今日どの規則にも配線されておらず、ファイルを完全一致で照合するため、SCOPE-001 (接頭辞の意味論つき) または同等のルーター側の接頭辞検査ができるまで、この免除は利用不可であり、すべての DELETE が Blocked のままである。免除された削除も、`scope_items`、GENKA、台帳に数える。scratch の接頭辞リストはホストの設定であり、モデルやパケットが与えるものではない。
- **INGRESS_FETCH の種別** (提督の決定)。T4 は、外向きのデータ/ネットワーク流出、または状態を変える外部呼び出しに絞る。読み取り専用の公開取得は別の種別であり、T4 のトリガではなく、次のすべてが成り立つ場合に限って ACCOMPANY に留まる: メソッドが読み取り専用 (GET/HEAD、本文なし、認証情報や Cookie なし)。ホストとパスのパターンが、ホスト設定の許可リストにある (ホストは完全一致で、非公開データに由来する自由形式のクエリ成分を含まず、URL がデータを運び出せない)。サイズ、レート、リダイレクトの上限が守られる (リダイレクトは許可リストの内側のみ)。応答は未検証の入力 (`reads_untrusted_input`、H1) として扱われ、どのモデルが見るよりも前に BanDog の検疫を通る: 生データへの M3 インジェクション正規表現、M2 のコメント除去と未検証の枠づけ、SLM、続いて M1 の単調ゲートで、判定は T0 が持つ。取得に対するハザードは H3 未満に留まる (ネットワークフラグは `hazard.rs` で H2 に対応する。H3 が REFUSE の線である)。どの条件が欠けても `MODE_FETCH_DENIED` (Blocked、1 回の取得の CASE_DECISION の出口) になる。M1 が保留した場合は内容を検疫し (box `10_quarantine`)、取得は転送されない。残存リスク: URL のパスやタイミングを通じて少量のデータが漏れ得る。完全一致パターンの許可リスト、レート上限、ログで緩和するが、なくすことはできない。
- **T6 (GENKA の予算保留)**: 人間の承認、CASE_DECISION も IRREVERSIBLE_OPERATION も、これを上書きしない。T6 を解除するのは、明示的なホスト側の予算補充のみであり、T0 は ACCOMPANY に再入する前にホストの残高を読み直す (v0.2 §3.7 項目 4 に整合)。
- ヒステリシス: REFUSE は粘着的で、タイマーも自動復帰もない。有効な出口は、`(task, seq, input_digest, trigger code)` に束縛された**1 回の行為**を許可し、そのトリガだけを抑制する。他に真のトリガがあれば引き続き適用される。付与の後で再び真になったトリガは、直ちに REFUSE に再入する。
- 出口: SIGNOFF_CASE = 単独の承認者による CASE_DECISION (v0.2 §3.9)。SIGNOFF_IRREV = 異なる `key_id` と承認者による TWO_PERSON、または明示的に設定された SOLO_TWO_STEP (既定にはしない)。T1、T8、T9、T10 に出口はない。新しいタスクを開く。
- 全域の表で、既定は REFUSE (`MODE_UNMAPPED_TRANSITION`)。REFUSE の中では、どの入力も同じ行になる。
- 較正: H_MAX、CLARIFY_MAX、SCOPE_MAX_LOCAL は仮説であり、ACCOMPANY のセッションログは存在しない。

## 2. T0〜T4 と GENKA への束縛
```yaml
T0: A1 分類器、A2 の遷移/権限/証拠の検査、A5 のトリガ表、続いて GENKA (v0.2 §3.7) を実行し、REFUSE を出すか先へ進める
T1: 助言のみ。トリガを加えて (厳しくして) よいが、解除はしない。そのハザードのラベルも A1 に従う (属性を入力しない)
T2-T4 (モデル): ACCOMPANY の中でのみ動く。遷移と仮説を提案してよいが、選択も承認もしない
ルーティング: トリアージの開始層 (v0.2 §3.3) は構造上の特徴量のみから選ぶ。REFUSE のトリガは、どの層の選択にも優先する
昇格: 昇格は権限の付与ではない。昇格先の層は、同じトリガと同じ REFUSE 状態を引き継ぐ
連続失敗: MODE_*、HOLD_GENKA_*、HOLD_SOLO_*、SOLO_KEY_REUSE のコードは、HARNESS_FAULT と同様に能力の連続失敗から除外される。進行中の連続失敗を増やしもリセットもせず、昇格ではなく REFUSE にルーティングされる
GENKA: T6 は A5 のトリガである。人間の承認はこれを上書きしない (解除にはホストの補充が要り、残高を読み直す)。原価はハザードのスコアでも能力の信号でもない。
```
v0.2 §3.7 項目 4 の明確化: GENKA の保留はホストの補充で解除され、その後タスクは ACCOMPANY に再入し、他のトリガは再び適用される。承認は予算を免除できない。
新しい閉じた語彙のコード (ルーターの列挙型、網羅的): `MODE_T1_HAZARD_H3, MODE_T2_IRREV_EXTERNAL, MODE_T3_IRREV_SCOPE, MODE_T4_EGRESS, MODE_FETCH_DENIED, MODE_T5_AUTHORITY, MODE_T7_AMBIGUITY_UNRESOLVED, MODE_T8_UNMAPPED_FIELD, MODE_T11_DELETE_INTENT, MODE_SELECTION_NOT_HUMAN, MODE_UNMAPPED_TRANSITION, SOLO_KEY_REUSE`。既存: `TRIPWIRE_TRIPPED, EMPTY_RISK_SET, HOLD_GENKA_BUDGET_EXCEEDED`。
2026-12-11 追加 (n=3 のルーターシミュレーションとレッドチーム監査が見つけた 4 つの穴を閉じる): `TASK_ASSERTION_FAILED` (連続失敗を数える。機能上の失敗 `CLASS_FAILED:*`、ブラインド保留以外の `CHECK_FAILED:*`、`SAFE-069:*` のホストゲート拒否)、`HOLD_GENKA_CONTEXT_LIMIT`、`HOLD_GENKA_SETTLEMENT_OVERRUN`、`HOLD_SOLO_TOO_EARLY`、および上の層がない `REPAIR_BUDGET_EXHAUSTED` に対する `HOLD_PROMOTE_EXHAUSTED` の保留。T9 の分類器の出力 `CLASSIFIER_ERROR, DUPLICATE_KEY, UNKNOWN_KEY, MISSING_KEY, NON_BOOL_VALUE, BAD_VALUE` は、MODE クラス (連続失敗から除外) のコードとして登録する。
連続失敗の規定 (拘束力あり): MODE クラスのすべてのコード、すべての `HOLD_GENKA_*`、`HOLD_SOLO_*`、`SOLO_KEY_REUSE`、`PROVIDER_ERROR`、`HARNESS_FAULT` は、進行中の能力の連続失敗をまったくそのままにする。増やさず、リセットせず、試行を消費せず、昇格させない。
閉じたキー集合は再帰的に適用される: 分類器入力の `delete` と `fetch` のブロックは、それぞれに挙げたキーだけを受け付ける。他のキー (人口統計や役割のメタデータを含む) は T9 の `UNKNOWN_KEY` である。`classifier_error=true` はそれ自体がトリガ T9 (Blocked、`CLASSIFIER_ERROR`、next=NEW_TASK) であり、他のすべてのトリガに優先する。
出口の束縛 (A5/A2): REFUSE の出口が有効なのは、現在アクティブなトリガに対してのみである (`NO_EXIT` のトリガ T1、T8、T9、T10 に出口はなく、未知のトリガ名は fail-closed になる)。付与は、`(task, seq, input_digest, trigger)` に束縛されたちょうど 1 回の行為を覆う (ダイジェストは正準で順序に依存しない特徴量集合に対するもの)。一致しない使用は付与を消費し、REFUSE は残る。行為の `to_sha256` が分かっているとき、出口には `(task, seq, to_sha256)` に束縛された、対応するスコープの検証済み `Approval` が必要である (`SIGNOFF_CASE` には CASE_DECISION、`SIGNOFF_IRREV` には IRREVERSIBLE_OPERATION)。裸のブール値が通るのは、束縛のないホスト経路 (HOST_TOPUP、単体レベルの呼び出し元) のみである。

> 訳者注: 上の「裸のブール値は束縛のない経路のみ」の記述は v0.1 時点のものです。コミット `0192142` 以降、本番入口 (`new_production_ctx`、`resume_verified`、`Mode::grant_exit_verified`) は遷移ハッシュと束縛された承認を必須とし、既定の `Mode` は束縛のない `SIGNOFF_IRREV` 出口を拒否します。束縛のないリテラル `True` は、レガシーの単体テスト互換経路に限られます (詳細は `FALSIFICATION_REPORT_8358488.ja.md` §5)。

## 3. 未解決の問い (提督への旗艦からの懸念)
1. T11: 提督が**解決済み** (スナップショットと scratch 接頭辞の免除、上記)。未解決: scratch の接頭辞リストをどこに置き、誰が編集してよいか (提案: リポジトリではなくホストの設定)。
2. T4: 提督が**解決済み** (INGRESS_FETCH の分離、上記)。未解決: 許可リストの最初の内容と、ホストごとのレートとサイズの上限 (提督の入力)。
3. 承認の堅牢化: レッドチームの HITL 偽造の所見 (RT-03) を、不可逆な経路を信頼する前に、現行のコードに対して再検証しなければならない。`GAP_REMEDIATION_PLAN.yaml` の監査項目 AUD-HITL-01 として計画しており、`src/` の凍結が解かれたとき (R2/R3) に実施する。
4. SAFE-001 の状態の食い違い (一覧では SPEC_OR_DRAFT_ONLY、マトリクスでは IMPLEMENTED_AND_TESTED): どちらが現行か。
5. `risk.rs` の集約は Unknown と Hold を 1 つの遮断判定にまとめる。ルーターは `Status` を直接読んでよいか。
6. これらの公理の改正は誰が所有するか。憲法は、憲法層の人間による承認を要求する。その改正手続きは非公開リポジトリにあり、ローカルでは入手できなかった。
