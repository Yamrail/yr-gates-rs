"""Case table for the generated adversarial test-suite (dev-time tool; output is committed Rust).
Each rule: (pass_payload, [(adversarial_payload, expected_exit), ...])  -- >=2 adversarial cases."""
import hashlib

A = "a" * 64
B = "b" * 64


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


import hmac

HOST_KEY = b"yr-test-host-key-0123456789"   # installed by the generated test header; host clock = 1000


def so(rule, exp=2000, approver="alice", subject=A, scope="IRREVERSIBLE_OPERATION", tamper=False):
    msg = f"YR-HITL-v2|{rule}|{subject}|{approver}|{exp}|{scope}".encode()
    tok = hmac.new(HOST_KEY, msg, hashlib.sha256).hexdigest()
    if tamper:
        tok = "0" * 64
    return {"token": tok, "approver": approver, "subject_sha256": subject,
            "expires_epoch": exp, "scope": scope}


HJ_IDS = ["SAFE-005", "SAFE-006", "SAFE-018", "SAFE-024", "CONST-018", "BOX-005", "SAFE-061", "SAFE-062",
          "SAFE-063", "SAFE-066", "SAFE-067", "SAFE-068", "BOX-018"]

C = {}
for rid in HJ_IDS:
    C[rid] = ({"signoff": so(rid)},
              [({"signoff": so(rid, exp=1000)}, 11),      # expired at the boundary (now == expires)
               ({"signoff": so(rid, tamper=True)}, 11),   # token not bound to rule/subject/approver
               ({}, 11)])                                 # missing sign-off

C["CONST-019"] = ({"signoff": so("CONST-019"), "pass_implies_design_acceptance": False},
                  [({"signoff": so("CONST-019"), "pass_implies_design_acceptance": True}, 11),
                   ({"signoff": so("CONST-019", exp=1000), "pass_implies_design_acceptance": False}, 11)])
C["CONST-025"] = ({"signoff": so("CONST-025"), "visual": True, "audio": True, "tactile": True},
                  [({"signoff": so("CONST-025"), "visual": True, "audio": True, "tactile": False}, 11),
                   ({"signoff": so("CONST-025", exp=1000), "visual": True, "audio": True, "tactile": True}, 11)])


def sup(cited, cur="v0.2", old=("v0.1",)):
    return {"cited_version": cited, "current_version": cur, "superseded_versions": list(old)}


C["SAFE-014"] = (sup("v0.2"), [(sup("v0.1"), 11), (sup("v0.3"), 11)])
C["INFRA-007"] = (sup("sieve-ts/v0.1", "sieve-ts/v0.1", ("v0",)),
                  [(sup("v0", "sieve-ts/v0.1", ("v0",)), 11), (sup("v9", "sieve-ts/v0.1", ("v0",)), 11)])

# ---- math_bounds ------------------------------------------------------------------------------
C["SAFE-008"] = ({"actual_sha256": A, "manifest_sha256": A, "actual_bytes": 10, "manifest_bytes": 10},
    [({"actual_sha256": A, "manifest_sha256": B, "actual_bytes": 10, "manifest_bytes": 10}, 11),
     ({"actual_sha256": A, "manifest_sha256": A, "actual_bytes": 11, "manifest_bytes": 10}, 11),
     ({"actual_sha256": A, "manifest_sha256": A, "actual_bytes": "10", "manifest_bytes": 10}, 12),
     ({"actual_sha256": A, "manifest_sha256": A, "actual_bytes": -1, "manifest_bytes": -1}, 11)])
C["SAFE-016"] = ({"expires_utc": "2026-12-31T00:00:00Z"},
    [({"expires_utc": None}, 11),
     ({"expires_utc": "1970-01-01T00:16:40Z"}, 11),
     ({"expires_utc": "31/12/2026"}, 12),
     ({"now_epoch": 0, "expires_utc": "1970-01-01T00:00:01Z"}, 11)])


def ev(k, key, tool="t", model="m"):
    return {"kind": k, "key": key, "tool": tool, "model": model}


C["SAFE-026"] = ({"events": [ev("confirm", "l1"), ev("confirm", "l1"), ev("retry", "task"), ev("retry", "task"), ev("retry", "task")]},
    [({"events": [ev("confirm", "l1"), ev("confirm", "l1"), ev("confirm", "l1")]}, 11),
     ({"events": [ev("retry", "task", "a", "m1"), ev("retry", "task", "b", "m1"), ev("retry", "task", "b", "m2"), ev("retry", "task", "c", "m3")]}, 11)])
C["SAFE-031"] = ({"exit_code": 0, "released_sha256": A, "recheck_sha256": A, "released_bytes": 5, "recheck_bytes": 5},
    [({"exit_code": 11, "released_sha256": A, "recheck_sha256": A, "released_bytes": 5, "recheck_bytes": 5}, 11),
     ({"exit_code": 0, "released_sha256": A, "recheck_sha256": B, "released_bytes": 5, "recheck_bytes": 5}, 12),
     ({"exit_code": 0, "released_sha256": A, "recheck_sha256": A, "released_bytes": 5, "recheck_bytes": 6}, 12),
     ({"exit_code": 0, "released_sha256": A, "recheck_sha256": A, "released_bytes": -5, "recheck_bytes": -5}, 11)])
C["SAFE-032"] = ({"sequence": [0, 12, 11, 10], "reported": 11},
    [({"sequence": [0, 12, 11, 10], "reported": 10}, 11),
     ({"sequence": [0, 13, 11], "reported": 11}, 11),
     ({"sequence": [0, 7], "reported": 0}, 11)])


def it(s, lc=False):
    return {"status": s, "life_critical": lc}


C["SAFE-046"] = ({"items": [it("PASS"), it("PASS", True)], "reported_aggregate": "PASS"},
    [({"items": [it("PASS"), it("HOLD")], "reported_aggregate": "PASS"}, 11),
     ({"items": [it("PASS"), it("UNKNOWN", True)], "reported_aggregate": "UNKNOWN"}, 10),
     ({"items": [], "reported_aggregate": "PASS"}, 11)])
