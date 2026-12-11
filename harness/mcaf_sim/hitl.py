"""MCAF v0.2 s3.9 sign-off verifier: CASE_DECISION, TWO_PERSON and SOLO_TWO_STEP. HMAC-SHA256, host-held keys, host clock only.

Hardening (red-team DEF-05, DEF-07): every MAC part is length-prefixed, so no field can borrow bytes from its neighbour;
every binding field is validated before any MAC is computed; approver ids are ASCII-folded before the distinctness check."""
import hashlib, hmac, re

KEY_ID = re.compile(r"^[A-Za-z0-9_.-]{1,32}$")
TOKEN = re.compile(r"^([A-Za-z0-9_.-]{1,32})\|(CASE_DECISION|IRREVERSIBLE_OPERATION)\|(\d{1,12})\|(\d{1,12})\|([0-9a-f]{64})\Z", re.A)
HEX64 = re.compile(r"^[0-9a-f]{64}\Z", re.A)
NONCE16 = re.compile(r"^[0-9a-f]{16}\Z", re.A)
BAD_CHARS = re.compile(r"[\x00-\x1f\x7f|]")          # includes \n, \r, NUL and the wire delimiter '|'
SCOPES = ("IRREVERSIBLE_OPERATION", "CASE_DECISION")
MAX_FIELD = 256
_MINT = object()


def _lp(parts):
    """Length-prefixed, unambiguous encoding of a list of strings (length is in UTF-8 bytes)."""
    return "".join("%d:%s" % (len(p.encode("utf-8")), p) for p in parts)


def _mac(key, parts):
    return hmac.new(key, _lp(parts).encode("utf-8"), hashlib.sha256).hexdigest()


def mint(keys, key_id, scope, issued, expires, bound):
    """bound: list of strings the signature covers (task, seq, diff, ...). Minting is permissive on purpose;
    verification is where smuggled characters are refused."""
    mac = _mac(keys[key_id], ["YRTOK-V2", scope, key_id, str(issued), str(expires)] + [str(b) for b in bound])
    return "%s|%s|%d|%d|%s" % (key_id, scope, issued, expires, mac)


def _text_ok(s):
    return isinstance(s, str) and 0 < len(s) <= MAX_FIELD and not BAD_CHARS.search(s)


def _seq_ok(n):
    return type(n) is int and 0 <= n <= 10 ** 12


def _hex_ok(s):
    return isinstance(s, str) and HEX64.match(s) is not None


def _approver(s):
    """-> normalised approver id or None. Approver ids are ASCII identifiers (no Unicode-normalisation ambiguity, no look-alikes):
    space-padding is stripped and case is folded, so 'alice', 'alice ' and 'ALICE' are one person; any non-ASCII or control character is invalid."""
    if not isinstance(s, str) or not s.isascii() or BAD_CHARS.search(s):
        return None
    n = s.strip(" ").lower()
    return n if 0 < len(n) <= 64 else None


