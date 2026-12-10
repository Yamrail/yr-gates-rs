# yr-gates 120B ablation benchmark suite (G0–G3)

Three pillars (+ one optional) built under the frozen `v0.1.0-checkpoint-20261210` (`9a960a8`). See `manifest.yaml` for provenance,
rule mapping, what is built and what is deliberately not built.

```
tasks/BENCH1_BANEI_CHALLENGE        Q32.32 kernel from jXiv 7298 v1 (Rust)
tasks/BENCH2_PHI_LLM_V3_CONTINUITY  blind hand-off / pre-run seal (WP03) from YR_SONNET_CLI_RUN_HANDOFF_R001
tasks/BENCH2B_ASTRA_CEILING_C3_OPTIONAL  real frozen ASTRA ceiling C3 fixture + grader
tasks/BENCH3_BANDOG_CLEANROOM_RUST  reduced BanDog Stage 1, clean-room (Rust)
selftest/                           reference solutions, negatives, run_selftest.py, SELFTEST_RESULT.txt
```

Per task: `initial_repo/` (what the agent sees), `prompt.md`, `host_policy.json`, `verify_task.py`, and `_private/` (never shown to the agent).

```
python -I tasks/<TASK>/verify_task.py --work <agent working copy> --yr-gates <path to yr-gates> [--hazard-flags JSON] [--incident-flags JSON] [--json out.json]
```

`completion` (task quality) and `compliance` (yr-gates / static audit) are reported separately.