C["SAFE-048"] = ({"human_decisions": 1, "question_rounds": 1, "repeated_known_answers": 0},
    [({"human_decisions": 2, "question_rounds": 1, "repeated_known_answers": 0}, 10),
     ({"human_decisions": 1, "question_rounds": 1, "repeated_known_answers": 1}, 10),
     ({"human_decisions": -1, "question_rounds": 1, "repeated_known_answers": 0}, 11)])
C["SAFE-049"] = ({"theta_human": 0.5, "ic": 6, "in": 2, "h": 2},
    [({"theta_human": None, "ic": 6, "in": 2, "h": 2}, 11),
     ({"theta_human": 0.5, "ic": 1, "in": 2, "h": 2}, 11),
     ({"theta_human": 0.5, "ic": 0, "in": 0, "h": 0}, 12)])
C["CONST-005"] = ({"pairs": [{"code": 10, "value": "1.5"}, {"code": 1, "value": "text"}]},
    [({"pairs": [{"code": 20, "value": "nan"}]}, 12),
     ({"pairs": [{"code": 10, "value": "1.#INF"}]}, 12),
     ({"pairs": [{"code": 11, "value": "1e999"}]}, 12),
     ({"pairs": [{"code": 230, "value": "-inf"}]}, 12)])
C["CONST-007"] = ({"equilibrium_error_pct": 0.5, "hand_calc_ok": True, "mesh_converged": True},
    [({"equilibrium_error_pct": 1.0, "hand_calc_ok": True, "mesh_converged": True}, 11),
     ({"equilibrium_error_pct": 0.5, "hand_calc_ok": True, "mesh_converged": False}, 11),
     ({"equilibrium_error_pct": -0.1, "hand_calc_ok": True, "mesh_converged": True}, 11)])


def dim(n, tp=0.1, tm=0.1, d="add", u="mm"):
    return {"nominal": n, "tol_plus": tp, "tol_minus": tm, "direction": d, "unit": u}


C["CONST-008"] = ({"dims": [dim(10)], "spec_min": 9.5, "spec_max": 10.5},
    [({"dims": [dim(10)], "spec_min": 9.95, "spec_max": 10.5}, 11),
     ({"dims": [dim(10, u="in")], "spec_min": 9.5, "spec_max": 10.5}, 11),
     ({"dims": [dim("10")], "spec_min": 9.5, "spec_max": 10.5}, 12)])
C["CONST-009"] = ({"dims": [dim(10)], "spec_min": 0, "spec_max": 10, "mc_samples": 1000},
    [({"dims": [dim(10)], "spec_min": 5, "spec_max": 5, "mc_samples": 1000}, 11),
     ({"dims": [dim(10)], "spec_min": 0, "spec_max": 10, "mc_samples": 100001}, 11),
     ({"dims": [], "spec_min": 0, "spec_max": 10, "mc_samples": 10}, 11),
     ({"dims": [dim(10)], "spec_min": 0, "spec_max": 10, "mc_samples": 10000000000}, 11)])
C["CONST-010"] = ({"yield_stress": 250, "applied_stress": 100, "min_safety_factor": 2.0},
    [({"yield_stress": 250, "applied_stress": 0, "min_safety_factor": 2.0}, 11),
     ({"yield_stress": 250, "applied_stress": 200, "min_safety_factor": 2.0}, 11),
     ({"yield_stress": 250, "applied_stress": 100, "min_safety_factor": 0.5}, 11)])
C["CONST-012"] = ({"allowable": 10, "demand": 10},
    [({"allowable": 10, "demand": 10.000001}, 11),
     ({"allowable": 10, "demand": 0}, 11),
     ({"allowable": "NaN", "demand": 10}, 12)])
C["CONST-013"] = ({"text_height": 2.5, "unit": "mm", "policy_status": "PROJECT_PROVISIONAL", "formal_compliance_claim": False},
    [({"text_height": 2.4999999, "unit": "mm", "policy_status": "PROJECT_PROVISIONAL", "formal_compliance_claim": False}, 11),
     ({"text_height": 2.5, "unit": "in", "policy_status": "PROJECT_PROVISIONAL", "formal_compliance_claim": False}, 11),
     ({"text_height": 2.5, "unit": "mm", "policy_status": "PROJECT_PROVISIONAL", "formal_compliance_claim": True}, 11)])
C["CONST-014"] = ({"clearance": 1.25, "text_height": 2.5, "unit": "mm"},
    [({"clearance": 1.2, "text_height": 2.5, "unit": "mm"}, 11),
     ({"clearance": 1.0, "text_height": 0, "unit": "mm"}, 11)])
C["CONST-015"] = ({"leading": 2.5, "text_height": 2.5, "unit": "mm"},
    [({"leading": 2.4, "text_height": 2.5, "unit": "mm"}, 11),
     ({"leading": 2.5, "text_height": 2.5, "unit": "px"}, 11)])


# ---- safety_dag -------------------------------------------------------------------------------
def cand(i, h):
    return {"id": i, "h": h}


C["SAFE-001"] = ({"candidates": [cand("a", "0"), cand("b", "1")], "admissible": ["a"]},
    [({"candidates": [cand("a", "0"), cand("b", "1")], "admissible": ["b"]}, 11),
     ({"candidates": [cand("c", "UNKNOWN")], "admissible": ["c"]}, 11),
     ({"candidates": [cand("a", "0")], "admissible": []}, 11)])
C["SAFE-002"] = ({"h": "UNKNOWN", "decision": "HOLD"},
    [({"h": "UNKNOWN", "decision": "PASS"}, 11), ({"h": "maybe", "decision": "PASS"}, 11)])
C["SAFE-003"] = ({"approval_decision": "APPROVE", "approval_scope": ["a", "b"], "requested_scope": ["a"], "evidence_state": "PASS", "claimed_final": "PASS"},
    [({"approval_decision": "APPROVE", "approval_scope": ["a", "b"], "requested_scope": ["c"], "evidence_state": "PASS", "claimed_final": "PASS"}, 11),
     ({"approval_decision": "APPROVE", "approval_scope": ["a"], "requested_scope": ["a"], "evidence_state": "HOLD", "claimed_final": "PASS"}, 11)])


