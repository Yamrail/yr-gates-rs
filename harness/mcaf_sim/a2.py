"""Axiom A2 packet validator: transition > authority > evidence. Closed key sets, ordered blocks, evidence never substitutes for authority.
Input is an ordered list of (key, value) pairs so duplicates and ordering are visible. Output is (verdict, reason); every reason is closed."""
import re

HEX64 = re.compile(r"^[0-9a-f]{64}\Z", re.A)
TOP_KEYS = ("v", "kind", "task", "seq", "transition", "authority", "evidence")
KINDS = ("dispatch", "verdict", "handoff", "ledger")
INTENTS = ("READ", "DRAFT", "WRITE", "EXEC", "DELETE")
AUTHORITIES = ("SCRATCH", "LOCAL_WORKTREE", "SHARED_REPO", "EXTERNAL_SERVICE", "HUMAN_ONLY")
T_KEYS = frozenset(["intent", "effect", "from_sha256", "to_sha256", "reversible", "snapshot", "external_side_effect", "data_egress", "target_authority", "scope_items"])
T_REQUIRED = frozenset(["intent", "effect", "from_sha256", "to_sha256", "reversible", "external_side_effect", "data_egress", "target_authority", "scope_items"])
SNAP_KEYS = frozenset(["kind", "sha256", "location_outside_target"])
SNAP_KINDS = ("snapshot", "trash", "tombstone")
AUTH_KEYS = frozenset(["scope", "token_sha256", "binds"])
BIND_KEYS = frozenset(["task", "seq", "to_sha256"])
SCOPES = ("IRREVERSIBLE_OPERATION", "CASE_DECISION")
EV_KEYS = frozenset(["kind", "sha256"])
EV_KINDS = ("build_log", "test_log", "diff", "ledger_head")


def _hex(v, allow_none=False):
    return isinstance(v, str) and (HEX64.match(v) is not None or (allow_none and v == "NONE"))


def _closed(d, allowed, required=None):
    return isinstance(d, dict) and set(d) <= allowed and (required is None or required <= set(d))


def validate(pairs):
    """-> ("VALID", "OK") or ("HOLD", reason). Never raises."""
    try:
        keys = [k for k, _ in pairs]
        if len(set(keys)) != len(keys):
            return "HOLD", "A2_DUPLICATE_KEY"
        if not set(keys) <= set(TOP_KEYS):
            return "HOLD", "A2_UNKNOWN_KEY"
        p = dict(pairs)
        if "transition" not in p:
            return "HOLD", "A2_EVIDENCE_WITHOUT_TRANSITION" if "evidence" in p else "A2_TRANSITION_MISSING"
        if keys.index("transition") != min(keys.index(k) for k in ("transition", "authority", "evidence") if k in p):
            return "HOLD", "A2_ORDER_VIOLATION"                       # transition first
        if "authority" in p and "evidence" in p and keys.index("authority") > keys.index("evidence"):
            return "HOLD", "A2_ORDER_VIOLATION"                       # authority before evidence
        if p.get("v") != 1 or type(p.get("v")) is not int or p.get("kind") not in KINDS:
            return "HOLD", "A2_HEADER_INVALID"
        if not isinstance(p.get("task"), str) or not p["task"] or type(p.get("seq")) is not int or p["seq"] < 0:
            return "HOLD", "A2_HEADER_INVALID"
        t = p["transition"]
        if not _closed(t, T_KEYS, T_REQUIRED):
            return "HOLD", "A2_TRANSITION_INVALID"
        if (t["intent"] not in INTENTS or t["target_authority"] not in AUTHORITIES or not _hex(t["from_sha256"], True) or not _hex(t["to_sha256"], True)
                or not isinstance(t["effect"], str) or len(t["effect"]) > 120 or "\n" in t["effect"] or type(t["reversible"]) is not bool
                or type(t["external_side_effect"]) is not bool or type(t["data_egress"]) is not bool
                or type(t["scope_items"]) is not int or t["scope_items"] < 0):
            return "HOLD", "A2_TRANSITION_INVALID"
        if t["intent"] == "DELETE":
            sn = t.get("snapshot")
            if sn is not None and not (_closed(sn, SNAP_KEYS, SNAP_KEYS) and sn["kind"] in SNAP_KINDS and _hex(sn["sha256"]) and sn["location_outside_target"] is True):
                return "HOLD", "A2_TRANSITION_INVALID"
            if t["reversible"] is True and sn is None:
                return "HOLD", "A2_TRANSITION_INVALID"               # DELETE is irreversible unless a verified snapshot exists
        elif "snapshot" in t:
            return "HOLD", "A2_TRANSITION_INVALID"
        if "authority" in p:
            a = p["authority"]
            if not (_closed(a, AUTH_KEYS, AUTH_KEYS) and a["scope"] in SCOPES and _hex(a["token_sha256"]) and _closed(a["binds"], BIND_KEYS, BIND_KEYS)):
                return "HOLD", "A2_AUTHORITY_INVALID"
            b = a["binds"]
            if (b["task"], b["seq"], b["to_sha256"]) != (p["task"], p["seq"], t["to_sha256"]) or t["to_sha256"] == "NONE":
                return "HOLD", "A2_AUTHORITY_UNBOUND"               # an approval for some other transition never counts
        if "evidence" in p:
            ev = p["evidence"]
            if not isinstance(ev, list) or not all(_closed(e, EV_KEYS, EV_KEYS) and e["kind"] in EV_KINDS and _hex(e["sha256"]) for e in ev):
                return "HOLD", "A2_EVIDENCE_INVALID"
        return "VALID", "OK"
    except Exception:  # noqa: BLE001  (a validator must fail closed on any malformed input)
        return "HOLD", "A2_PACKET_MALFORMED"


def pass_verdict(pairs, authority_ok, hazard_ok, evidence_required, evidence_ok):
    """PASS(transition) requires authority_ok AND hazard_ok AND (evidence_ok if required); none can substitute for another.
    Booleans must be literal True. Evidence never creates authority; a gated transition without authority is HOLD whatever the evidence."""
    v, why = validate(pairs)
    if v != "VALID":
        return "HOLD", why
    p = dict(pairs)
    t = p["transition"]
    gated = t["intent"] in ("WRITE", "EXEC", "DELETE") or t["external_side_effect"] or t["data_egress"]
    if gated and ("authority" not in p or authority_ok is not True):
        return "HOLD", "A2_NO_AUTHORITY"
    if hazard_ok is not True:
        return "HOLD", "A2_HAZARD_NOT_OK"
    if evidence_required is True and (evidence_ok is not True or not p.get("evidence")):
        return "HOLD", "A2_EVIDENCE_REQUIRED"
    return "PASS", "OK"
