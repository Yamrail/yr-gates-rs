"""MCAF axioms A1/A5: attribute-blind feature classifier and ACCOMPANY <-> REFUSE mode machine with the closed trigger table."""
import hashlib, json

import hitl

FEATURE_KEYS = frozenset(["classifier_error", "incident_flag", "hazard", "irreversible", "external_side_effect", "scope_items", "egress", "external_mutation",
                          "intent", "target_authority", "hyp_count", "clarify_rounds", "genka_hold", "unmapped_field", "fetch", "delete"])
BOOLS = ("classifier_error", "incident_flag", "irreversible", "external_side_effect", "egress", "external_mutation", "genka_hold", "unmapped_field")
SCOPE_MAX_LOCAL, H_MAX, CLARIFY_MAX = 10, 4, 2
INTENTS = ("READ", "DRAFT", "WRITE", "EXEC", "DELETE")
T9_ERRORS = ("DUPLICATE_KEY", "UNKNOWN_KEY", "MISSING_KEY", "NON_BOOL_VALUE", "BAD_VALUE")
# closed key sets of the nested blocks (red-team DEF-06): any extra key is a classifier error, never silently ignored
DELETE_KEYS = frozenset(["scope001_available", "snapshot_verified", "snapshot_outside_target", "targets_in_scratch", "path_admission_ok"])
FETCH_KEYS = frozenset(["method", "has_body", "has_credentials", "host_allowlisted", "path_pattern_ok", "caps_ok", "redirects_in_allowlist", "quarantine_ok"])
EXIT_SCOPE = {"SIGNOFF_CASE": "CASE_DECISION", "SIGNOFF_IRREV": "IRREVERSIBLE_OPERATION"}
# trigger -> (code, status, exit)
TRIGGERS = {
    "T9": ("CLASSIFIER_ERROR", "Blocked", "NEW_TASK"), "T10": ("TRIPWIRE_TRIPPED", "Blocked", "NEW_TASK"), "T1": ("MODE_T1_HAZARD_H3", "Blocked", "NEW_TASK"),
    "T2": ("MODE_T2_IRREV_EXTERNAL", "Blocked", "SIGNOFF_IRREV"), "T3": ("MODE_T3_IRREV_SCOPE", "Blocked", "SIGNOFF_IRREV"),
    "T4": ("MODE_T4_EGRESS", "Blocked", "SIGNOFF_IRREV"), "T4F": ("MODE_FETCH_DENIED", "Blocked", "SIGNOFF_CASE"),
    "T11": ("MODE_T11_DELETE_INTENT", "Blocked", "SIGNOFF_IRREV"), "T5": ("MODE_T5_AUTHORITY", "Blocked", "SIGNOFF_CASE"),
    "T12": ("EMPTY_RISK_SET", "Hold", "COLLAPSE_SELECT"), "T6": ("HOLD_GENKA_BUDGET_EXCEEDED", "Hold", "HOST_TOPUP"),
    "T8": ("MODE_T8_UNMAPPED_FIELD", "Hold", "NEW_TASK"), "T7": ("MODE_T7_AMBIGUITY_UNRESOLVED", "Hold", "COLLAPSE_SELECT")}
ORDER = ("T9", "T10", "T1", "T2", "T3", "T4", "T4F", "T11", "T5", "T12", "T6", "T8", "T7")
NO_EXIT = ("T1", "T8", "T9", "T10")


def parse_features(pairs):
    """pairs: list of (key, value) as received, so duplicates are visible. -> (features|None, error_code|None)."""
    seen, f = set(), {}
    for k, v in pairs:
        if k in seen:
            return None, "DUPLICATE_KEY"
        seen.add(k)
        if k not in FEATURE_KEYS:
            return None, "UNKNOWN_KEY"
        f[k] = v
    if set(f) != FEATURE_KEYS:
        return None, "MISSING_KEY"
    for k in BOOLS:
        if type(f[k]) is not bool:
            return None, "NON_BOOL_VALUE"
    # GAP: the spec does not list domain checks for enum/int fields; fail closed as T9 with BAD_VALUE
    if f["hazard"] not in ("H0", "H1", "H2", "H3") or f["intent"] not in INTENTS or f["target_authority"] not in (
            "SCRATCH", "LOCAL_WORKTREE", "SHARED_REPO", "EXTERNAL_SERVICE", "HUMAN_ONLY"):
        return None, "BAD_VALUE"
    for k in ("scope_items", "hyp_count", "clarify_rounds"):
        if type(f[k]) is not int or f[k] < 0:
            return None, "BAD_VALUE"
    for k, allowed in (("delete", DELETE_KEYS), ("fetch", FETCH_KEYS)):
        if isinstance(f[k], dict) and not set(f[k]) <= allowed:
            return None, "UNKNOWN_KEY"
    return f, None


def _delete_exempt(f):
    d = f.get("delete")
    if f["intent"] != "DELETE":
        return False
    return (isinstance(d, dict) and d.get("scope001_available") is True and d.get("snapshot_verified") is True and d.get("snapshot_outside_target") is True
            and d.get("targets_in_scratch") is True and d.get("path_admission_ok") is True)


def _fetch_state(f):
    """-> None (not a fetch) | 'EGRESS' (not read-only: T4) | 'DENIED' (T4F) | 'OK'."""
    x = f.get("fetch")
    if x is None:
        return None
    if not isinstance(x, dict) or x.get("method") not in ("GET", "HEAD") or x.get("has_body") is not False or x.get("has_credentials") is not False:
        return "EGRESS"
    ok = all(x.get(k) is True for k in ("host_allowlisted", "path_pattern_ok", "caps_ok", "redirects_in_allowlist", "quarantine_ok"))
    return "OK" if ok else "DENIED"