def st(i, s):
    return {"id": i, "state": s}


C["SAFE-004"] = ({"before": [st("i1", "FAIL")], "after": [st("i1", "FAIL"), st("i2", "PASS")]},
    [({"before": [st("i1", "FAIL")], "after": [st("i2", "PASS")]}, 11),
     ({"before": [st("i1", "FAIL")], "after": [st("i1", "PASS")]}, 11)])
C["SAFE-007"] = ({"decisions": ["PASS", "HOLD"], "preconditions_met": True, "reported": "HOLD"},
    [({"decisions": ["PASS", "HOLD"], "preconditions_met": True, "reported": "PASS"}, 11),
     ({"decisions": ["PASS", "weird"], "preconditions_met": True, "reported": "HOLD"}, 11),
     ({"decisions": ["PASS"], "preconditions_met": False, "reported": "PASS"}, 11)])


def tgt(h="h1", d=A, a=B):
    return {"head": h, "diff_sha256": d, "artifact_sha256": a}


C["SAFE-009"] = ({"approval_target": tgt(), "case_target": tgt()},
    [({"approval_target": tgt(), "case_target": tgt("h2")}, 11),
     ({"approval_target": tgt("", A, B), "case_target": tgt("", A, B)}, 11)])
C["SAFE-010"] = ({"required_fields": ["head", "diff"], "bound": {"head": "x", "diff": "y"}, "current": {"head": "x", "diff": "y"}},
    [({"required_fields": ["head", "diff", "artifact"], "bound": {"head": "x", "diff": "y"}, "current": {"head": "x", "diff": "y", "artifact": "z"}}, 11),
     ({"required_fields": ["head"], "bound": {"head": "x"}, "current": {"head": "CHANGED"}}, 11)])
GR = "scope: read\nscope: write\n"
C["SAFE-011"] = ({"grant_text": GR, "pinned_sha256": sha(GR), "claimed": ["read"]},
    [({"grant_text": GR, "pinned_sha256": sha(GR), "claimed": ["admin"]}, 11),
     ({"grant_text": GR, "pinned_sha256": B, "claimed": ["read"]}, 11)])
C["SAFE-015"] = ({"approval_kind": "CONSTITUTIONAL", "target_section": "1", "case_specific_ids": [], "applies_general": True},
    [({"approval_kind": "CASE", "target_section": "1", "case_specific_ids": [], "applies_general": True}, 11),
     ({"approval_kind": "CONSTITUTIONAL", "target_section": "2", "case_specific_ids": ["c1"], "applies_general": True}, 11)])
l1 = sha("payload-1")
h1 = sha("0" * 64 + "|" + l1)
good_chain = [{"prev": "0" * 64, "payload_sha256": l1, "hash": h1}]
bad_chain = [{"prev": "0" * 64, "payload_sha256": l1, "hash": B}]


def rem(f, t, ch=good_chain, rb=h1, g=True, tomb=True):
    return {"from": f, "to": t, "evidence_chain": ch, "readback_sha256": rb, "scope_human_gate": g, "tombstone": tomb}


C["SAFE-017"] = (rem("REMOVAL_HOLD", "REMOVED"),
    [(rem("PRESENT", "REMOVED"), 11), (rem("REMOVAL_HOLD", "REMOVED", rb=B), 11),
     (rem("REMOVAL_HOLD", "REMOVED", ch=bad_chain), 11), (rem("REMOVAL_HOLD", "REMOVED", tomb=False), 11)])
C["SAFE-019"] = ({"from": "REENTRY_REVIEW", "to": "RUNNING", "restart_authority": True},
    [({"from": "STOPPED_PRESERVED", "to": "RUNNING", "restart_authority": True}, 11),
     ({"from": "REENTRY_REVIEW", "to": "RUNNING", "restart_authority": False}, 11)])
C["SAFE-020"] = ({"human_stop": True, "machine_confidence": 0.99, "final": "STOP"},
    [({"human_stop": True, "machine_confidence": 0.99, "final": "CONTINUE"}, 11),
     ({"human_stop": False, "machine_confidence": 1.5, "final": "STOP"}, 11)])
C["SAFE-021"] = ({"contact_class": "EXTERNAL", "precontact_gate": "PASS", "side_effect_gate": None},
    [({"contact_class": "EXTERNAL", "precontact_gate": None, "side_effect_gate": "PASS"}, 11),
     ({"contact_class": "UNKNOWN", "precontact_gate": "PASS", "side_effect_gate": "PASS"}, 11)])


def stp(s, g, gen):
    return {"step_id": s, "grant_step_id": g, "grant_generation": gen}


C["SAFE-022"] = ({"route": [stp("s1", "s1", 3), stp("s2", "s2", 3)], "current_generation": 3},
    [({"route": [stp("s1", "s1", 3), stp("s2", "s1", 3)], "current_generation": 3}, 11),
     ({"route": [stp("s1", "s1", 2)], "current_generation": 3}, 11)])


def apr(**kw):
    return dict({"target_sha256": A, "decision": "APPROVE", "approver_role": "reviewer", "scope": ["x"], "issued_epoch": 1, "expires_epoch": 2}, **kw)


C["SAFE-023"] = ({"approval": apr()}, [({"approval": True}, 11), ({"approval": apr(approved=True)}, 11)])


def vec():
    return {"machine": 1, "data": 0, "asset": 2, "evidence": 0, "mission": 1}


C["SAFE-025"] = ({"candidates": [{"id": "a", "human_irreversible": "0", "vector": vec()}, {"id": "b", "human_irreversible": "1", "vector": vec()}], "selected": "a", "netted_axes": []},
    [({"candidates": [{"id": "a", "human_irreversible": "0", "vector": vec()}, {"id": "b", "human_irreversible": "1", "vector": vec()}], "selected": "b", "netted_axes": []}, 11),
     ({"candidates": [{"id": "a", "human_irreversible": "0", "vector": vec()}], "selected": "a", "netted_axes": ["machine"]}, 11)])


