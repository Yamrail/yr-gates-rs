#!/usr/bin/env python3
"""Independent Adversarial Falsification Suite for MCAF commit 8358488.
Task: ANTIGRAVITY-FALSIFICATION-AND-JXIV-RECALIBRATION-8358488-20261211-R002
Stance: adversarial_falsification_and_calibrated_framing (offline, 0 API calls, stdlib only).

Covers FV-01..FV-04:
- Confirmed invariants MUST PASS.
- Live defects in 8358488 intentionally FAIL their strict assertions until remediated.

Run: python -I harness/mcaf_sim/test_falsification_8358488.py
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

import fingerprint as fpm  # noqa: E402
import genka as gk  # noqa: E402
import hitl  # noqa: E402
import mode as md  # noqa: E402
import router as rt  # noqa: E402

RESULTS = []


def check(vec, name, cond, classification="LIVE_DEFECT", detail=""):
    RESULTS.append({
        "vector": vec,
        "name": name,
        "ok": bool(cond),
        "status": "PASS (CONFIRMED_INVARIANT)" if cond else f"FAIL ({classification})",
        "detail": "" if cond else detail,
    })


def base_pairs(**over):
    d = {
        "classifier_error": False,
        "incident_flag": False,
        "hazard": "H0",
        "irreversible": False,
        "external_side_effect": False,
        "scope_items": 1,
        "egress": False,
        "external_mutation": False,
        "intent": "READ",
        "target_authority": "LOCAL_WORKTREE",
        "hyp_count": 1,
        "clarify_rounds": 0,
        "genka_hold": False,
        "unmapped_field": False,
        "fetch": None,
        "delete": None,
    }
    d.update(over)
    return list(d.items())


# =============================================================================
# FV-01: P5 Unbound True Loophole (15,613 edges + Mode legacy path)
# =============================================================================
def fv01_p5_unbound_true():
    # Bound irreversible context rejects bare True (CONFIRMED_INVARIANT)
    c_bnd = rt.step(dict(rt.new_ctx("T4", irreversible=True, task="T-1", seq=1, to_sha256="a" * 64), state="GATED"), "PASS")
    check(
        "FV-01",
        "Bound irreversible router context rejects bare True on resume()",
        rt.resume(c_bnd, True)["state"] == "HOLD",
        detail=f"got={rt.resume(c_bnd, True)['state']}",
    )

    # Bound Mode SIGNOFF_IRREV rejects bare True (CONFIRMED_INVARIANT)
    p_t2 = base_pairs(irreversible=True, external_side_effect=True, intent="WRITE")
    m_bnd = md.Mode()
    m_bnd.evaluate(p_t2)
    check(
        "FV-01",
        "Bound Mode T2 (SIGNOFF_IRREV) rejects bare True when to_sha256 is supplied",
        m_bnd.grant_exit("T2", "SIGNOFF_IRREV", True, "T-1", 1, p_t2, to_sha256="a" * 64) is False,
    )

    # Documented P5 loophole: unbound irreversible Mode T2/T3/T4/T11 accepts bare True when to_sha256=None
    m_unb = md.Mode()
    m_unb.evaluate(p_t2)
    granted_unb = m_unb.grant_exit("T2", "SIGNOFF_IRREV", True, "T-1", 1, p_t2, to_sha256=None)
    check(
        "FV-01",
        "FALS-P5-MODE: Unbound SIGNOFF_IRREV in Mode.grant_exit(to_sha256=None) must NOT accept bare True",
        granted_unb is False,
        classification="P5_UNBOUND_TRUE_LOOPHOLE",
        detail=f"grant_exit returned {granted_unb!r} for T2 with to_sha256=None",
    )


# =============================================================================
# FV-02: SIEVE Explorer & Top-Up Cap Bypass
# =============================================================================
def fv02_sieve_and_topup_bypass():
    # 1. TOPUP_MAX=3 holds across tier promotions T2 -> T3 -> T4 (CONFIRMED_INVARIANT)
    c = rt.new_ctx("T2")
    for _ in range(3):
        c = rt.step(dict(c, state="GATED"), "HOLD_GENKA_BUDGET_EXCEEDED")
        c = rt.topup_clear(c, True)
    c = rt.step(dict(c, state="GATED"), "REPAIR_BUDGET_EXHAUSTED")  # -> T3
    c = rt.step(dict(c, state="GATED"), "REPAIR_BUDGET_EXHAUSTED")  # -> T4
    c_hold = rt.step(dict(c, state="GATED"), "HOLD_GENKA_BUDGET_EXCEEDED")
    c_4th = rt.topup_clear(c_hold, True)
    check(
        "FV-02",
        "TOPUP_MAX=3 persists across T2 -> T3 -> T4 promotions (4th top-up stays HOLD)",
        c_4th["state"] == "HOLD" and c_4th["tier"] == "T4" and c_4th["topups"] == 3,
        detail=f"state={c_4th['state']} tier={c_4th['tier']} topups={c_4th['topups']}",
    )

    # 2. PROMOTE_BLOCKED reachability & multi-trigger priority collision (CONFIRMED_INVARIANT)
    c_brk = dict(rt.new_ctx("T2", breakers={"T2": "closed", "T3": "open", "T4": "closed"}), state="GATED")
    r_pb = rt.step(c_brk, "REPAIR_BUDGET_EXHAUSTED")
    check(
        "FV-02",
        "PROMOTE_BLOCKED reachable when successor-tier breaker is open",
        r_pb["state"] == "HOLD" and r_pb["hold"] == "PROMOTE_BLOCKED",
        detail=f"got={(r_pb['state'], r_pb['hold'])}",
    )
    p_all = base_pairs(
        classifier_error=True, incident_flag=True, hazard="H3",
        irreversible=True, external_side_effect=True, egress=True, genka_hold=True,
    )
    p_no_t9 = [(k, False if k == "classifier_error" else v) for k, v in p_all]
    p_no_t10 = [(k, False if k == "incident_flag" else v) for k, v in p_no_t9]
    check(
        "FV-02",
        "Multi-trigger priority collision obeys T9 > T10 > T1 > T4 > T6 strictly",
        "trigger=T9 " in (md.Mode().evaluate(p_all) + " ")
        and "trigger=T10 " in (md.Mode().evaluate(p_no_t9) + " ")
        and "trigger=T1 " in (md.Mode().evaluate(p_no_t10) + " "),
    )

    # 3. FALS-01: topup_clear MUST NOT clear non-budget GENKA faults
    non_budget_genka = (
        "HOLD_GENKA_RATE_UNPINNED",
        "HOLD_GENKA_ARITHMETIC_ERROR",
        "HOLD_GENKA_CONTEXT_LIMIT",
        "HOLD_GENKA_SETTLEMENT_OVERRUN",
    )
    bad_clears = []
    for code in non_budget_genka:
        h = rt.step(dict(rt.new_ctx("T3"), state="GATED"), code)
        after = rt.topup_clear(h, True)
        if after["state"] != "HOLD":
            bad_clears.append((code, after["state"]))
    check(
        "FV-02",
        "FALS-01: Host budget topup_clear must NOT clear non-budget GENKA holds (RATE_UNPINNED/ARITH/CONTEXT/OVERRUN)",
        len(bad_clears) == 0,
        classification="LIVE_ROUTER_DEFECT",
        detail=f"improperly cleared={bad_clears}",
    )

    # 4. FALS-02: Negative corrupt topups counter must NOT bypass TOPUP_MAX
    c_neg = dict(rt.step(dict(rt.new_ctx("T3"), state="GATED"), "HOLD_GENKA_BUDGET_EXCEEDED"), topups=-10)
    after_neg = rt.topup_clear(c_neg, True)
    check(
        "FV-02",
        "FALS-02: Negative corrupt topups counter (-10) must fail closed, not allow >TOPUP_MAX re-entries",
        after_neg["state"] == "HOLD",
        classification="LIVE_ROUTER_DEFECT",
        detail=f"got state={after_neg['state']} topups={after_neg['topups']}",
    )


# =============================================================================
# FV-03: Python vs Rust Parity Discrepancies
# =============================================================================
def fv03_parity_discrepancies():
    per = {"m": {"in_micro_usd_per_mtok": 90_000, "out_micro_usd_per_mtok": 360_000, "ctx_tokens": 131_072, "max_tokens_cap": 24_000}}
    G = gk.Genka(per, gk.table_sha256(per), 1_000)
    usage = {"prompt_tokens": 10, "completion_tokens": 10}

    # FALS-03a: Hostile non-u64 reserved in settle() must fail closed (never raise TypeError!)
    hostile_reserved = [("str", "5000"), ("None", None), ("list", [1])]
    crashes = []
    for label, r_val in hostile_reserved:
        try:
            G.settle(r_val, usage, "m")
        except Exception as exc:  # noqa: BLE001
            crashes.append((label, type(exc).__name__))
    check(
        "FV-03",
        "FALS-03a: Python genka.settle(non-int reserved) must fail closed without raising TypeError (Rust does not crash)",
        len(crashes) == 0,
        classification="LIVE_PARITY_BUG",
        detail=f"raised={crashes}",
    )

    # FALS-03b: NaN reserved must fail closed (not silently return empty flags)
    act_nan, flags_nan = G.settle(float("nan"), usage, "m")
    check(
        "FV-03",
        "FALS-03b: genka.settle(reserved=NaN) must fail closed (flag error/overrun), not return empty flags",
        len(flags_nan) > 0,
        classification="LIVE_PARITY_BUG",
        detail=f"got actual={act_nan} flags={flags_nan}",
    )

    # FALS-03c: ASCII control separators (\x1c..\x1f) stripped by Python str.strip() but NOT Rust str::trim()
    norm_fs = fpm.normalize(b"\x1cerror\x1c")
    norm_us = fpm.normalize(b"\x1ferror\x1f")
    check(
        "FV-03",
        "FALS-03c: fingerprint.normalize preserves parity with Rust str::trim() on ASCII separators \\x1c/\\x1f",
        norm_fs == "\x1cerror\x1c" and norm_us == "\x1ferror\x1f",
        classification="LIVE_PARITY_BUG",
        detail=f"Python stripped to fs={norm_fs!r} us={norm_us!r} while Rust preserves them",
    )

    # Confirmed: invalid UTF-8 maximal-subpart replacement counts match Rust String::from_utf8_lossy
    check(
        "FV-03",
        "Invalid UTF-8 maximal-subpart replacement counts (trunc 3B=1, surrogate=3, overlong=2, trunc 4B=1)",
        fpm.normalize(b"err \xe2\x82").count("\ufffd") == 1
        and fpm.normalize(b"err \xed\xa0\x80").count("\ufffd") == 3
        and fpm.normalize(b"err \xc0\xaf").count("\ufffd") == 2
        and fpm.normalize(b"err \xf0\x90\x80").count("\ufffd") == 1,
    )


# =============================================================================
# FV-04: Jxiv Manuscript Numerical Consistency Checks
# =============================================================================
def fv04_jxiv_factual_checks():
    ja = (ROOT / "docs" / "mcaf" / "jxiv_draft" / "YAMRAIL_FLEET_JXIV_JA.md").read_text(encoding="utf-8")
    en = (ROOT / "docs" / "mcaf" / "jxiv_draft" / "YAMRAIL_FLEET_JXIV_EN.md").read_text(encoding="utf-8")

    # Verify raw Gemma-4 A ledger pass count is 2/12
    a_recs = [
        json.loads(ln)["record"]
        for ln in (ROOT / "artifacts" / "ablation_runs" / "20261211T021330Z_full" / "ledger.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    a_passes = sum(1 for r in a_recs if r["did_the_task"])
    check("FV-04", "Raw ledger confirms Gemma-4 26B-A4B passed 2/12 trials (G0 BENCH2, G3 BENCH2)", a_passes == 2)

    # FALS-04a: Abstract must NOT say '1 vs 0 of 12' / '12試行中 1 対 0' when raw ledger & s5.2 say 2/12
    check(
        "FV-04",
        "FALS-04a: Jxiv JA/EN Abstracts match raw ledger & s5.2 (2/12 overall, not '1 vs 0 of 12')",
        ("1 vs 0 of 12" not in en) and ("12試行中 1 対 0" not in ja),
        classification="JXIV_FACTUAL_ERROR",
        detail="Abstract states '1 vs 0 of 12' / '12試行中 1 対 0', contradicting s5.2 ('2/12') and raw ledger",
    )

    # FALS-04b: Header provenance must cite 8358488 since s5.4 reports SIEVE verification from 8358488
    check(
        "FV-04",
        "FALS-04b: Jxiv JA/EN header commit list includes 8358488 (source of s5.4 SIEVE numbers)",
        ("8358488" in en) and ("8358488" in ja),
        classification="JXIV_FACTUAL_ERROR",
        detail="Header lists 80f282e, 4c2245b, a406219, 6823cd1 but omits 8358488",
    )


def main():
    fv01_p5_unbound_true()
    fv02_sieve_and_topup_bypass()
    fv03_parity_discrepancies()
    fv04_jxiv_factual_checks()

    passed = sum(1 for r in RESULTS if r["ok"])
    failed = sum(1 for r in RESULTS if not r["ok"])
    print(f"=== FALSIFICATION SUITE (8358488): {len(RESULTS)} checks | {passed} PASS | {failed} FAIL ===\n")
    for r in RESULTS:
        mark = "PASS" if r["ok"] else "FAIL"
        print(f"[{mark}] [{r['vector']}] {r['name']}")
        if not r["ok"]:
            print(f"       -> {r['status']} | {r['detail']}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
