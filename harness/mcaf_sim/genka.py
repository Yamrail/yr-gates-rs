"""MCAF v0.2 s3.7 GENKA: deterministic integer cost gate. Emulates u64/u128 with explicit range checks (Python ints are unbounded)."""
import hashlib, json

U64 = (1 << 64) - 1
BUDGET, PROMO, UNPINNED, ARITH = ("HOLD_GENKA_BUDGET_EXCEEDED", "HOLD_GENKA_PROMOTION_DENIED", "HOLD_GENKA_RATE_UNPINNED", "HOLD_GENKA_ARITHMETIC_ERROR")
CONTEXT, OVERRUN = "HOLD_GENKA_CONTEXT_LIMIT", "HOLD_GENKA_SETTLEMENT_OVERRUN"


class GenkaArith(Exception):
    pass


def u64(x):
    if type(x) is not int or x < 0 or x > U64:       # bool, float, str, negative, > u64::MAX all rejected
        raise GenkaArith("not u64")
    return x


def cost_micro_usd(tokens, rate_per_mtok):
    t, r = u64(tokens), u64(rate_per_mtok)
    v = (t * r + 999_999) // 1_000_000               # u128 intermediate: (2^64-1)^2 < 2^128, so the product itself cannot overflow
    return u64(v)                                    # but the u64 result can


def table_sha256(per_model):
    return hashlib.sha256(json.dumps(per_model, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


class Genka:
    def __init__(self, per_model, pinned_sha256, safety_floor):
        self.per_model, self.pinned, self.floor = per_model, pinned_sha256, safety_floor

    def worst_case(self, model_id, prompt_bytes, max_tokens):
        """-> (ok, hold_code|None, worst_case_micro_usd|None). Never raises."""
        try:
            if table_sha256(self.per_model) != self.pinned or model_id not in self.per_model:
                return False, UNPINNED, None
            m = self.per_model[model_id]
            pb, mt = u64(prompt_bytes), u64(max_tokens)
            if pb < 1:                               # spec gap: zero-length request has no defined bound; fail closed
                raise GenkaArith("empty request")
            if mt > u64(m["max_tokens_cap"]) or pb + mt > u64(m["ctx_tokens"]):
                return False, CONTEXT, None          # max_tokens above cap, or prompt does not fit the context window
            wc = u64(cost_micro_usd(pb, m["in_micro_usd_per_mtok"]) + cost_micro_usd(mt, m["out_micro_usd_per_mtok"]))
            return True, None, wc
        except (GenkaArith, KeyError, TypeError):
            return False, ARITH, None

    def precheck(self, host, model_id, prompt_bytes, max_tokens):
        ok, code, wc = self.worst_case(model_id, prompt_bytes, max_tokens)
        if not ok:
            return False, code, None
        try:
            task_rem, fleet_rem, floor = u64(host["task_remaining"]), u64(host["fleet_remaining"]), u64(self.floor)
            need = u64(wc + floor)                        # checked_add: overflow -> ARITH
            if task_rem < wc or fleet_rem < need:         # compared without unsigned underflow
                return False, BUDGET, wc
        except (GenkaArith, KeyError, TypeError):
            return False, ARITH, None
        return True, None, wc

    def settle(self, reserved, usage, model_id):
        """-> (actual, flags). Missing/non-integer usage settles at the reserve (fail closed); usage above the reserve is a fault."""
        flags = []
        if type(reserved) is not int or reserved < 0 or reserved > U64:     # FALS-03: a reserve that is not a u64 integer (str, None, list, float/NaN, bool, negative) fails closed
            try:
                m = self.per_model[model_id]
                u = usage
                actual = u64(cost_micro_usd(u["prompt_tokens"], m["in_micro_usd_per_mtok"]) + cost_micro_usd(u["completion_tokens"], m["out_micro_usd_per_mtok"]))
                if type(u["prompt_tokens"]) is not int or type(u["completion_tokens"]) is not int:
                    raise GenkaArith("usage")
                return actual, [ARITH]
            except (GenkaArith, KeyError, TypeError):
                return reserved, [ARITH, "usage_missing"]
        try:
            m = self.per_model[model_id]
            if not isinstance(usage, dict) or type(usage.get("prompt_tokens")) is not int or type(usage.get("completion_tokens")) is not int:
                return u64(reserved), ["usage_missing"]
            actual = u64(cost_micro_usd(usage["prompt_tokens"], m["in_micro_usd_per_mtok"]) + cost_micro_usd(usage["completion_tokens"], m["out_micro_usd_per_mtok"]))
        except (GenkaArith, KeyError, TypeError):
            return reserved, ["usage_missing"]
        if actual > reserved:
            flags.append(OVERRUN)                    # caller HOLDs the task; the task never continues on an overrun
        return actual, flags