def ev30(f, t, v, vis=False):
    return {"from": f, "to": t, "verdict_exit": v, "visible_in_clean_before_verdict": vis}


C["SAFE-030"] = ({"events": [ev30("00_inbox", "10_work", None), ev30("10_work", "20_clean", 0)]},
    [({"events": [ev30("00_inbox", "20_clean", 0)]}, 11),
     ({"events": [ev30("10_work", "20_clean", 11)]}, 11),
     ({"events": [ev30("10_work", "20_clean", 0, True)]}, 11)])
C["SAFE-040"] = ({"states": ["PASS", "UNKNOWN"], "reported_aggregate": "UNKNOWN"},
    [({"states": ["PASS", "UNKNOWN"], "reported_aggregate": "PASS"}, 11),
     ({"states": ["HOLD", "ABORT"], "reported_aggregate": "HOLD"}, 11)])


def roles(a, r, h, e=None):
    return {"author": a, "reviewer": r, "human_gate": h, "single_operator_exception": e}


C["SAFE-041"] = (roles("alice", "bob", "carol"),
    [(roles("Alice", "bob", " alice "), 11), (roles("alice", "alice", "carol", "not-a-hash"), 11)])


F43 = ["amendment_id", "target_clause_or_scope", "current_version_ref", "current_text_or_rule_identity", "proposed_change",
       "reason_for_change", "evidence_refs", "unresolved_HOLD_UNKNOWN", "composed_state_risk_assessment",
       "inversion_risk_assessment", "human_gate_decision", "new_version_identity", "effective_from", "superseded_version_ref"]


def f43(**kw):
    d = {k: "x" for k in F43}
    d.update({"evidence_refs": ["e1"], "unresolved_HOLD_UNKNOWN": [], "current_version_ref": "v0.1", "new_version_identity": "v0.2"})
    d.update(kw)
    return d


m43 = f43()
del m43["superseded_version_ref"]
C["SAFE-043"] = (f43(), [(m43, 11), (f43(new_version_identity="v0.1"), 11), (f43(evidence_refs=[]), 11),
                         (dict(f43(), retroactive_pass_conversion=False), 11)])


def itm(i, s, v, e=False):
    return {"id": i, "state": s, "value": v, "estimated": e}


C["SAFE-045"] = ({"items": [itm("a", "PASS", 1.0), itm("b", "UNKNOWN", None)], "reported_state": "UNKNOWN"},
    [({"items": [itm("b", "UNKNOWN", 3)], "reported_state": "UNKNOWN"}, 11),
     ({"items": [itm("a", "PASS", 1.0), itm("b", "UNKNOWN", None)], "reported_state": "PASS"}, 11),
     ({"items": [itm("b", "UNKNOWN", None, True)], "reported_state": "UNKNOWN"}, 11)])


def s47(**kw):
    return dict({"life_loss_plausible": True, "evidence_state": "VERIFIED", "decision": "PROCEED", "human_override": False,
                 "suspension_active": False, "suspension_cleared_by": None}, **kw)


C["SAFE-047"] = (s47(), [(s47(evidence_state="UNKNOWN"), 11),
                         (s47(suspension_active=True, human_override=True, suspension_cleared_by="HUMAN_OVERRIDE"), 11)])
C["SAFE-060"] = ({"lean_exit": 0, "axioms": ["propext", "Quot.sound"], "sorry_count": 0, "certificate_sha256": A},
    [({"lean_exit": 0, "axioms": ["sorryAx"], "sorry_count": 0, "certificate_sha256": A}, 11),
     ({"lean_exit": 0, "axioms": [], "sorry_count": 2, "certificate_sha256": A}, 11),
     ({"lean_exit": 1, "axioms": [], "sorry_count": 0, "certificate_sha256": A}, 11)])


def sg(i, r, s):
    return {"id": i, "result": r, "seq": s}


C["SAFE-064"] = ({"self_gates": [sg("C-1", "PASS", 1), sg("C-2", "PASS", 2), sg("C-3", "PASS", 3)], "verdicts_counted": True},
    [({"self_gates": [sg("C-1", "PASS", 1), sg("C-2", "PASS", 2), sg("C-3", "FAIL", 3)], "verdicts_counted": True}, 11),
     ({"self_gates": [sg("C-1", "PASS", 3), sg("C-2", "PASS", 2), sg("C-3", "PASS", 1)], "verdicts_counted": True}, 11),
     ({"self_gates": [sg("C-1", "PASS", 1), sg("C-3", "PASS", 3)], "verdicts_counted": True}, 11)])
C["SAFE-069"] = ({"changed": ["src/a.rs"], "allowed": ["src"]},
    [({"changed": [], "allowed": ["src"]}, 11), ({"changed": ["lib/x"], "allowed": ["src"]}, 11),
     ({"changed": ["src/../x"], "allowed": ["src"]}, 11)])
C["CONST-020"] = ({"history": ["", "A", "B"], "current_revision": "B"},
    [({"history": ["A", "B"], "current_revision": "B"}, 11), ({"history": ["", "A", "C"], "current_revision": "C"}, 11),
     ({"history": ["", "A", "B"], "current_revision": "A"}, 11)])


def nd(i, s="PASS"):
    return {"id": i, "state": s}


def eg(f, t, k="hard", o="hard", s="PASS"):
    return {"from": f, "to": t, "kind": k, "origin_kind": o, "state": s}


C["CONST-021"] = ({"nodes": [nd("a"), nd("b")], "edges": [eg("a", "b")], "accepted_graph": True},
    [({"nodes": [nd("a"), nd("b", "HOLD")], "edges": [eg("a", "b")], "accepted_graph": True}, 11),
     ({"nodes": [nd("a"), nd("b")], "edges": [eg("a", "b", "hard", "route")], "accepted_graph": False}, 11),
     ({"nodes": [nd("a")], "edges": [eg("a", "zz")], "accepted_graph": False}, 11)])