class Approval:
    """Proof that a Verifier accepted a sign-off bound to (task, seq, to_sha256). Only Verifier can create one."""
    __slots__ = ("scope", "mode", "task", "seq", "to_sha256")

    def __init__(self, token, scope, mode, task, seq, to_sha256):
        if token is not _MINT:
            raise TypeError("Approval is issued by hitl.Verifier only")
        object.__setattr__(self, "scope", scope)
        object.__setattr__(self, "mode", mode)
        object.__setattr__(self, "task", task)
        object.__setattr__(self, "seq", seq)
        object.__setattr__(self, "to_sha256", to_sha256)

    def __setattr__(self, k, v):
        raise AttributeError("Approval is immutable")

    def binds(self, task, seq, to_sha256):
        return (self.task, self.seq, self.to_sha256) == (task, seq, to_sha256)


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
        want = _mac(self.keys[key_id], ["YRTOK-V2", scope, key_id, str(issued), str(expires)] + list(bound))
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
        if not (_text_ok(task) and _seq_ok(seq) and _hex_ok(to_sha256)):
            return "HOLD", "BINDING_INVALID"
        ok, why, f = self.check(token, "CASE_DECISION", [task, str(seq), to_sha256])
        if ok:
            self.used.add(f["mac"])
        return ("APPROVED", why) if ok else ("HOLD", why)

    def approve_case(self, token, task, seq, to_sha256):
        v, _ = self.case_decision(token, task, seq, to_sha256)
        return Approval(_MINT, "CASE_DECISION", "CASE_DECISION", task, seq, to_sha256) if v == "APPROVED" else None

    # ---- TWO_PERSON: two distinct key_ids AND two distinct approvers ----
    def two_person(self, tok_a, approver_a, tok_b, approver_b, task, seq, diff):
        if not (_text_ok(task) and _seq_ok(seq) and _hex_ok(diff)):
            return "HOLD", "BINDING_INVALID"
        na, nb = _approver(approver_a), _approver(approver_b)
        if na is None or nb is None:
            return "HOLD", "APPROVER_INVALID"
        if na == nb:
            return "HOLD", "TWO_PERSON_NOT_DISTINCT"
        b = [task, str(seq), diff]
        oka, wa, fa = self.check(tok_a, "IRREVERSIBLE_OPERATION", b)
        okb, wb, fb = self.check(tok_b, "IRREVERSIBLE_OPERATION", b)
        if not (oka and okb):
            return "HOLD", wa if not oka else wb
        if fa["key_id"] == fb["key_id"] or fa["mac"] == fb["mac"]:
            return "HOLD", "TWO_PERSON_NOT_DISTINCT"
        self.used.update({fa["mac"], fb["mac"]})
        return "APPROVED", "OK"

    def approve_two_person(self, tok_a, approver_a, tok_b, approver_b, task, seq, diff):
        v, _ = self.two_person(tok_a, approver_a, tok_b, approver_b, task, seq, diff)
        return Approval(_MINT, "IRREVERSIBLE_OPERATION", "TWO_PERSON", task, seq, diff) if v == "APPROVED" else None

    # ---- SOLO_TWO_STEP ----
    def solo_step1(self, token, task, seq, diff, cost_summary):
        if not (_text_ok(task) and _seq_ok(seq) and _hex_ok(diff) and _text_ok(cost_summary)):
            return "HOLD", "BINDING_INVALID", None
        ok, why, f = self.check(token, "IRREVERSIBLE_OPERATION", [task, str(seq), diff, cost_summary])
        if not ok:
            return "HOLD", why, None
        self.used.add(f["mac"])
        digest = hashlib.sha256(token.encode()).hexdigest()
        nonce = hmac.new(self.nsecret, _lp(["NONCE", task, str(seq), diff, digest]).encode("utf-8"), hashlib.sha256).hexdigest()[:16]
        self.step1[(task, seq, diff)] = {"key_id": f["key_id"], "t": self.now(), "digest": digest, "nonce": nonce}
        return "STEP1_OK", "OK", nonce            # nonce is revealed only now

    def solo_step2(self, token, task, seq, diff, nonce_used):
        if not (_text_ok(task) and _seq_ok(seq) and _hex_ok(diff) and isinstance(nonce_used, str) and NONCE16.match(nonce_used)):
            return "HOLD", "BINDING_INVALID"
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
            return "HOLD", "HOLD_SOLO_TOO_EARLY"       # not consumed: the token stays usable after the delay
        self.used.add(f["mac"])
        return "APPROVED", "OK"

    def approve_solo(self, token, task, seq, diff, nonce_used):
        v, _ = self.solo_step2(token, task, seq, diff, nonce_used)
        return Approval(_MINT, "IRREVERSIBLE_OPERATION", "SOLO_TWO_STEP", task, seq, diff) if v == "APPROVED" else None
