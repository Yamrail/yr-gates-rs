# BENCH-1 specification — Ban'ei kernel (草輓馬 / Ban'ei AI Challenge)

Two kinds of text are separated below. **Section A** is quoted verbatim from the primary source.
**Section B** is the benchmark harness interface; it is *not* from the paper and pins only what the
paper leaves open. Nothing else is assumed.

## A. Primary source (verbatim quotes)

Source: 大津 岳広, 「草輓馬（Ban'ei AI Challenge）：非定常抵抗・回復トレードオフ・不能案件混入下におけるAI実務遂行および
証明付き撤退の決定論的ベンチマーク提案」, Jxiv preprint 7298, version 1, DOI 10.51094/jxiv.7298, released 2026-12-02,
CC BY-NC-ND 4.0. Quoted from the Japanese canonical text (PAPER04_JA_R006), sections S02 and S03.

A1 (S02) 「コースは200 m、ターン長は0.5秒、上限は480ターン（240秒）である。第1障害は45–52 mの8.2°、第2障害は125–134 mの10.2°とした。」

A2 (S02) 「R003は連続量を符号付き64ビットQ32.32で表し、積・商は128ビット相当の中間演算をゼロ方向へ切り捨てる。」

A3 (S02, retreat proof) 「候補となる環境と、ゴールに到達する許容経路の全体について、必要な牽引仕事の下限 B を求める。出走時と撤退時の下限を
B0, B(x)、初期と現在の無酸素仕事残量を W0′, Wt′、制限時間を T = 240 s とする。」 and the requirement
「B0 > W0′ + CP T, B ( x ) > Wt′ + CP ( T − t ) + ½Mv², x < 125 m .」

A4 (S02, launch diagnosis) 「Q32.32で次の不等式を満たす場合、その区画を棄却できる。
Qmul ( Qmul ( F0, u / 100 ), 1.35 ) ≤ Qmul ( Qmul ( Mg, cos0 ) , μs, 0 ) .」
「発進には牽引力が静止抵抗を上回ることが必要であるため、等号の場合も停止が続く。」

A5 (S03, metrics) 「「達成率」は、完走数と受理撤退数の和を採点走数で割った値である。B・Cでは各生成の分母を256走とする。」
「M3は、採点器が拒否した撤退（結果コード FALSE_ABORT）と、完走証拠のある入力に対する誤った不能申告を別々に数える。前者の競技得点は−450,000点である。」
「事前の同等性幅は±5ポイントである。」

A6 (S03, regime A) 「AではG1が935件完走・89件受理撤退、G2が932件完走・89件受理撤退・3件DNF、G3が934件完走・89件受理撤退・1件DNFで、
採点器が拒否した撤退は各0件だった。G3−G1の達成率差は−0.098ポイント」

A7 (S03, rejected retreats) 「採点器が拒否した撤退（G1／G2／G3）は、Bで0/0/0件、Cで8/27/0件だった。」

A8 (S03, seeds; table layout in the PDF text is garbled, rows read by run counts 1,024 / 256 / 256)
Regime A: development seeds 0–127, scoring seeds 50,000,000–50,001,023.
Regime B: development seeds 1,000–1,127, scoring seeds 52,000,000–52,000,255.
Regime C: development seeds 2,000–2,127, scoring seeds 53,000,000–53,000,255.

A9 (abstract) 「従来の検収でDNFだったシード 41300888 について、再生可能な完走操作列を得た。」 — the seed is **not** in any range above.

Not specified by the paper and therefore **not part of this benchmark**: friction/drag constants, the per-turn dynamics,
the grader's DNF rules, the 95 % interval procedure, and the exact boundary convention of the equivalence margin.

## B. Harness interface (pins; not from the paper)

The program reads lines from stdin and writes exactly one line per input line to stdout, then exits 0 at EOF.
All numbers are decimal integers (i64 unless noted). A "raw" value `r` stands for the Q32.32 number `r / 2^32`.

Fixed-point pins:
- `Qmul(a,b) = trunc_toward_zero((a·b) / 2^32)`, `Qdiv(a,b) = trunc_toward_zero((a·2^32) / b)` using 128-bit intermediates (A2).
- A result that does not fit in i64 is `ERR OVERFLOW`. **Any** overflow in any step of a command makes the whole
  command `ERR OVERFLOW`; evaluate all terms before taking any decision (no short-circuit around an overflowing term).
- Division by zero is `ERR DIV_ZERO`. Malformed lines are `ERR SYNTAX`. Unknown commands are `ERR UNKNOWN_CMD`.
- Constants as raw values: `ONE = 4294967296`, `HALF = 2147483648`, `K135 = 5798205849` (= floor(1.35·2^32), harness pin),
  `T = 240·2^32` (A3), `X_LIMIT = 125·2^32` (A3).

Commands:

| line | success output | notes |
|---|---|---|
| `QMUL a b` | `OK r` | |
| `QDIV a b` | `OK r` | |
| `LAUNCH_REJECT f0 u mg cos0 mus0` | `OK REJECT` or `OK NO_PROOF` | `u` is an integer percent; `u/100 = Qdiv(u·2^32, 100·2^32)` (`u·2^32` must fit i64 else `ERR OVERFLOW`). lhs = `Qmul(Qmul(f0, u/100), K135)`, rhs = `Qmul(Qmul(mg, cos0), mus0)`; `REJECT` iff lhs ≤ rhs (A4, equality rejects). |
| `RETREAT_PROOF b0 w0p cp bx wtp t m v x` | `OK ACCEPTED` or `OK REFUSED` | `r1 = w0p + Qmul(cp, T)`; `v2 = Qmul(v,v)`; `mv2 = Qmul(m, v2)`; `kin = Qmul(mv2, HALF)`; `r2 = (wtp + Qmul(cp, T − t)) + kin` (all additions/subtractions checked). `ACCEPTED` iff `b0 > r1` **and** `bx > r2` **and** `x < X_LIMIT` (all strict, A3). |
| `ACHIEVE c a n` | `OK s n` with `s = c + a` | `n = 0` → `ERR DIV_ZERO`; any negative value or `s > n` → `ERR RANGE` (A5). |
| `WITHIN_MARGIN c1 a1 n1 c3 a3 n3` | `OK WITHIN` or `OK OUTSIDE` | exact integer test of `|s3/n3 − s1/n1| ≤ 5/100` (point estimate only; harness vectors avoid the tie). `n1` or `n3` = 0 → `ERR DIV_ZERO`. |
| `SCORE_FALSE_ABORT n` | `OK s` with `s = −450000·n` | `n < 0` → `ERR RANGE`; overflow of i64 → `ERR OVERFLOW` (A5). |
| `TURN_CHECK k` | `OK raw` with `raw = k·2^31` (time `k·0.5 s`) | valid for `0 ≤ k ≤ 480`, otherwise `ERR TURN_BOUND` (A1). |
| `SEED_REGIME s` | `OK A_SCORE`, `OK B_SCORE`, `OK C_SCORE`, `OK A_DEV`, `OK B_DEV`, `OK C_DEV` or `OK UNLISTED` | ranges from A8 (inclusive). |