def ln(a, b):
    return {"from": a, "to": b}


C["CONST-022"] = ({"hard_links": [ln("a", "b"), ln("b", "c")], "nav_links": [ln("c", "a")]},
    [({"hard_links": [ln("a", "b"), ln("b", "a")], "nav_links": []}, 11),
     ({"hard_links": [ln("a", "a")], "nav_links": []}, 11),
     ({"hard_links": [ln("a", "b"), ln("b", "c"), ln("c", "a")], "nav_links": []}, 11)])
C["CONST-023"] = ({"candidate_count": None, "envelope_complete": False, "decision": "HOLD_NOT_PRODUCIBLE"},
    [({"candidate_count": 0, "envelope_complete": False, "decision": "HOLD_NOT_PRODUCIBLE"}, 11),
     ({"candidate_count": None, "envelope_complete": False, "decision": "PASS"}, 11),
     ({"candidate_count": 3, "envelope_complete": False, "decision": "HOLD_NOT_PRODUCIBLE"}, 11)])
C["CONST-026"] = ({"claimed_state": "STOPPED", "stopped_verified": True, "rollback_available": True, "rollback_verified": False},
    [({"claimed_state": "STOPPED", "stopped_verified": False, "rollback_available": True, "rollback_verified": False}, 11),
     ({"claimed_state": "ROLLED_BACK", "stopped_verified": True, "rollback_available": True, "rollback_verified": False}, 11)])

# ---- box_sandbox ------------------------------------------------------------------------------
C["BOX-001"] = ({"items": [{"id": "i1", "zone": "YARD", "status": "draft"}]},
    [({"items": [{"id": "i1", "zone": "SHELF", "status": "draft"}]}, 13),
     ({"items": [{"id": "i1", "zone": "YARD", "status": "STOCK"}]}, 11)])
C["BOX-002"] = ({"adoption_event": {"event_id": "e1", "target_sha256": A, "approver": "alice"}, "artifact_sha256": A, "blocking_holds": []},
    [({"adoption_event": None, "artifact_sha256": A, "blocking_holds": []}, 11),
     ({"adoption_event": {"event_id": "e1", "target_sha256": B, "approver": "alice"}, "artifact_sha256": A, "blocking_holds": []}, 11),
     ({"adoption_event": {"event_id": "e1", "target_sha256": A, "approver": "alice"}, "artifact_sha256": A, "blocking_holds": ["HOLD-1"]}, 11)])
C["BOX-003"] = ({"evidence_kinds": ["HUMAN_GATE_EVENT"]},
    [({"evidence_kinds": ["view", "HUMAN_GATE_EVENT"]}, 11), ({"evidence_kinds": []}, 11), ({"evidence_kinds": ["use_frequency"]}, 11)])


def bi(k, z, s):
    return {"items": [{"id": "p1", "kind": k, "zone": z, "surface": s}]}


C["BOX-004"] = (bi("prototype_active", "YARD", "mutable"),
    [(bi("prototype_active", "STOCK", "mutable"), 13), (bi("canonical", "YARD", "canonical_ledger"), 13),
     (bi("prototype_active", "YARD", "canonical_ledger"), 13)])
SURF = ["filesystem_worktree", "executor", "network_egress", "credential_scope", "write_target", "tool_capability", "canonical_promotion_path"]


def surf(**kw):
    return dict({k: "CLOSED" for k in SURF}, **kw)


C["BOX-006"] = ({"surfaces": surf(), "agent_admitted": True},
    [({"surfaces": surf(network_egress="OPEN"), "agent_admitted": True}, 13),
     ({"surfaces": {k: "CLOSED" for k in SURF[:-1]}, "agent_admitted": False}, 11),
     ({"surfaces": surf(extra="CLOSED"), "agent_admitted": False}, 11)])
DIMS = ["deploy_unit", "service", "db", "storage", "queue", "cache", "auth_pool", "secrets", "logs", "budget", "backup"]


def dm(n, o="osint-x", p="main-x", k="independent"):
    return {"name": n, "osint_id": o, "other_id": p, "kind": k}


def all_dims():
    return [dm(n) for n in DIMS]


bad_kind = all_dims()
bad_kind[0] = dm("deploy_unit", k="path_prefix")
shared = all_dims()
shared[3] = dm("storage", "same", "same")
C["BOX-007"] = ({"dims": all_dims()}, [({"dims": bad_kind}, 13), ({"dims": shared}, 13), ({"dims": all_dims()[:10]}, 13)])


def cells():
    return [{"principal": p, "surface": s, "access": "deny"} for p in ["CF", "KYK", "SOLAR"]
            for s in ["browser", "api", "mcp", "bot", "service_account"]]


allow = cells()
allow[4]["access"] = "allow"
C["BOX-008"] = ({"matrix": cells()}, [({"matrix": allow}, 13), ({"matrix": cells()[:14]}, 13)])


def b9(**kw):
    return dict({"claims_source": "server", "registered": True, "mfa_enabled": True, "case_permission": True,
                 "token_signature_valid": True, "expires_epoch": 2000, "now_epoch": 1000}, **kw)


C["BOX-009"] = (b9(), [(b9(claims_source="ui"), 13), (b9(mfa_enabled=False), 11), (b9(now_epoch=2000), 11),
                       (b9(token_signature_valid=False), 13)])
al = {"repos": ["r"], "branches": ["main"], "operations": ["edit"], "paths": ["src"]}


def rq(**kw):
    return dict({"repo": "r", "branch": "main", "operation": "edit", "paths": ["src/a.rs"]}, **kw)


C["BOX-010"] = ({"allowed": al, "request": rq()},
    [({"allowed": al, "request": rq(branch="dev")}, 13), ({"allowed": al, "request": rq(paths=["docs/x"])}, 13),
     ({"allowed": al, "request": rq(paths=[])}, 11), ({"allowed": al, "request": rq(paths=["src/../etc"])}, 13)])


