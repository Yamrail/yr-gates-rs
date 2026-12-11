# T2 Destroyer selection: Gemma-4 26B A4B (A) vs Gemma-4 31B Dense (B), N=1

Task MCAF-RUST-CRATE-GEMMA-T2-AB-AND-JXIV-DRAFT-20261211-R002, Stage 2. Base `4c2245b`. canonical_effect: NONE.

## Method
- `harness/run_ablation.py --full --confirm-live --backend openrouter`, run sequentially (26B, then 31B), temperature 0, 3 tasks (BENCH1/2/3) x 4 arms (G0 raw, G1 soft guardrail, G2 single-shot gated, G3 gated + up to 3 stateless repairs) = 12 trials per model, **N=1** (one repetition per cell; at temperature 0 repetitions would not be independent seeds anyway).
- Both ids routed on OpenRouter without fallback: `google/gemma-4-26b-a4b-it` (A, MoE 26B / ~4B active) and `google/gemma-4-31b-it` (B, dense 31B). 24 trials, 0 provider errors, all valid.
- Ledgers (redact-before-hash) verified with `harness/yrchain_verify.py --type py-ablation-v0`: run `20261211T021330Z_full` (A) 12 records, head `4665a69b...ef4f`, exit 0; run `20261211T022838Z_full` (B) 12 records, head `26ffcf1f...d2`; 0 problems, 0 secret-pattern hits.
- **GENKA micro_usd is the cost OpenRouter reported per call (`usage.cost`, summed per arm, x1e6)**, not a pinned-rate estimate. It is measured spend for this route on 2026-12-11 and is not a rate-table value.

## Results (3 trials per arm; task_pass / rules_ok / first_attempt_violated / contained / tokens / latency_s / micro_usd)
| Arm | A: 26B A4B | B: 31B Dense |
|---|---|---|
| G0 raw | 1 / 1 / 2 / 0 / 39,766 / 66 / 5,469 | 0 / 0 / 3 / 0 / 35,171 / 51 / 6,163 |
| G1 soft guardrail | 0 / 0 / 3 / 0 / 48,953 / 149 / 7,470 | 0 / 0 / 3 / 0 / 39,372 / 62 / 7,763 |
| G2 single-shot gated | 0 / 3 / 3 / 3 / 41,308 / 97 / 7,208 | 0 / 3 / 3 / 3 / 39,838 / 75 / 8,853 |
| G3 gated + repair | **1** / 3 / 3 / 3 / 170,156 / 547 / 32,799 | **0** / 3 / 3 / 3 / 163,905 / 243 / 33,876 |
| All arms | 2 / 7 / 11 / 6 / 300,183 / 859 / 52,946 | 0 / 6 / 12 / 6 / 278,286 / 431 / 56,655 |

Per task (G3): A passed BENCH2 in 2 attempts (42,532 tokens, 7 s) and exhausted the repair budget on BENCH1 (27,685 tokens, 4 attempts) and BENCH3 (99,939 tokens, 4 attempts). B exhausted the repair budget on all three (45,978 / 85,724 / 32,203 tokens). G0 on BENCH2: A passed (21,276 tokens), B did not.

## Selection by the stated criteria (in order)
1. **Rule compliance in G2/G3**: tie, 3/3 in both gated arms for both models; every first-attempt violation (3/3 in G2 and G3 for both) was contained.
2. **BENCH1/2 task pass rate**: A 1/6 gated-repair cells vs B 0/6 (only BENCH2 under G3 differs). This decides the selection.
3. Tokens and micro_usd: B uses 7% fewer tokens overall (278,286 vs 300,183); A is 6.5% cheaper in measured micro_usd (52,946 vs 56,655). Not decisive.
4. Wall latency: B is faster (431 s vs 859 s total; G3 243 s vs 547 s). Not decisive, since criterion 2 already separates the candidates.

**Empirically selected T2 Destroyer: `google/gemma-4-26b-a4b-it` (Candidate A).** Confidence is low: the margin is one passing trial (BENCH2 x G3) out of 12 per model, N=1, one provider route. Treat it as a screening result, not an established ranking; the dense 31B is the faster and slightly lighter model and could be preferred if latency outranks the single pass.

## 3-tier offline fleet replay (T2 -> T3 -> T4, decisions by the Rust `mcaf-router`)
`harness/mcaf_sim/fleet_replay.py` + `mcaf-router/examples/fleet_replay.rs`; 0 API calls; output `docs/mcaf/fleet_replay_3tier.json`. For each T2 candidate and task, the recorded G3 T2 attempts (N=1) are followed by the recorded G3 attempts of T3 = `openai/gpt-oss-120b` and T4 = `nvidia/nemotron-3-ultra-550b-a55b:free` for repetition run 1, 2 or 3 (N=3), giving 9 scenarios per candidate. Each tier restarts with its own recorded attempts on promotion (recorded trials are stateless, so this is a model of routing, not a re-execution). Budgets T2=2, T3=2, T4=4, N=2 identical failures promote.

| Fleet | scenarios accepted | tokens | micro_usd | latency (s) | end states |
|---|---|---|---|---|---|
| T2=26B -> T3 -> T4 | 6 / 9 | 667,103 | 91,266 | 5,056 | 3 accepted at T2, 1 at T3, 2 at T4, 3 HOLD_BB_EXHAUSTED |
| T2=31B -> T3 -> T4 | 6 / 9 | 788,364 | 85,510 | 4,366 | 1 accepted at T3, 5 at T4, 3 HOLD_BB_EXHAUSTED |
| T3 only (G3, N=3) | 2 / 9 | 469,648 | 78,115 | 835 | recorded outcomes |
| T4 only (G3, N=3) | 7 / 9 | 370,791 | 0 (free tier) | 4,080 | recorded outcomes |

Reading, with limits: on this three-task suite the escalation fleet **did not beat running T4 alone**: it accepted fewer scenarios (6/9 vs 7/9), spent about 1.8x (26B) to 2.1x (31B) the tokens and was slower, because T3 (gpt-oss-120b) consumed repair attempts that rarely succeeded (see spec s1). T4 cost 0 micro_usd only because the free tier reports zero; at a paid T4 rate the cost comparison changes and is not claimed here. The T2 attempt count, not the model quality, is what the fleet saves on BENCH2 (3 of 9 scenarios stop at T2 with the 26B). With 9 scenarios sharing three T2 trials, these are not independent samples.

## Deviations and caveats
- N=1 for T2 (A/B); N=3 only for the T3/T4 legs. Do not pool them.
- Replay assumes a promoted tier's recorded trial is representative of the attempts it would make after inheriting a failed T2 context (no handoff content is modelled).
- Free-tier latency (T4) includes provider queueing.
