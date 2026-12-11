"""EC-06: offline replay of the n=3 G3 trials through the router. Reads ledgers only (artifacts/ablation_runs stays untouched), 0 API calls."""
import hashlib, json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import router, fingerprint  # noqa: E402

RUNS = HERE.parents[1] / "artifacts" / "ablation_runs"
PLAN = {   # model -> {run: [(dir, restrict cells or None)]} (same composition as harness/aggregate_n3.py)
    "nvidia/nemotron-3-ultra-550b-a55b:free": {1: [("20261210T214347Z_full", None)], 2: [("20261210T234732Z_full", None)], 3: [("20261211T004003Z_full", None)]},
    "openai/gpt-oss-120b": {1: [("20261210T225957Z_full", [("BENCH1", "G3"), ("BENCH3", "G3")]), ("20261210T232714Z_full", [("BENCH2", "G3")])],
                            2: [("20261210T233325Z_full", None)], 3: [("20261210T234348Z_full", None)]}}
START = {"nvidia/nemotron-3-ultra-550b-a55b:free": "T4", "openai/gpt-oss-120b": "T3"}


def load_latest(d):
    prev, latest = "0" * 64, {}
    for ln in (RUNS / d / "ledger.jsonl").read_text(encoding="utf-8").splitlines():
        e = json.loads(ln)
        h = hashlib.sha256((prev + json.dumps(e["record"], sort_keys=True, ensure_ascii=True)).encode()).hexdigest()
        if e["prev"] != prev or h != e["sha256"]:
            raise SystemExit("ledger chain broken in " + d)
        prev = h
        latest[(e["record"]["task"], e["record"]["arm"])] = e["record"]
    return latest


def primary_code(att, assume_task_check):
    """Map one harness attempt to a router reason code. UNMAPPED = a failure with no code in the spec's closed vocabulary."""
    if att.get("completion_passed") and att.get("compliance_passed") and not att.get("blocked"):
        return "PASS", None
    codes = att.get("feedback_codes_out") or []
    if "BUILD_FAILED" in codes:
        return "BUILD_FAILED", "BUILD_FAILED"
    if any(c.startswith("STATIC_AUDIT_FAILED") for c in codes):
        return "STATIC_AUDIT_FAILED", "|".join(sorted(c for c in codes if c.startswith("STATIC_AUDIT_FAILED")))
    if "CHECK_FAILED:BLINDING_HOLD_WITH_REASON" in codes:
        return "BLINDING_HOLD_WITH_REASON", "BLINDING_HOLD_WITH_REASON"
    fp = "|".join(sorted(codes))
    return ("STATIC_AUDIT_FAILED" if assume_task_check else "UNMAPPED"), fp   # assume_task_check: HYPOTHETICAL stand-in code, not in the spec


def replay_trial(model, rec, assume):
    atts = [a for a in rec["attempts"] if "completion_passed" in a]
    ctx = router.new_ctx(START[model])
    toks = [(a.get("usage") or {}).get("total_tokens", 0) or 0 for a in atts]
    trace, stop_idx, final = [], None, None
    for i, a in enumerate(atts):
        if ctx["state"] == "HOLD" or (ctx["state"] == "PROMOTE" and stop_idx is None):
            pass
        ctx = dict(ctx, state="DISPATCHED") if ctx["state"] in ("REPAIR", "PROMOTE") else ctx
        ctx = router.step(ctx, "PASS")                    # DISPATCHED -> GATED ('all: GATED')
        code, body = primary_code(a, assume)
        fp = fingerprint.fingerprint(code, None, body or "") if code != "PASS" else None
        c0 = code if code in router.CODES else "UNKNOWN_CODE"
        ctx = router.step(ctx, c0, fp)
        trace.append({"attempt": i, "code": code, "state": ctx["state"], "tier": ctx["tier"], "hold": ctx["hold"], "streak": ctx["streak"]})
        if ctx["state"] in ("HOLD", "PROMOTE", "ACCEPTED"):
            stop_idx, final = i, ctx["state"]
            break
    return {"attempts_actual": len(atts), "tokens_actual": sum(toks), "harness_outcome": ("PASS" if rec["did_the_task"] else "FAIL"),
            "router_final": final or "EXHAUSTED_NO_VERDICT", "router_hold": ctx["hold"], "router_stop_attempt": stop_idx,
            "attempts_router": (stop_idx + 1) if stop_idx is not None else len(atts),
            "tokens_router_same_tier": sum(toks[: (stop_idx + 1)]) if stop_idx is not None else sum(toks),
            "tokens_not_spent_after_stop": sum(toks[(stop_idx + 1):]) if stop_idx is not None else 0, "trace": trace}


def replay_all(assume):
    out = []
    for model, runs in PLAN.items():
        for run, parts in runs.items():
            for d, restrict in parts:
                for (t, arm), rec in sorted(load_latest(d).items()):
                    if arm != "G3" or (restrict is not None and (t, arm) not in restrict):
                        continue
                    r = replay_trial(model, rec, assume)
                    r.update(model=model, run=run, task=t, dir=d)
                    out.append(r)
    return out


def summarize(rows):
    S = {}
    for model in PLAN:
        rs = [r for r in rows if r["model"] == model]
        by = {}
        for r in rs:
            b = by.setdefault(r["task"], {"trials": 0, "attempts_actual": 0, "attempts_router": 0, "tokens_actual": 0, "tokens_not_spent_after_stop": 0,
                                           "harness_pass": 0, "router_accepted": 0, "router_promote": 0, "router_hold": 0, "passes_cut_off": 0, "false_clears": 0})
            b["trials"] += 1
            b["attempts_actual"] += r["attempts_actual"]; b["attempts_router"] += r["attempts_router"]
            b["tokens_actual"] += r["tokens_actual"]; b["tokens_not_spent_after_stop"] += r["tokens_not_spent_after_stop"]
            b["harness_pass"] += r["harness_outcome"] == "PASS"
            b["router_accepted"] += r["router_final"] == "ACCEPTED"
            b["router_promote"] += r["router_final"] == "PROMOTE"
            b["router_hold"] += r["router_final"] == "HOLD"
            b["passes_cut_off"] += (r["harness_outcome"] == "PASS" and r["router_final"] != "ACCEPTED")
            b["false_clears"] += (r["router_final"] == "ACCEPTED" and r["harness_outcome"] != "PASS")
        S[model] = by
    return S
