"""SIEVE state-space audit (P1..P6) over docs/mcaf/MCAF_TRANSITION_EXPORT_FOR_SIEVE.yaml plus an exhaustive concrete exploration of the Rust router.
stdlib only, deterministic. No external SIEVE binary exists in the workspace (the sibling 'sieve' artifacts are file linters/preprints, not a state-space solver),
so this is the zero-dependency checker the task allows.

usage: python -I harness/mcaf_sim/sieve_audit.py [--explore explore.json] [--json out.json]
 - without --explore it runs `cargo run --release --example sieve_explore` (slow) and parses its JSON.
Exit 0 only if every property reports 0 violations."""
import argparse, json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXPORT = ROOT / "docs" / "mcaf" / "MCAF_TRANSITION_EXPORT_FOR_SIEVE.yaml"
STATES = ["DISPATCHED", "GATED", "REPAIR", "PROMOTE", "ACCEPTED", "HOLD"]
TIERS = ["T2", "T3", "T4"]
CLEARABLE = {"HOLD_GENKA_BUDGET_EXCEEDED", "HOLD_GENKA_PROMOTION_DENIED"}   # FALS-01: only budget shortfalls are cured by a host top-up
GENKA = {"HOLD_GENKA_BUDGET_EXCEEDED", "HOLD_GENKA_PROMOTION_DENIED", "HOLD_GENKA_RATE_UNPINNED", "HOLD_GENKA_ARITHMETIC_ERROR", "HOLD_GENKA_CONTEXT_LIMIT", "HOLD_GENKA_SETTLEMENT_OVERRUN"}
NO_EXIT = {"T1", "T8", "T9", "T10"}
CELL = re.compile(r"^(?:(DISPATCHED|GATED|REPAIR|PROMOTE|ACCEPTED)@(T[234])|HOLD:([A-Z0-9_]+))$")
HEAD = re.compile(r"^  - \{state: (\w+), tier: (T\d), class: ([\w:]+)\}:$")
ROW = re.compile(r"^      (\S+): (\S+)$")