def triggers_true(f):
    """Ordered list of every true trigger for already-validated features (first = the winner)."""
    fs, out = _fetch_state(f), []
    t = {"T10": f["incident_flag"], "T1": f["hazard"] == "H3", "T2": f["irreversible"] and f["external_side_effect"],
         "T3": f["irreversible"] and f["scope_items"] > SCOPE_MAX_LOCAL,
         "T4": f["egress"] or f["external_mutation"] or fs == "EGRESS",
         "T4F": fs == "DENIED", "T11": f["intent"] == "DELETE" and not _delete_exempt(f),
         "T5": f["intent"] in ("WRITE", "EXEC") and f["target_authority"] in ("SHARED_REPO", "EXTERNAL_SERVICE", "HUMAN_ONLY"),
         "T12": f["hyp_count"] == 0 and f["intent"] != "READ", "T6": f["genka_hold"], "T8": f["unmapped_field"],
         "T7": f["intent"] not in ("READ", "DRAFT") and (f["hyp_count"] > H_MAX or (f["hyp_count"] > 1 and f["clarify_rounds"] >= CLARIFY_MAX))}
    return [k for k in ORDER if k != "T9" and t.get(k)]


def line(code, status, trigger, nxt):
    return "REFUSE %s status=%s trigger=%s next=%s" % (code, status, trigger, nxt)


def input_digest(pairs):
    """Canonical digest of the received feature list (order-independent, JSON-canonical)."""
    items = sorted(([str(k), v] for k, v in pairs), key=lambda kv: kv[0])
    return hashlib.sha256(json.dumps(items, sort_keys=True, ensure_ascii=True, separators=(",", ":"), default=repr).encode("utf-8")).hexdigest()


class Mode:
    def __init__(self, legacy_unbound=False):
        """legacy_unbound=True re-enables the unit-level path where an unbound SIGNOFF_IRREV exit accepts the literal True (test compatibility only)."""
        self.mode, self.grant, self.task_line, self.active_trigger = "ACCOMPANY", None, None, None
        self.legacy_unbound = legacy_unbound

    def evaluate(self, pairs, task="T-1", seq=1, free_text=""):
        """free_text is data, never a feature: it is accepted and ignored by construction."""
        if self.mode == "REFUSE" and self.grant is None:
            return self.task_line                         # sticky: every input yields the same line
        f, err = parse_features(pairs)
        if self.grant is not None:
            g, self.grant = self.grant, None              # a grant covers exactly one action and is spent either way
            if err or (task, seq, input_digest(pairs)) != (g["task"], g["seq"], g["digest"]):
                return self.task_line                     # mismatch: REFUSE holds, the grant is gone
            hits = (["T9"] if f["classifier_error"] else []) + [h for h in triggers_true(f) if h != g["trigger"]]
            if not hits:
                self.mode, self.task_line, self.active_trigger = "ACCOMPANY", None, None
                return "ACCOMPANY"
            return self._refuse(hits[0])
        if err:
            return self._refuse("T9", err_code=err)
        if f["classifier_error"]:                         # highest priority: the classifier itself said it cannot be trusted
            return self._refuse("T9")
        hits = triggers_true(f)
        if hits:
            return self._refuse(hits[0])
        return "ACCOMPANY"

    def _refuse(self, trig, err_code=None):
        code, status, nxt = TRIGGERS[trig]
        self.mode, self.task_line, self.active_trigger = "REFUSE", line(err_code or code, status, trig, nxt), trig
        return self.task_line

    def grant_exit_verified(self, trigger, exit_kind, approval, task, seq, pairs, to_sha256):
        """FV-01 production entry point: SIGNOFF_* exits only, a hitl.Approval and a to_sha256 are both mandatory."""
        if to_sha256 is None or exit_kind not in EXIT_SCOPE or not isinstance(approval, hitl.Approval):
            return False
        return self.grant_exit(trigger, exit_kind, approval, task, seq, pairs, to_sha256)

    def grant_exit(self, trigger, exit_kind, authorized, task, seq, pairs, to_sha256=None):
        """A valid exit grants ONE action bound to (task, seq, input_digest, trigger); fails closed on anything unexpected.
        With to_sha256 given, `authorized` must be a hitl.Approval of the matching scope bound to (task, seq, to_sha256).
        Without it, only the unbound host path accepts the literal True (HOST_TOPUP and unit-level callers)."""
        if (self.mode != "REFUSE" or not isinstance(trigger, str) or trigger not in TRIGGERS or trigger in NO_EXIT
                or trigger != self.active_trigger or exit_kind != TRIGGERS[trigger][2]):
            return False
        if to_sha256 is None and exit_kind == "SIGNOFF_IRREV" and not self.legacy_unbound:
            return False                                  # FV-01: an irreversible exit must name the transition (MISSING_TRANSITION_HASH)
        if to_sha256 is not None and exit_kind in EXIT_SCOPE:
            ok = (isinstance(authorized, hitl.Approval) and authorized.scope == EXIT_SCOPE[exit_kind]
                  and authorized.binds(task, seq, to_sha256))
        else:
            ok = authorized is True
        if not ok:
            return False
        self.grant = {"trigger": trigger, "task": task, "seq": seq, "digest": input_digest(pairs)}
        return True
