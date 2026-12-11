"""MCAF v0.2 s3.9 sign-off verifier: CASE_DECISION, TWO_PERSON and SOLO_TWO_STEP. HMAC-SHA256, host-held keys, host clock only."""
import hashlib, hmac, re

KEY_ID = re.compile(r"^[A-Za-z0-9_.-]{1,32}$")
TOKEN = re.compile(r"^([A-Za-z0-9_.-]{1,32})\|(CASE_DECISION|IRREVERSIBLE_OPERATION)\|(\d{1,12})\|(\d{1,12})\|([0-9a-f]{64})$")
SCOPES = ("IRREVERSIBLE_OPERATION", "CASE_DECISION")


def _mac(key, parts):
    return hmac.new(key, "\n".join(parts).encode("utf-8"), hashlib.sha256).hexdigest()


def mint(keys, key_id, scope, issued, expires, bound):
    """bound: list of strings the signature covers (task, seq, diff, ...)."""
    mac = _mac(keys[key_id], ["YRTOK-V1", scope, key_id, str(issued), str(expires)] + list(bound))
    return "%s|%s|%d|%d|%s" % (key_id, scope, issued, expires, mac)


class Verifier:
    """keys: {key_id: bytes}, every key >= 16 bytes. now(): host clock. Tokens are single-use."""

    def __init__(self, keys, now, min_delay_s=30, host_secret=b"host-nonce-secret-0123456789abcdef"):
        if any(len(k) < 16 for k in keys.values()):
            raise ValueError("key too short")
        self.keys, self.now, self.min_delay, self.nsecret = dict(keys), now, min_delay_s, host_secret
        self.used, self.step1 = set(), {}

    def check(self, token, want_scope, bound):
        """-> (ok, reason, fields). Strict parse, constant-time MAC compare, host-clock expiry, single use."""
        if not isinstance(token, str) or not TOKEN.match(token) or token != token.strip():
            return False, "TOKEN_MALFORMED", None
        key_id, scope, issued, expires, mac = TOKEN.match(token).groups()
        issued, expires = int(issued), int(expires)
        if scope != want_scope:
            return False, "SCOPE_MISMATCH", None
        if key_id not in self.keys:
            return False, "UNKNOWN_KEY_ID", None
        want = _mac(self.keys[key_id], ["YRTOK-V1", scope, key_id, str(issued), str(expires)] + list(bound))
        if not hmac.compare_digest(want, mac):
            return False, "MAC_MISMATCH", None
        t = self.now()
        if issued > t:
            return False, "TOKEN_FROM_FUTURE", None       # clock skew: only the host clock decides
        if expires <= t or expires <= issued:
            return False, "TOKEN_EXPIRED", None
        if mac in self.used:
            return False, "TOKEN_REPLAY", None
        return True, "OK", {"key_id": key_id, "issued": issued, "expires": expires, "mac": mac}

    # ---- CASE_DECISION (single approver) ----
    def case_decision(self, token, task, seq, to_sha256):
        ok, why, f = self.check(token, "CASE_DECISION", [task, str(seq), to_sha256])
        if ok:
            self.used.add(f["mac"])
        return ("APPROVED", why) if ok else ("HOLD", why)

    # ---- TWO_PERSON: two distinct key_ids AND two distinct approvers ----
    def two_person(self, tok_a, approver_a, tok_b, approver_b, task, seq, diff):
        b = [task, str(seq), diff]
        oka, wa, fa = self.check(tok_a, "IRREVERSIBLE_OPERATION", b)
        okb, wb, fb = self.check(tok_b, "IRREVERSIBLE_OPERATION", b)
        if not (oka and okb):
            return "HOLD", wa if not oka else wb
        if fa["key_id"] == fb["key_id"] or approver_a == approver_b:
            return "HOLD", "TWO_PERSON_NOT_DISTINCT"
        self.used.update({fa["mac"], fb["mac"]})
        return "APPROVED", "OK"

    # ---- SOLO_TWO_STEP ----
    def solo_step1(self, token, task, seq, diff, cost_summary):
        ok, why, f = self.check(token, "IRREVERSIBLE_OPERATION", [task, str(seq), diff, cost_summary])
        if not ok:
            return "HOLD", why, None
        self.used.add(f["mac"])
        digest = hashlib.sha256(token.encode()).hexdigest()
        nonce = hmac.new(self.nsecret, ("NONCE|%s|%s|%s|%s" % (task, seq, diff, digest)).encode(), hashlib.sha256).hexdigest()[:16]
        self.step1[(task, seq, diff)] = {"key_id": f["key_id"], "t": self.now(), "digest": digest, "nonce": nonce}
        return "STEP1_OK", "OK", nonce            # nonce is revealed only now

    def solo_step2(self, token, task, seq, diff, nonce_used):
        s1 = self.step1.get((task, seq, diff))
        if s1 is None:
            return "HOLD", "SOLO_TWO_STEP_DENIED"      # no step 1 for exactly this (task, seq, diff)
        m = TOKEN.match(token) if isinstance(token, str) else None
        if m and m.group(1) == s1["key_id"]:
            return "HOLD", "SOLO_KEY_REUSE"
        ok, why, f = self.check(token, "IRREVERSIBLE_OPERATION", [task, str(seq), diff, s1["digest"], nonce_used])
        if not ok:
            return "HOLD", "SOLO_TWO_STEP_DENIED" if why != "TOKEN_REPLAY" else "TOKEN_REPLAY"
        if f["key_id"] == s1["key_id"]:
            return "HOLD", "SOLO_KEY_REUSE"
        if not hmac.compare_digest(nonce_used, s1["nonce"]):
            return "HOLD", "SOLO_TWO_STEP_DENIED"
        if self.now() - s1["t"] < self.min_delay:
            return "HOLD", "SOLO_TWO_STEP_DENIED"      # not consumed: the token stays usable after the delay
        self.used.add(f["mac"])
        return "APPROVED", "OK"
