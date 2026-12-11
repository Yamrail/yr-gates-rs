"""MCAF v0.2 s3.8 total transition table + s3.4 budgets/streaks + s3.6 provider errors. Pure, deterministic, stdlib only.
Interpretations of gaps in the spec are marked GAP and listed in docs/mcaf/MCAF_SIM_RESULTS.md."""
import copy

STREAK_CODES = ("BUILD_FAILED", "STATIC_AUDIT_FAILED", "BLINDING_HOLD_WITH_REASON")
TERMINAL_HOLD = ("BLOCKED_NO_RETRY", "RETRY_CAP_EXCEEDED", "CONFIRMATION_CAP_EXCEEDED", "UNKNOWN_CODE")
GENKA_CODES = ("HOLD_GENKA_BUDGET_EXCEEDED", "HOLD_GENKA_PROMOTION_DENIED", "HOLD_GENKA_RATE_UNPINNED", "HOLD_GENKA_ARITHMETIC_ERROR")
EXCLUDED = ("HARNESS_FAULT", "PROVIDER_ERROR") + GENKA_CODES
BUDGET_CODE = "REPAIR_BUDGET_EXHAUSTED"
CODES = STREAK_CODES + TERMINAL_HOLD + EXCLUDED + (BUDGET_CODE, "PASS")
STATES = ("DISPATCHED", "GATED", "REPAIR", "PROMOTE", "ACCEPTED", "HOLD")
HOLD_REASONS = frozenset(CODES) | {"HOLD_BB_EXHAUSTED", "PROMOTE_BLOCKED", "AWAIT_HITL_IRREVERSIBLE", "ROUTER_UNKNOWN_STATE", "PROVIDER_HARD_ERROR",
                                    "PROVIDER_RETRY_EXHAUSTED", "PROVIDER_CAP_EXCEEDED", "PROVIDER_UNKNOWN_KIND"}
TIERS = ("T2", "T3", "T4")
BUDGETS = {"T2": 2, "T3": 2, "T4": 4}
GLOBAL_CAP, PROMOS_MAX, N_PROMOTE = 8, 2, 2
CTX = {"T2": 32_768, "T3": 131_072, "T4": 262_144}      # GAP: spec gives no ctx table; illustrative, used only for the 413 rule


def new_ctx(tier="T3", irreversible=False, breakers=None):
    return {"state": "DISPATCHED", "tier": tier, "tier_left": BUDGETS[tier], "global_left": GLOBAL_CAP, "promos": 0, "streak": 0, "last_key": None,
            "irreversible": irreversible, "breakers": dict(breakers or {t: "closed" for t in TIERS}), "pr_retry": 0, "provider_count": 0,
            "hold": None, "log": []}


def _next_tier(t):
    return {"T2": "T3", "T3": "T4"}.get(t)


def _hold(c, reason):
    assert reason in HOLD_REASONS, reason
    c["state"], c["hold"] = "HOLD", reason
    return c


def _promote(c, genka_ok=True):
    """Move to the successor tier. genka_ok=False -> HOLD_GENKA_PROMOTION_DENIED (writes handoff, no cheaper fallback)."""
    nxt = _next_tier(c["tier"])
    if nxt is None:
        return _hold(c, "PROMOTE_BLOCKED")
    if not genka_ok:
        return _hold(c, "HOLD_GENKA_PROMOTION_DENIED")
    c.update(state="PROMOTE", tier=nxt, tier_left=BUDGETS[nxt], promos=c["promos"] + 1, streak=0, last_key=None, pr_retry=0)
    return c


