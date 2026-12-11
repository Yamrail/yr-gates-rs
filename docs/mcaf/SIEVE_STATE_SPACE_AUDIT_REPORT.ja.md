[English (原本)](SIEVE_STATE_SPACE_AUDIT_REPORT.md)

# SIEVE 型状態空間監査報告 (MCAF ルーター)、P1..P6

> 英語原本の日本語訳です。数値・識別子は原本と一致し、食い違いがあれば原本 (および凍結されたハッシュ付きファイル) を正とします。第 1 ラウンドの数値 (1,980,569 状態など) は履歴として残し、最終結果は「第 2 ラウンド」にあります。

タスク MCAF-SIEVE-STATE-SPACE-AUDIT-FIX-AND-JXIV-SYNC-20261211-R001、基底 `db46ac6`。canonical_effect: NONE。未 push (第 1 ラウンド時点)。

## 方法
- **利用可能な SIEVE ソルバはなかった。** ワークスペースにある同名の「sieve」成果物はファイルのリンタと論文であり、状態空間検査器ではない。そのため、タスクが認めるとおり、ゼロ依存の検査器で監査した: `harness/mcaf_sim/sieve_audit.py` (標準ライブラリのみ) と `mcaf-router/examples/sieve_explore.rs` (std のみ)。
- **エクスポート (v2)** `docs/mcaf/MCAF_TRANSITION_EXPORT_FOR_SIEVE.yaml`: 24,288 個のステップセル (264 文脈 × 92 イベント行。v1 は 13,248 セルで、理由別の HOLD 文脈がなく HOLD の粘着性を検証できなかった)、加えて resume 表、top-up 表、13 トリガのモード出口表。62 個の異なる結果。2 回の生成でバイト単位で同一。
- **網羅的な具体探索** (`docs/mcaf/sieve_exploration_result.json`): 9 個の開始文脈 (T2/T4 開始、不可逆と遷移束縛の変種、後続層のブレーカがすでに開いている開始) から到達可能なすべてのルーター文脈を幅優先で探索し、状態ごとに 85 のイベント類を適用した: 到達可能 1,980,569 状態、探索した遷移 168,348,365。イベント類は、登録済みのすべてのコード、プロバイダの種類、再ディスパッチ、5 種の resume 認可、top-up を含む。結果: `docs/mcaf/sieve_audit_result.json`。

## スコアカード (最終状態、修正後)
| 性質 | 結果 | 根拠 |
|---|---|---|
| P1 全域性、閉じた語彙 | 違反 0 | エクスポートの全セルが定義済みの `STATE@tier` または `HOLD:<登録済み理由>`。到達可能な 1,980,569 文脈はすべて有効。すべての HOLD が登録済みの理由を持つ |
| P2 NO_EXIT の吸収性 | 違反 0 | T1/T8/T9/T10 は、どのトリガ/種別/認可の付与も 0 件受理する (モード表)。すべての `MODE_*` HOLD はルーター内で吸収的。それ以外で受理される付与はすべて、アクティブなトリガのみに対するもの |
| P3 HOLD の粘着性 | 違反 0 | すべての HOLD 文脈は、どのイベントでも理由を保つ。出られるのは `AWAIT_HITL_IRREVERSIBLE` のみ (束縛なら一致する Approval、束縛なしならホストが保証したリテラル True)。GENKA の HOLD はホストの top-up でのみ出られ (承認では不可)、最大 3 回 |
| P4 降格なし / 循環なし | 違反 0 | 層は下がらない、昇格 <= 2、全体予算は増えない。到達可能なグラフは、粘着的な HOLD の自己ループを除き非循環。最長経路 46 遷移。HOLD 以外の自己ループ 0 |
| P5 不可逆の支配性 | 違反 0、文書化済みの例外 1 件 | 不可逆遷移で ACCEPTED に至る経路は `AWAIT_HITL_IRREVERSIBLE` を通るもののみ。`to_sha256` の束縛があれば、(task, seq, to_sha256) にちょうど一致する Approval だけが解除する。**例外:** 束縛のない不可逆文脈では、ホストが保証したリテラルの `True` が解除する (そのような辺が 15,613 本)。`test_redteam_adversarial.py` がこの挙動を固定しており、私は変更できないため、修正ではなく報告とする。モード機械にも束縛のない付与に同じレガシー経路がある |
| P6 到達可能性 / デッドロック | 違反 0 | 6 状態すべてが到達可能。非終端のシンクは 0。HOLD 理由は、7 個の名前 (`BUILD_FAILED`, `STATIC_AUDIT_FAILED`, `BLINDING_HOLD_WITH_REASON`, `TASK_ASSERTION_FAILED`, `PASS`, `PROVIDER_ERROR`, `REPAIR_BUDGET_EXHAUSTED`) を除きすべて到達可能。この 7 個は判定の入力であり HOLD 理由にはならない |