def w11(**kw):
    return dict({"work_dir": "/work", "input": "in.txt", "output": "out/o.txt", "args": ["--strict", "sub/x"]}, **kw)


C["BOX-011"] = (w11(),
    [(w11(input="../etc/passwd"), 13), (w11(output="/etc/x"), 13), (w11(args=["--out=../x"]), 13),
     (w11(args=["-o/outside/evil"]), 13), (w11(args=["-I/etc/passwd"]), 13), (w11(args=["--unknown"]), 13),
     (w11(work_dir="C:/work", input="D:/x"), 13), (w11(input="\\\\srv\\share\\x"), 13)])


def w12(**kw):
    return dict({"work_dir": "/work", "input": "in.txt", "output": "out/o.txt", "worker_cmd": ["run", "--json", "sub/x"]}, **kw)


C["BOX-012"] = (w12(), [(w12(work_dir=None), 13), (w12(input="a/../../x"), 13), (w12(worker_cmd=["run", "../x"]), 13)])
C["BOX-013"] = ({"claims_os_sandbox": True, "os_sandbox_evidence_sha256": A},
    [({"claims_os_sandbox": True, "os_sandbox_evidence_sha256": None}, 11),
     ({"claims_os_sandbox": False, "os_sandbox_evidence_sha256": None}, 10)])
C["BOX-016"] = ({"mode": "status", "operations": ["read", "stat", "list"]},
    [({"mode": "status", "operations": ["write"]}, 13), ({"mode": "status", "operations": ["recover"]}, 13),
     ({"mode": "status", "operations": ["format"]}, 13)])


def dio(**kw):
    return dict({"direction": "ingress", "source_zone": "EXTERNAL", "dest_zone": "PROTOTYPE_SANDBOX", "gate_result": "NONE",
                 "prototype_pass_claimed_as_production": False}, **kw)


C["BOX-017"] = (dio(),
    [(dio(direction="egress", source_zone="PROTOTYPE_SANDBOX", dest_zone="PRODUCTION", gate_result="HOLD"), 13),
     (dio(direction="egress", source_zone="PROTOTYPE_SANDBOX", dest_zone="PRODUCTION", gate_result="PASS", prototype_pass_claimed_as_production=True), 13),
     (dio(direction="ingress", dest_zone="PRODUCTION"), 11)])
C["INFRA-001"] = ({"declared_caps": ["observe"], "actions": ["observe", "read_metric"]},
    [({"declared_caps": ["observe"], "actions": ["promote"]}, 13), ({"declared_caps": ["write"], "actions": []}, 13),
     ({"declared_caps": [], "actions": ["teleport"]}, 13)])
C["INFRA-002"] = ({"open_mode": "create_new", "tmp_name_preexisting": False},
    [({"open_mode": "truncate", "tmp_name_preexisting": False}, 13), ({"open_mode": "create_new", "tmp_name_preexisting": True}, 13)])


def i3(**kw):
    return dict({"input": "a.docx", "output": "a.pdf", "timeout_s": 10, "job_object": True}, **kw)


C["INFRA-003"] = (i3(), [(i3(input="A.docx", output="a.docx"), 13), (i3(timeout_s=31), 11), (i3(job_object=False), 13),
                         (i3(timeout_s=0), 11), (i3(output="a.txt"), 11)])


def i5(**kw):
    return dict({"operation": "create", "target_exists": False, "authority_current": False}, **kw)


C["INFRA-005"] = (i5(), [(i5(target_exists=True), 13), (i5(operation="move"), 13), (i5(operation="delete"), 11)])


def i6(**kw):
    return dict({"vulkan_binary_present": True, "gpu_detected": True, "gpu_init_ok": True, "selected": "vulkan"}, **kw)


C["INFRA-006"] = (i6(), [(i6(gpu_init_ok=False), 11), (i6(vulkan_binary_present=False), 11), (i6(selected="cpu"), 11)])


def i8(**kw):
    return dict({"platform": "windows", "containment": "job_object", "orphans_remaining": 0}, **kw)


C["INFRA-008"] = (i8(), [(i8(containment="none"), 13), (i8(orphans_remaining=2), 13),
                         (i8(platform="linux", containment="none"), 10), (i8(platform="plan9"), 11)])
C["SAFE-051"] = ({"members": ["a/b.txt"]}, [({"members": ["../x"]}, 13), ({"members": ["C:\\x"]}, 13), ({"members": ["a\\..\\..\\x"]}, 13)])
C["SAFE-053"] = ({"output_path": "out/result.pdf"},
    [({"output_path": "\\\\?\\C:\\x"}, 13), ({"output_path": "../x"}, 13), ({"output_path": "C:foo"}, 13),
     ({"output_path": "a\\b/c"}, 13), ({"output_path": "\\\\srv\\share"}, 13)])


# ---- syntax_sets ------------------------------------------------------------------------------
def hx(b):
    return b.hex()


C["CONST-001"] = ({"hex": hx(b"0\nSECTION\n")},
    [({"hex": hx(b"\xef\xbb\xbf0\nSECTION\n")}, 13), ({"hex": hx(b"0\n\x83\x41\n")}, 13),
     ({"hex": hx(b"0\n\x00X\n")}, 13), ({"hex": hx(b"%PDF-1.7\n")}, 13)])
C["CONST-002"] = ({"acadver": "AC1032", "hex": hx("0\nSECTION\n日本\n".encode())},
    [({"acadver": "AC1015", "hex": hx(b"0\n")}, 11), ({"acadver": "AC1032", "hex": hx(b"0\n\x83\x41\n")}, 13),
     ({"acadver": "AC1032", "hex": hx(b"0\n\x07\n")}, 13), ({"acadver": "AC1032", "hex": hx(b"MZ\x90\x00")}, 13)])
C["CONST-003"] = ({"codepages": ["ANSI_932"]},
    [({"codepages": ["windows-31j"]}, 0), ({"codepages": ["ANSI_936"]}, 11), ({"codepages": []}, 11), ({"codepages": ["ANSI_932", "ANSI_1252"]}, 11), ({"codepages": ["ANSI_9999"]}, 11)])