def step(ctx, code, fingerprint=None, promotion_genka_ok=True, provider_kind=None, next_ctx_larger=False):
    """One transition. Returns a NEW ctx (input untouched). Total: any (state, code) input yields a closed-vocabulary result; default HOLD."""
    c = copy.deepcopy(ctx)
    st = c.get("state")
    if st not in STATES:
        c["state"], c["hold"] = "HOLD", "ROUTER_UNKNOWN_STATE"
        return c
    if st == "HOLD":
        return c                                              # sticky: no auto-resume, original reason kept
    if st in ("REPAIR", "PROMOTE", "ACCEPTED"):
        return _hold(c, "ROUTER_UNKNOWN_STATE")                # these states accept no verdict code (dispatch is a driver action)
    if not isinstance(code, str) or code not in CODES:
        return _hold(c, "UNKNOWN_CODE")
    if st == "DISPATCHED":
        c["state"] = "GATED"                                  # s3.8 'all: GATED' (GENKA pre-check is performed by the caller before dispatch)
        return c
    # ---- GATED ----
    if code == "PASS":
        return _hold(c, "AWAIT_HITL_IRREVERSIBLE") if c["irreversible"] else dict(c, state="ACCEPTED")
    if code in GENKA_CODES or code in ("BLOCKED_NO_RETRY", "RETRY_CAP_EXCEEDED", "CONFIRMATION_CAP_EXCEEDED", "HARNESS_FAULT", "UNKNOWN_CODE"):
        return _hold(c, code)
    if code == "PROVIDER_ERROR":
        return _provider(c, provider_kind, promotion_genka_ok, next_ctx_larger)
    # streak-counting and budget verdicts consume one attempt (excluded codes never reach here)
    if c["tier_left"] <= 0 or c["global_left"] <= 0:
        return _hold(c, "RETRY_CAP_EXCEEDED")                  # GAP: a verdict arriving with no attempts left is a cap violation
    c["tier_left"] -= 1
    c["global_left"] -= 1
    t4 = c["tier"] == "T4"
    nxt = _next_tier(c["tier"])
    if code == BUDGET_CODE:
        if t4 or nxt is None:
            return _hold(c, "HOLD_BB_EXHAUSTED")               # GAP: s3.8 says 'else HOLD'; reason chosen by tier
        if c["promos"] >= PROMOS_MAX or c["breakers"].get(nxt) != "closed":
            return _hold(c, "PROMOTE_BLOCKED")
        return _promote(c, promotion_genka_ok)
    key = (code, fingerprint)
    c["streak"] = c["streak"] + 1 if c["last_key"] == key else 1   # a different code/fingerprint resets the streak, never the budget
    c["last_key"] = key
    exhausted = c["streak"] >= N_PROMOTE or c["tier_left"] == 0 or c["global_left"] == 0   # GAP: global cap treated like left==0 (tighter wins)
    if t4:
        return _hold(c, "HOLD_BB_EXHAUSTED") if exhausted else dict(c, state="REPAIR")
    if exhausted:
        if c["promos"] >= PROMOS_MAX or nxt is None or c["breakers"].get(nxt) != "closed":
            return _hold(c, "PROMOTE_BLOCKED")
        return _promote(c, promotion_genka_ok)
    c["state"] = "REPAIR"
    return c


def _provider(c, kind, genka_ok, next_larger):
    """s3.6: provider errors never consume an attempt and never touch streaks."""
    c["provider_count"] += 1
    if c["provider_count"] > 6:
        return _hold(c, "PROVIDER_CAP_EXCEEDED")
    if kind in ("402", "401", "403"):
        c["breakers"][c["tier"]] = "open"
        return _hold(c, "PROVIDER_HARD_ERROR")
    if kind in ("429", "5xx", "timeout"):
        c["pr_retry"] += 1
        if c["pr_retry"] > 3:
            return _hold(c, "PROVIDER_RETRY_EXHAUSTED")
        c["state"] = "DISPATCHED"                              # same tier, back-off, no attempt consumed
        return c
    if kind == "413":
        nxt = _next_tier(c["tier"])
        if nxt and next_larger and c["promos"] < PROMOS_MAX and c["breakers"].get(nxt) == "closed":
            return _promote(c, genka_ok)
        return _hold(c, "PROVIDER_HARD_ERROR")
    if kind in ("400", "malformed"):
        return _hold(c, "HARNESS_FAULT")
    return _hold(c, "PROVIDER_UNKNOWN_KIND")


def resume(ctx, approval_ok):
    """Human sign-off path. A GENKA hold is NEVER cleared by a sign-off (axioms T6); AWAIT_HITL_IRREVERSIBLE is cleared only by a verified approval."""
    c = copy.deepcopy(ctx)
    if c.get("state") != "HOLD":
        return c
    if c["hold"] in GENKA_CODES:
        return c
    if c["hold"] == "AWAIT_HITL_IRREVERSIBLE" and approval_ok is True:
        c["state"], c["hold"] = "ACCEPTED", None
    return c


def topup_clear(ctx, precheck_ok):
    """Only a host-side budget top-up that makes the pre-dispatch check pass clears a GENKA hold; the task re-enters at DISPATCHED."""
    c = copy.deepcopy(ctx)
    if c.get("state") == "HOLD" and c["hold"] in GENKA_CODES and precheck_ok is True:
        c["state"], c["hold"] = "DISPATCHED", None
    return c