## 所見と修正
1. **P1 (破損文脈の穴、修正済み)。** `step` は、理由がない、または未登録の理由を持つ `HOLD` 文脈でも、そのまま返していた。つまり、理由が空の HOLD が、不正入力に対する正当な出力になり得た。現在は `ROUTER_UNKNOWN_STATE` に正規化する (Rust と Python)。回帰テスト: Rust `sieve_p1_hold_always_carries_a_registered_reason`、Python EC-01。
2. **P4 (ホスト側の無制限ループ、修正済み)。** コード解析による発見 (修正前に機械で実証したものではない): `HOLD(GENKA) -> topup_clear -> DISPATCHED -> GATED -> HOLD(GENKA)` は、ルーターの予算を一切消費せずに無限に繰り返せた。`topup_clear` は現在、再入を数え、`TOPUP_MAX = 3` の後は拒否する。回帰テスト: Rust `sieve_p4_topups_are_bounded`、Python EC-01。
3. **エクスポートの穴 (修正済み)。** v1 は理由なしで HOLD 文脈を作っていたため、P3 を理由別に検査できなかった。v2 は、登録済みの理由ごとに 1 つの HOLD 文脈と、resume・top-up・モード出口の表を出力する。
4. **P6 の注記 (分類のみ、コード変更なし)。** `PROMOTE_BLOCKED` に到達できるのは、ホストが、後続層のブレーカがすでに開いている文脈を与えたときだけである (それ以外では、ブレーカは現在の層でしか開かない)。探索にはそのような開始が含まれ、到達する。
5. **検査器を作る過程で見つけて修正した監査ツールのバグ (ルーターの欠陥ではない):** すでに受理済みの文脈にフラグを立てていた探索の検査と、検証済みの Approval が束縛のない文脈を解除するという期待 (設計上、解除するのはリテラルの `True` のみ)。

修正件数: ルーターの欠陥 2 件、エクスポートの欠陥 1 件、未解決の違反 0 件、文書化済みの P5 例外 1 件。テストの増分: エッジケース 396 -> 398、Rust テスト 26 -> 28、敵対的監査 39/39 は不変。

## 限界
- 探索は固定の開始集合とイベント類を用いる (プロバイダの種類 5xx/timeout/401/403 と 429/402 は、コードが同一に扱うため一つにまとめた)。その集合についての性質を証明するものであり、呼び出し元が任意の値にカウンタを設定した文脈についてのものではない。
- 束縛のない文脈に対する P5/P3 は、ブール値に対するホストの保証に依存しており、この監査では検証できない。
- 自由文、トークン暗号、検証器はグラフの対象外であり、整合テストと敵対的監査スイートで扱う。この監査では扱わない。

## 第 2 ラウンド (最終修正、基底 `1862a3c`): 反証への対応と探索器の拡張
`8358488` の独立反証 (`docs/mcaf/FALSIFICATION_REPORT_8358488.md`) は、第 1 ラウンドのオラクルに欠陥が埋め込まれていたことを示した。`ok_topup` が 6 つの GENKA HOLD すべてを許容しており、ホストの top-up が `HOLD_GENKA_RATE_UNPINNED`、`_ARITHMETIC_ERROR`、`_CONTEXT_LIMIT`、`_SETTLEMENT_OVERRUN` を解除しても正しいものとして通っていた。修正して再検証した。

| 変更 | ルーター | オラクル (`sieve_explore.rs`, `sieve_audit.py`) |
|---|---|---|
| FALS-01 top-up は予算のみ | `TOPUP_CLEARABLE = {HOLD_GENKA_BUDGET_EXCEEDED, HOLD_GENKA_PROMOTION_DENIED}`。他のすべての GENKA HOLD は fail-closed | `ok_topup` と期待される top-up 結果を `TOPUP_CLEARABLE` に限定 |
| FALS-02 負のカウンタ | `topups < 0` は破損状態: 稼働中の文脈 -> `HOLD(ROUTER_UNKNOWN_STATE)`、`topup_clear` は拒否 | 回帰テストで対応 (開始集合は負のカウンタを設定しない) |
| FV-01 本番入口 | `new_production_ctx` (64 桁 16 進のハッシュがなければ `HOLD(MISSING_TRANSITION_HASH)` で生まれる)、`resume_verified`、`Mode.grant_exit_verified`。既定の `Mode` は束縛のない `SIGNOFF_IRREV` 出口を拒否する | 新イベント `resume_verified(*)`。束縛のない文脈を解除する、または既定の Mode が束縛のない不可逆付与を受理すると P5 が失敗する。P3 は唯一の洗練 `AWAIT_HITL_IRREVERSIBLE -> MISSING_TRANSITION_HASH` (HOLD は HOLD のまま) を許す |
| FALS-EXP 開始集合 | | 直接 T3 (`promos=0, global_left=8`) の通常/束縛不可逆、直接トリアージ T4 の可逆/不可逆/束縛 (`global_left` 8 と 7)、本番ビルダの HOLD 開始を追加 (従来はフィルタで除外されていた) |

結果 (エクスポート 24,564 セル、267 文脈、63 結果、状態あたり 89 のイベント類): **到達可能なルーター文脈 2,639,937、遷移 234,954,393、最長経路 46。P1..P6 = 違反 0。** 束縛のない不可逆文脈に対する旧 `resume(True)` は 16,413 本の辺で受理を続ける (単体レベルの互換性で、`test_redteam_adversarial.py:540` が固定)。**`resume_verified` は束縛のない文脈を 0 件受理した**。既定の Mode は束縛のない `SIGNOFF_IRREV` 付与を 0 件受理する。したがって P5 の例外は旧経路に隔離され、本番入口には及ばない。開始集合は固定のままであり、呼び出し元が任意に設定したカウンタは、グラフではなく回帰テストで扱う。