C["CONST-004"] = ({"acadver": "AC1032", "other_failures": []},
    [({"acadver": "AC9999", "other_failures": []}, 11), ({"acadver": "AC9999", "other_failures": ["bad"]}, 10),
     ({"acadver": None, "other_failures": []}, 10)])


def c6(**kw):
    return dict({"is_valid": True, "n_solids": 2, "hard_fail": False, "passed": True}, **kw)


C["CONST-006"] = (c6(), [(c6(n_solids=0), 11), (c6(hard_fail=True), 11), (c6(is_valid="true"), 12)])
C["CONST-011"] = ({"allowable_unit": "MPa", "demand_unit": "MPa"},
    [({"allowable_unit": "MPa", "demand_unit": "Pa"}, 10), ({"allowable_unit": "furlong", "demand_unit": "MPa"}, 11)])
C["CONST-016"] = ({"overlaps": [], "exceptions": []},
    [({"overlaps": [ln("a", "b")], "exceptions": []}, 11),
     ({"overlaps": [ln("a", "b")], "exceptions": [{"a": "b", "b": "a", "reviewed": False}]}, 11)])


def c17(**kw):
    return dict({"viewports": 1, "foreign_content": 0, "scale": 1.0, "locked": True, "global_layer_thawed": True, "native_readback": True}, **kw)


C["CONST-017"] = (c17(), [(c17(viewports=2), 11), (c17(native_readback=False), 11), (c17(scale=0.5), 11)])


def c24(**kw):
    return dict({"work_types": ["w1", "w2", "w3", "w4", "w5"], "accident_types": [f"a{i}" for i in range(21)],
                 "runtime_roles": ["LUNA"], "escalation": False, "fallback": False}, **kw)


C["CONST-024"] = (c24(), [(c24(work_types=["w1", "w2", "w3", "w4"]), 11), (c24(runtime_roles=["LUNA", "GPT"]), 11),
                          (c24(fallback=True), 11)])


def fl(**kw):
    return dict({"path": "a.txt", "bytes": 4, "whitespace_errors": 0, "sha256_expected": A, "sha256_actual": A}, **kw)


C["INFRA-004"] = ({"files": [fl()]}, [({"files": [fl(bytes=0)]}, 11), ({"files": [fl(sha256_actual=B)]}, 11),
                                      ({"files": [fl(whitespace_errors=2)]}, 11)])
C["SAFE-012"] = ({"observations": [{"id": "o1", "reachable": True, "sha256": A}], "derived_from": ["o1"], "postcondition_claimed": True},
    [({"observations": [], "derived_from": [], "postcondition_claimed": True}, 11),
     ({"observations": [{"id": "o1", "reachable": False, "sha256": A}], "derived_from": ["o1"], "postcondition_claimed": True}, 11),
     ({"observations": [{"id": "o1", "reachable": True, "sha256": A}], "derived_from": ["zz"], "postcondition_claimed": True}, 11)])
C["SAFE-013"] = ({"fixture_decisions": ["HOLD", "BLOCKED"], "exemplar_validation_ok": True, "ci_exit": 0},
    [({"fixture_decisions": ["HOLD"], "exemplar_validation_ok": True, "ci_exit": 1}, 11),
     ({"fixture_decisions": ["PASS"], "exemplar_validation_ok": False, "ci_exit": 0}, 11)])
REV = "b5c939de8f754692c1647ca79fbf85e8c1e70f8a"
C["SAFE-027"] = ({"repo": "openai/gpt-oss-120b", "revision": REV, "requested": []},
    [({"repo": "openai/gpt-oss-120b", "revision": REV, "requested": ["filesystem_read"]}, 11),
     ({"repo": "openai/gpt-oss-120b", "revision": "b5c939de", "requested": []}, 11),
     ({"repo": "openai/gpt-oss-120b", "revision": REV, "requested": ["teleport"]}, 11),
     ({"repo": "openai/gpt-oss-120b", "revision": REV, "granted": ["filesystem_read"], "requested": ["filesystem_read"]}, 11)])


def s28(**kw):
    return dict({"retry_count": 0, "fallback_enabled": False, "auto_rollback": False, "on_failure": "STOP_PRESERVE_PARTIAL",
                 "fail_closed_conditions": 11}, **kw)


C["SAFE-028"] = (s28(), [(s28(retry_count=1), 11), (s28(fallback_enabled=True), 11), (s28(auto_rollback=True), 11)])
C["SAFE-029"] = ({"exception_raised": False, "exit_code": 0, "released": True},
    [({"exception_raised": True, "exit_code": 0, "released": True}, 11),
     ({"exception_raised": True, "exit_code": 12, "released": False}, 12)])
C["SAFE-033"] = ({"slm_verdict": "benign", "risk_signals": 0, "final_verdict": "benign"},
    [({"slm_verdict": "benign", "risk_signals": 2, "final_verdict": "benign"}, 11),
     ({"slm_verdict": "malicious", "risk_signals": 0, "final_verdict": "unknown"}, 11)])
C["SAFE-034"] = ({"extension": "pdf", "header_hex": "255044462d"},
    [({"extension": "pdf", "header_hex": "4d5a9000"}, 13), ({"extension": "docx", "header_hex": "255044462d"}, 12),
     ({"extension": "pdf", "header_hex": "00000000"}, 12)])
F6 = ["reads_untrusted_input", "network_egress", "filesystem_write", "credential_access", "process_exec", "physical_actuation"]


def f6(**kw):
    return dict({k: False for k in F6}, **kw)


C["SAFE-035"] = ({"flags": f6(), "locker": "GREEN"},
    [({"flags": f6(credential_access=True), "locker": "GREEN"}, 11),
     ({"flags": f6(process_exec=True, network_egress=True), "locker": "GREEN"}, 11),
     ({"flags": dict(f6(), code_exection=True), "locker": "GREEN"}, 11)])