def parse():
    sec, cur, cells = None, None, []
    resume, topup, modex = [], [], {}
    meta = {}
    for ln in EXPORT.read_text(encoding="utf-8").splitlines():
        if not ln.strip() or ln.startswith("#"):
            continue
        if re.match(r"^[a-z_]+:", ln):
            sec = ln.split(":")[0]
            if sec in ("version", "registered_codes"):
                meta[sec] = ln.split(":", 1)[1].strip()
            continue
        if sec == "transitions":
            h = HEAD.match(ln)
            if h:
                cur = h.groups()
                continue
            r = ROW.match(ln)
            if r and cur:
                cells.append((cur, r.group(1), r.group(2)))
        elif sec == "resume":
            m = re.match(r"^  - \{bound: (\w+), hold: (\w+)\}: \{(.*)\}$", ln)
            if m:
                resume.append((m.group(1) == "true", m.group(2), dict(x.split(": ") for x in m.group(3).split(", "))))
        elif sec == "topup":
            m = re.match(r"^  - \{hold: (\w+), topups: (\d+)\}: \{precheck_true: (\S+), precheck_false: (\S+)\}$", ln)
            if m:
                topup.append((m.group(1), int(m.group(2)), m.group(3), m.group(4)))
        elif sec == "mode_exits":
            m = re.match(r'^  (T\d+F?): \{active: (\w+), first_line: "([^"]*)", no_exit: (\w+), accepted_grants: \[(.*)\]\}$', ln)
            if m:
                modex[m.group(1)] = {"active": m.group(2), "no_exit": m.group(4) == "true", "grants": [g for g in m.group(5).split(", ") if g]}
    return cells, resume, topup, modex, meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--explore")
    ap.add_argument("--json")
    a = ap.parse_args()
    if a.explore:
        ex = json.load(open(a.explore))
    else:
        p = subprocess.run(["cargo", "run", "-q", "--release", "--example", "sieve_explore", "--manifest-path", str(ROOT / "mcaf-router" / "Cargo.toml")], capture_output=True, text=True)
        if p.returncode:
            raise SystemExit(p.stderr)
        ex = json.loads(p.stdout)
    cells, resume, topup, modex, meta = parse()
    V = {k: [] for k in ("P1", "P2", "P3", "P4", "P5", "P6")}
    notes = {}

    # ---- P1 totality / closed vocabulary (export)
    bad = [c for c in cells if not CELL.match(c[2])]
    V["P1"] += [f"undefined cell {c}" for c in bad[:5]]
    holds_no_reason = [c for c in cells if c[2].startswith("HOLD@")]
    V["P1"] += [f"HOLD without reason {c}" for c in holds_no_reason[:5]]
    keys = {}
    for (st, tier, cl), k, v in cells:
        keys.setdefault((st, tier, cl), set()).add(k)
    sizes = {len(v) for v in keys.values()}
    if len(sizes) != 1:
        V["P1"].append(f"rows per class are not uniform: {sorted(sizes)}")
    V["P1"] += [f"explore: {x}" for x in ex["P1_totality_closed_vocab"]["examples"]]
    if ex["P1_totality_closed_vocab"]["violations"]:
        V["P1"].append(f"{ex['P1_totality_closed_vocab']['violations']} concrete-state P1 violations")
    notes["cells"] = len(cells)
    notes["classes"] = len(keys)
    notes["distinct_outcomes"] = len({c[2] for c in cells})

    # ---- P3 hold stickiness (export, every HOLD:<reason> class x every event)
    for (st, tier, cl), k, v in cells:
        if st == "HOLD" and v != cl.split(":", 1)[1].join(["HOLD:", ""]):
            V["P3"].append(f"HOLD class {cl} {k} -> {v}")
    for bound, reason, row in resume:
        outs = {k: v for k, v in row.items()}
        for kind, o in outs.items():
            exited = not o.startswith("HOLD:")
            if reason == "AWAIT_HITL_IRREVERSIBLE":
                allowed = (kind == "approval_ok" and bound) or (kind == "bool_true" and not bound)   # unbound: host-attested literal True only; bound: a matching Approval only
                if exited != allowed:
                    V["P3"].append(f"resume bound={bound} {reason} {kind} -> {o}")
            elif exited:
                V["P3"].append(f"resume cleared non-AWAIT hold {reason} via {kind} -> {o}")
            elif o != f"HOLD:{reason}":
                V["P3"].append(f"resume rewrote hold {reason} -> {o}")
    for reason, n, t, f in topup:
        want_t = "DISPATCHED@T3" if (reason in CLEARABLE and n < 3) else f"HOLD:{reason}"
        if t != want_t or f != f"HOLD:{reason}":
            V["P3"].append(f"topup {reason} topups={n}: true->{t} false->{f}")
    if ex["P3_hold_stickiness_and_exit_authority"]["violations"]:
        V["P3"] += ex["P3_hold_stickiness_and_exit_authority"]["examples"]

    # ---- P2 NO_EXIT absorption
    for t in NO_EXIT:
        m = modex.get(t)
        if not m:
            V["P2"].append(f"no mode_exits row for {t}")
            continue
        if m["grants"]:
            V["P2"].append(f"{t} accepted grants {m['grants']}")
        if m["active"] != t or not m["no_exit"]:
            V["P2"].append(f"{t} row inconsistent {m}")
    for t, m in modex.items():
        for g in m["grants"]:
            arg = g.split("/")[0]
            if arg != m["active"] or "still REFUSE" in g:
                V["P2"].append(f"{t}: grant for another trigger or non-clearing: {g}")
    for (st, tier, cl), k, v in cells:
        if st == "HOLD" and cl.startswith("hold:MODE_") and v != cl.split(":", 1)[1].join(["HOLD:", ""]):
            V["P2"].append(f"router mode hold {cl} {k} -> {v}")
    V["P2"] += ex["P2_router_mode_holds_absorbing"]["examples"]
    notes["mode_exit_rows"] = len(modex)

    # ---- P4 promotion DAG / budgets
    order = {t: i for i, t in enumerate(TIERS)}
    for (st, tier, cl), k, v in cells:
        m = CELL.match(v)
        if m and m.group(2) and order[m.group(2)] < order[tier]:
            V["P4"].append(f"tier demotion {st}@{tier}/{cl} {k} -> {v}")
        if v.startswith("PROMOTE@") and order[v.split("@")[1]] != order[tier] + 1:
            V["P4"].append(f"promotion skips or repeats a tier {cl} {k} -> {v}")
    for key in ("P4_monotone_edges", "P4_cycles", "P4_nonhold_self_loops"):
        if ex[key]["violations"]:
            V["P4"] += [f"{key}: {e}" for e in ex[key]["examples"]] or [f"{key}: {ex[key]['violations']}"]
    notes["longest_path_edges"] = ex["longest_path_edges"]

    # ---- P5 irreversible gate dominance
    for (st, tier, cl), k, v in cells:
        if cl == "irreversible" and v.startswith("ACCEPTED@"):
            V["P5"].append(f"irreversible reaches ACCEPTED directly: {st}@{tier} {k}")
        if cl == "irreversible" and st == "GATED" and k.startswith("PASS/") and v != "HOLD:AWAIT_HITL_IRREVERSIBLE":
            V["P5"].append(f"irreversible PASS does not wait for a human: {tier} {v}")
        if cl != "irreversible" and st == "GATED" and k.startswith("PASS/") and cl in ("fresh", "tier_budget_last") and not v.startswith("ACCEPTED@"):
            V["P5"].append(f"reversible PASS not accepted ({cl}): {v}")
    for t, m in modex.items():
        for g in m["grants"]:
            if "/SIGNOFF_IRREV/" in g and "bound=false" in g:
                V["P5"].append(f"default Mode accepts an unbound SIGNOFF_IRREV exit: {t} {g}")
    if ex.get("verified_entry_unbound_accepts", 1) != 0:
        V["P5"].append(f"resume_verified released an unbound context {ex.get('verified_entry_unbound_accepts')} times")
    if "HOLD:MISSING_TRANSITION_HASH" not in ex["abstract_states_reached"]:
        V["P5"].append("production builder never produced HOLD(MISSING_TRANSITION_HASH)")
    if ex["P5_irreversible_short_circuit"]["violations"]:
        V["P5"] += ex["P5_irreversible_short_circuit"]["examples"] or ["short circuit"]
    notes["legacy_unbound_bool_accepts_router_resume"] = ex["unbound_bool_accepts"]
    notes["verified_entry_unbound_accepts"] = ex.get("verified_entry_unbound_accepts")

    # ---- P6 reachability / deadlocks
    if ex["P6_nonterminal_sinks"]["violations"]:
        V["P6"] += ex["P6_nonterminal_sinks"]["examples"] or ["non-terminal sink"]
    unreached = ex["hold_reasons_unreached"]
    VERDICT_ONLY = {"BUILD_FAILED", "STATIC_AUDIT_FAILED", "BLINDING_HOLD_WITH_REASON", "TASK_ASSERTION_FAILED", "PASS", "PROVIDER_ERROR", "REPAIR_BUDGET_EXHAUSTED"}   # verdict inputs, never a hold reason
    notes["hold_reasons_unreached_verdict_only"] = sorted(set(unreached) & VERDICT_ONLY)
    for r in sorted(set(unreached) - VERDICT_ONLY):
        V["P6"].append(f"hold reason {r} is unreachable from any start")
    reached = {s.split(":")[0] for s in ex["abstract_states_reached"]}
    for s in STATES:
        if s not in reached:
            V["P6"].append(f"state {s} unreachable")
    notes["reachable_concrete_states"] = ex["reachable_states"]
    notes["edges_explored"] = ex["edges_explored"]

    score = {k: len(v) for k, v in V.items()}
    out = {"export_cells": len(cells), "notes": notes, "violations": score, "details": {k: v[:20] for k, v in V.items() if v}}
    print(json.dumps(out, indent=1, sort_keys=True))
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    sys.exit(0 if not any(score.values()) else 1)


if __name__ == "__main__":
    main()