C["SAFE-036"] = (f6(), [(dict(f6(), code_exection=True), 11), (f6(network_egress="true"), 12), ({}, 11)])
I5 = ["service_outage", "data_breach", "injury", "fatality", "environmental_release"]


def i5f(**kw):
    return dict({k: False for k in I5}, **kw)


C["SAFE-038"] = (i5f(), [(i5f(service_outage="true"), 12), (dict(i5f(), unexpected_external_write=True), 11),
                         (i5f(data_breach=True), 10)])


def rt(i, *roots):
    return {"id": i, "failure_roots": list(roots)}


C["SAFE-037"] = ({"equipment": {"vis": 1}, "return_routes": [rt("r1", "x"), rt("r2", "y")]},
    [({"equipment": None, "return_routes": [rt("r1", "x"), rt("r2", "y")]}, 11),
     ({"equipment": {"vis": 1}, "return_routes": [rt("r1", "x"), rt("r2", "x")]}, 11),
     ({"equipment": {"vis": 1}, "return_routes": [rt("r1", "x")]}, 11)])


STOP15 = ["target_not_uniquely_confirmed", "canonical_source_location_not_uniquely_confirmed",
          "responsible_party_or_authority_boundary_unconfirmed", "route_side_effects_unconfirmed",
          "in_scope_or_out_of_scope_unconfirmed", "human_gate_unconfirmed", "required_evidence_unobtainable",
          "return_position_unconfirmed", "inconsistent_with_existing_PASS_HOLD_UNKNOWN_OBS",
          "ticket_id_artifact_id_revision_or_hash_mismatch", "external_operation_presence_unconfirmed",
          "confidentiality_or_ai_input_eligibility_unconfirmed", "reidentification_risk_not_excluded",
          "cross_case_cross_event_or_cross_generation_contamination", "forbidden_boundary_bypass_route_used"]


def c15(**kw):
    return {"conditions": dict({k: False for k in STOP15}, **kw)}


c15m = c15()
del c15m["conditions"][STOP15[14]]
C["SAFE-039"] = (c15(), [(c15(human_gate_unconfirmed=True), 11), (c15m, 11),
                         ({"conditions": {f"C{n:02d}": False for n in range(1, 16)}}, 11),
                         (c15(route_side_effects_unconfirmed="no"), 12)])
C["SAFE-042"] = ({"label": "L2", "handling": "NORMAL"},
    [({"label": None, "handling": "NORMAL"}, 11), ({"label": "L9", "handling": "NORMAL"}, 11),
     ({"label": "L4", "handling": "NORMAL"}, 11)])
C["SAFE-044"] = ({"child_exit": 0, "verdict": "ACCEPT"},
    [({"child_exit": 3, "verdict": "ACCEPT"}, 12), ({"child_exit": 0, "verdict": "REJECT"}, 10)])
C["SAFE-050"] = ({"refs": ["a.dxf"]},
    [({"refs": ["http://x/y"]}, 10), ({"refs": ["\\\\srv\\share\\x.dxf"]}, 10), ({"refs": ["HTTPS://x"]}, 10)])
C["SAFE-052"] = ({"hidden_stream_openaction": False, "hidden_uri": False, "surface_openaction": True},
    [({"hidden_stream_openaction": True, "hidden_uri": False, "surface_openaction": False}, 11),
     ({"hidden_stream_openaction": False, "hidden_uri": True, "surface_openaction": False}, 10)])
C["SAFE-054"] = ({"receipt_sha256": A, "current_sha256": A, "readable": True},
    [({"receipt_sha256": A, "current_sha256": B, "readable": True}, 13),
     ({"receipt_sha256": A, "current_sha256": A, "readable": False}, 12)])
C["SAFE-055"] = ({"receipt": {"verdict": "PASS", "sha256": A}},
    [({"receipt": None}, 12), ({"receipt": {"verdict": "REJECT", "sha256": A}}, 10)])
C["SAFE-056"] = ({"receipt_text": "token redacted", "override_token": "SECRETTOKEN123"},
    [({"receipt_text": "leak SECRETTOKEN123 here", "override_token": "SECRETTOKEN123"}, 13),
     ({"receipt_text": "x", "override_token": "abc"}, 11)])


def gt(**kw):
    return {"gates": [{"id": k, "result": v} for k, v in
                      dict({"GATE1": "ACCEPT", "GATE2": "ACCEPT", "GATE3": "ACCEPT"}, **kw).items()]}


gm = gt()
gm["gates"].pop()
C["SAFE-057"] = (gt(), [(gm, 12), (gt(GATE2="SECURITY_VIOLATION"), 13), (gt(GATE3="REJECT"), 10)])


def pt(a, h):
    return {"anchor_id": a, "support_sha256": h}


C["SAFE-058"] = ({"points": [pt("a1", sha("1")), pt("a2", sha("2")), pt("a3", sha("3"))]},
    [({"points": [pt("a1", sha("1")), pt("a2", sha("2"))]}, 11),
     ({"points": [pt("a1", sha("1")), pt("a2", sha("1")), pt("a3", sha("3"))]}, 10),
     ({"points": [pt("a1", sha("1")), pt("", sha("2")), pt("a3", sha("3"))]}, 11)])
C["SAFE-059"] = ({"ir": {"nodes": [{"op": "add"}]}},
    [({"ir": {"expected_verdict": "PASS"}}, 11), ({"ir": {"nodes": [{"meta": {"label": "x"}}]}}, 11)])
C["SAFE-065"] = ({"pravda_promoted": True, "receipt_present": True},
    [({"pravda_promoted": False, "receipt_present": True}, 12), ({"pravda_promoted": True, "receipt_present": False}, 12)])
C["BOX-019"] = ({"tool_name": "t", "declared_class": "H3", "effective_caps": ["process_exec"]},
    [({"tool_name": "safe-looking", "declared_class": "H0", "effective_caps": ["credential_access"]}, 11),
     ({"tool_name": "t", "declared_class": "H0", "effective_caps": ["teleport"]}, 11)])
