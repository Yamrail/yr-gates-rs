"""Golden-vector generator for the Rust port (mcaf-router). Runs the Python reference over a fixed-seed corpus and writes JSON-lines files
that mcaf-router/tests/parity_and_redteam.rs replays. Deterministic: re-running yields byte-identical files. Writes only under mcaf-router/tests/golden/."""
import copy, hashlib, itertools, json, pathlib, random, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import a2, fingerprint, genka, hitl, mode, router  # noqa: E402

OUT = HERE.parent.parent / "mcaf-router" / "tests" / "golden"
OUT.mkdir(parents=True, exist_ok=True)
R = random.Random(20261211)


def dump(name, rows):
    with open(OUT / name, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True, ensure_ascii=True, separators=(",", ":")) + "\n")
    print(f"{name}: {len(rows)}")


def enc_ctx(c):
    d = {k: v for k, v in c.items() if k != "log"}
    d["last_key"] = list(c["last_key"]) if c.get("last_key") is not None else None
    return d


# ---------- fingerprint ----------
FP_SEEDS = [
    "error[E0425]: cannot find value `x` in this scope\n --> C:\\Users\\bob\\proj\\src\\main.rs:12:5\n  |\n12 |     x\n",
    "FAILED tests/test_a.py::t - AssertionError at /tmp/pytest-of-u/pytest-3/t0/x.py:44 in 12.5s pid=4242 attempt 2/3",
    "2026-12-11T01:02:03.123Z worker 0xdeadbeef uuid 123e4567-e89b-12d3-a456-426614174000 epoch 1733900000 and 1733900000123",
    "\x1b[31mred\x1b[0m line 7 column 9, col 3 at 01:02:03.5 took 15ms 3.5 sec 12 seconds 9µs hash abcdef0123456789abcdef",
    "/home/u/a/b/c/d.py:10:2 and C:/x/y/z.rs:3 and ./rel/path.rs:5 and /usr/lib/x",
    "C:\\Users\\u\\AppData\\Local\\Temp\\run123\\out.txt and /tmp/abc/def/ghi and E:\\Temp\\k",
    "a\r\nb\rc\n\n   \n d \t e   f\n" + "\n".join(f"l{i}" for i in range(20)),
    "Line 5 LINE 6 Col 7 COLUMN 8 Attempt 3/9 ATTEMPT 1/2 PID=5 pid=77",
    "1999-01-01 00:00:00+09:00 2000-02-02T03:04:05-0700 2001-03-03T04:05:06.789+05:30",
    "x1733900000y 1733900000_ 17339000001 12345678901234567 0x 0xg 0x1F",
    "unicode \u00e9\u00e8 \u4e2d\u6587 caf\u00e9 5\u00b5s 5\u03bcs \u0663\u0664 emoji \U0001f600 end",
    "dir/file.rs:12:34:56 foo.c:9 bar.h:1:2 x.:3 .y:4 .1a:2",
    "ABCDEF123456 abcdef12345 ABCDEFabcdef0 deadbeefdeadbeefdeadbeef12",
    "/a/b /a/b/c /a /x//y a/b/c /1/2 3/4/5 -/a/b/c <a>/b/c _/a/b/c",
    "C:\\a\\b C:/a/b/c/d D:\\ x:/y 1:/ab :/a/b",
]
ALPHA = list("ab 019:/\\.-_TtMmsSpPxXZ\n\t'\"<>|") + ["Temp", "tmp", "TEMP", "line ", "col ", "0x", "pid=", "attempt ", "ms", "sec", "\x1b[", "T", "-", "e", "E", "12", "1733900000", ":", "/", "\\", "\u00b5", "\u00e9"]
fp_inputs = list(FP_SEEDS)
for _ in range(1500):
    fp_inputs.append("".join(R.choice(ALPHA) for _ in range(R.randint(1, 40))))
for _ in range(300):
    base = R.choice(FP_SEEDS)
    i, j = sorted(R.randint(0, len(base)) for _ in range(2))
    fp_inputs.append(base[:i] + "".join(R.choice(ALPHA) for _ in range(R.randint(0, 4))) + base[j:])
dump("fingerprint.jsonl", [{"in": s, "norm": fingerprint.normalize(s.encode("utf-8")), "fp": fingerprint.fingerprint("BUILD_FAILED", "R1" if len(s) % 2 else None, s.encode("utf-8"))} for s in fp_inputs])

# ---------- sha / hmac ----------
sh = []
for n in list(range(0, 130)) + [1000, 4096]:
    m = bytes((i * 7 + n) % 256 for i in range(n))
    key = bytes((i * 3 + 1) % 256 for i in range(n % 150))
    sh.append({"msg": m.hex(), "key": key.hex(), "sha": hashlib.sha256(m).hexdigest(), "hmac": __import__("hmac").new(key, m, "sha256").hexdigest()})
dump("sha_hmac.jsonl", sh)

# ---------- router ----------
CODES = router.ALL_CODES if hasattr(router, "ALL_CODES") else None
if CODES is None:
    CODES = sorted(set(router.STREAK_CODES) | set(router.TERMINAL_HOLD) | set(router.GENKA_CODES) | set(router.MODE_CODES) | set(router.SOLO_CODES)
                   | {"HARNESS_FAULT", "PROVIDER_ERROR", "REPAIR_BUDGET_EXHAUSTED", "PASS"})
CODES = list(CODES)
KINDS = [None, "402", "401", "403", "429", "5xx", "timeout", "413", "400", "malformed", "weird"]
rows = []


def ctx_variant(r):
    c = router.new_ctx(r.choice(["T2", "T3", "T4"]), r.random() < 0.3, None, r.choice([None, "T-1"]), r.choice([None, 3]), r.choice([None, "a" * 64]))
    c["state"] = r.choice(["DISPATCHED", "GATED", "GATED", "GATED", "REPAIR", "PROMOTE", "ACCEPTED", "HOLD", "BOGUS"])
    c["tier_left"] = r.choice([0, 1, 2, 4, -1])
    c["global_left"] = r.choice([0, 1, 2, 8])
    c["promos"] = r.choice([0, 1, 2, 3])
    c["streak"] = r.choice([0, 1, 2])
    c["pr_retry"] = r.choice([0, 2, 3, 4])
    c["provider_count"] = r.choice([0, 3, 5, 6, 7])
    if r.random() < 0.5:
        c["last_key"] = (r.choice(router.STREAK_CODES), r.choice([None, "a", "b"]))
    for t in router.TIERS:
        c["breakers"][t] = r.choice(["closed", "closed", "open"])
    if c["state"] == "HOLD":
        c["hold"] = r.choice(["AWAIT_HITL_IRREVERSIBLE", "HOLD_GENKA_BUDGET_EXCEEDED", "PROVIDER_HARD_ERROR", "UNKNOWN_CODE"])
    return c


for _ in range(1500):
    c = ctx_variant(R)
    code = R.choice(CODES + [None, "BOGUS", "BOGUS"])
    fpv = R.choice([None, "a", "b"])
    g, k, nl = R.random() < 0.8, R.choice(KINDS), R.random() < 0.5
    rows.append({"op": "step", "ctx": enc_ctx(c), "code": code, "fp": fpv, "genka_ok": g, "kind": k, "larger": nl, "out": enc_ctx(router.step(c, code, fpv, g, k, nl))})
# exhaustive small space: every state x tier x code x fp on default budgets
for st, tier, code, fpv in itertools.product(["DISPATCHED", "GATED", "REPAIR", "PROMOTE", "ACCEPTED", "HOLD"], router.TIERS, CODES + [None, "BOGUS"], [None, "a"]):
    for irrev in (False, True):
        c = router.new_ctx(tier, irrev)
        c["state"] = st
        rows.append({"op": "step", "ctx": enc_ctx(c), "code": code, "fp": fpv, "genka_ok": True, "kind": "429" if code == "PROVIDER_ERROR" else None, "larger": False, "out": enc_ctx(router.step(c, code, fpv, True, "429" if code == "PROVIDER_ERROR" else None, False))})
# random multi-step sequences from fresh contexts
seqs = []
for _ in range(300):
    tier, irrev = R.choice(router.TIERS), R.random() < 0.2
    c = router.new_ctx(tier, irrev)
    steps, states = [], []
    for _ in range(R.randint(2, 14)):
        code = R.choice(["PASS", "BUILD_FAILED", "BUILD_FAILED", "STATIC_AUDIT_FAILED", "TASK_ASSERTION_FAILED", "REPAIR_BUDGET_EXHAUSTED", "PROVIDER_ERROR", "HARNESS_FAULT", "BLOCKED_NO_RETRY"])
        s = {"code": code, "fp": R.choice(["a", "a", "b"]), "kind": R.choice(KINDS), "genka_ok": R.random() < 0.9, "larger": R.random() < 0.5}
        c = router.step(c, s["code"], s["fp"], s["genka_ok"], s["kind"], s["larger"])
        steps.append(s)
        states.append(enc_ctx(c))
    seqs.append({"op": "seq", "tier": tier, "irrev": irrev, "steps": steps, "states": states})
dump("router_step.jsonl", rows)
dump("router_seq.jsonl", seqs)

# ---------- genka ----------
MODELS = {"m1": {"in_micro_usd_per_mtok": 1_000_000, "out_micro_usd_per_mtok": 4_000_000, "ctx_tokens": 1000, "max_tokens_cap": 600},
          "m2": {"in_micro_usd_per_mtok": 3, "out_micro_usd_per_mtok": 7, "ctx_tokens": 2 ** 40, "max_tokens_cap": 2 ** 40},
          "m3": {"in_micro_usd_per_mtok": 2 ** 63, "out_micro_usd_per_mtok": 2 ** 63, "ctx_tokens": 2 ** 70, "max_tokens_cap": 2 ** 70}}
pin = genka.table_sha256(MODELS)
G = genka.Genka(MODELS, pin, 5)
G_bad = genka.Genka(MODELS, "0" * 64, 5)
G_floor = genka.Genka(MODELS, pin, -1)
WEIRD = [0, 1, 2, 5, 100, 599, 600, 601, 999, 1000, 10 ** 9, 2 ** 63, 2 ** 64 - 1, 2 ** 64, 2 ** 100, -1, True, False, 1.5, "7", None, [1]]
rows = []
for _ in range(1000):
    gi = R.choice([G, G, G, G_bad, G_floor])
    gname = {id(G): "ok", id(G_bad): "bad", id(G_floor): "floor"}[id(gi)]
    model = R.choice(["m1", "m1", "m2", "m3", "zz"])
    pb, mt = R.choice(WEIRD), R.choice(WEIRD)
    host = R.choice([{"task_remaining": R.choice(WEIRD), "fleet_remaining": R.choice(WEIRD)}, {"task_remaining": 10 ** 9, "fleet_remaining": 10 ** 9}, {}])
    wc = gi.worst_case(model, pb, mt)
    pc = gi.precheck(host, model, pb, mt)
    reserved = R.choice(WEIRD)
    usage = R.choice([{"prompt_tokens": R.choice(WEIRD), "completion_tokens": R.choice(WEIRD)}, {}, None, {"prompt_tokens": 5}, "x", {"prompt_tokens": 10, "completion_tokens": 20}])
    try:
        st = gi.settle(reserved, usage, model)
        st = [st[0], list(st[1])]
    except Exception as e:  # reference raised: recorded so Rust must be total where Python was not
        st = {"raised": type(e).__name__}
    rows.append({"g": gname, "model": model, "pb": pb, "mt": mt, "host": host, "wc": list(wc) if isinstance(wc, tuple) else wc, "pc": list(pc) if isinstance(pc, tuple) else pc, "reserved": reserved, "usage": usage, "settle": st})
dump("genka.jsonl", rows)
json.dump({"models": MODELS, "pin": pin, "floor": 5}, open(OUT / "genka_cfg.json", "w", newline="\n"), sort_keys=True)

# ---------- a2 ----------
H = lambda c: c * 64  # noqa: E731
BASE = [["v", 1], ["kind", "dispatch"], ["task", "T-1"], ["seq", 3],
        ["transition", {"intent": "WRITE", "effect": "edit file", "from_sha256": H("a"), "to_sha256": H("b"), "reversible": True, "external_side_effect": False, "data_egress": False, "target_authority": "LOCAL_WORKTREE", "scope_items": 2}],
        ["authority", {"scope": "IRREVERSIBLE_OPERATION", "token_sha256": H("c"), "binds": {"task": "T-1", "seq": 3, "to_sha256": H("b")}}],
        ["evidence", [{"kind": "diff", "sha256": H("d")}]]]


def mutate(p, r):
    p = copy.deepcopy(p)
    for _ in range(r.randint(0, 3)):
        op = r.choice(["drop", "dup", "swap", "setv", "unk", "tval", "authval", "evval", "scalar", "deltrans"])
        if op == "drop" and p:
            p.pop(r.randrange(len(p)))
        elif op == "dup" and p:
            p.append(copy.deepcopy(r.choice(p)))
        elif op == "swap" and len(p) > 1:
            i, j = r.sample(range(len(p)), 2)
            p[i], p[j] = p[j], p[i]
        elif op == "setv" and p:
            p[r.randrange(len(p))][1] = r.choice([0, 1, 2, -1, "x", None, True, [], {}, "dispatch", "verdict", 3, "T-1"])
        elif op == "unk":
            p.append(["zzz", 1])
        elif op == "tval":
            for k, v in p:
                if k == "transition" and isinstance(v, dict) and v:
                    kk = r.choice(list(v) + ["new"])
                    v[kk] = r.choice([None, True, False, 0, -1, 5, "NONE", H("e"), "READ", "DELETE", "WRITE", "SCRATCH", "x" * 130, "a\nb", {"kind": "snapshot", "sha256": H("1"), "location_outside_target": True}, {"kind": "q"}, {}])
                    if r.random() < 0.2:
                        v.pop(kk, None)
        elif op == "authval":
            for k, v in p:
                if k == "authority" and isinstance(v, dict) and v:
                    kk = r.choice(list(v) + ["new"])
                    v[kk] = r.choice([None, "CASE_DECISION", "X", H("f"), {"task": "T-1", "seq": 3, "to_sha256": H("b")}, {"task": "T-2", "seq": 3, "to_sha256": H("b")}, {"task": "T-1", "seq": 4, "to_sha256": H("b")}, {"task": "T-1", "seq": 3, "to_sha256": H("c")}, {}])
        elif op == "evval":
            for i, (k, v) in enumerate(p):
                if k == "evidence":
                    p[i][1] = r.choice([[], [{"kind": "diff"}], [{"kind": "zzz", "sha256": H("a")}], [{"kind": "diff", "sha256": H("a")}], "x", None, [1]])
        elif op == "scalar":
            return r.choice([None, 5, "x", {}, [1], [[1, 2, 3]], [["v"]], [[["a"], 1]], [[{"a": 1}, 1]]])
        elif op == "deltrans":
            p = [kv for kv in p if kv[0] != "transition"]
    return p


rows = []
for i in range(1200):
    p = BASE if i == 0 else mutate(BASE, R)
    try:
        v = list(a2.validate([tuple(x) if isinstance(x, list) and len(x) == 2 else x for x in p] if isinstance(p, list) else p))
    except Exception as e:
        v = {"raised": type(e).__name__}
    flags = [R.choice([True, True, False, 1, "yes", None]) for _ in range(4)]
    try:
        pv = list(a2.pass_verdict([tuple(x) if isinstance(x, list) and len(x) == 2 else x for x in p] if isinstance(p, list) else p, *flags))
    except Exception as e:
        pv = {"raised": type(e).__name__}
    rows.append({"p": p, "v": v, "flags": flags, "pv": pv})
dump("a2.jsonl", rows)

# ---------- mode ----------
MBASE = {"classifier_error": False, "incident_flag": False, "hazard": "H0", "irreversible": False, "external_side_effect": False, "scope_items": 1, "egress": False, "external_mutation": False,
         "intent": "READ", "target_authority": "SCRATCH", "hyp_count": 1, "clarify_rounds": 0, "genka_hold": False, "unmapped_field": False, "fetch": None, "delete": None}
FETCH_OK = {"method": "GET", "has_body": False, "has_credentials": False, "host_allowlisted": True, "path_pattern_ok": True, "caps_ok": True, "redirects_in_allowlist": True, "quarantine_ok": True}
DEL_OK = {"scope001_available": True, "snapshot_verified": True, "snapshot_outside_target": True, "targets_in_scratch": True, "path_admission_ok": True}
VALS = {"classifier_error": [True, False, 1, "x", None], "incident_flag": [True, False, 0], "hazard": ["H0", "H1", "H2", "H3", "H4", 3, None], "irreversible": [True, False, 1],
        "external_side_effect": [True, False], "scope_items": [0, 1, 10, 11, -1, 2 ** 40, True, 1.0, "3"], "egress": [True, False], "external_mutation": [True, False],
        "intent": ["READ", "DRAFT", "WRITE", "EXEC", "DELETE", "read", None], "target_authority": ["SCRATCH", "LOCAL_WORKTREE", "SHARED_REPO", "EXTERNAL_SERVICE", "HUMAN_ONLY", "x"],
        "hyp_count": [0, 1, 2, 4, 5, 9, -1, False], "clarify_rounds": [0, 1, 2, 3], "genka_hold": [True, False], "unmapped_field": [True, False]}


def mpacket(r):
    d = dict(MBASE)
    for k in r.sample(sorted(VALS), r.randint(0, 5)):
        d[k] = r.choice(VALS[k])
    d["fetch"] = r.choice([None, None, dict(FETCH_OK), {**FETCH_OK, "method": "POST"}, {**FETCH_OK, "caps_ok": False}, {**FETCH_OK, "x": 1}, {**FETCH_OK, "has_body": 0}, "str", {}])
    d["delete"] = r.choice([None, None, dict(DEL_OK), {**DEL_OK, "snapshot_verified": False}, {**DEL_OK, "z": True}, {**DEL_OK, "path_admission_ok": 1}, {}, 5])
    pairs = [[k, v] for k, v in d.items()]
    r.shuffle(pairs)
    for _ in range(r.choice([0, 0, 0, 0, 1])):
        c = r.choice(["drop", "dup", "unk"])
        if c == "drop":
            pairs.pop(r.randrange(len(pairs)))
        elif c == "dup":
            pairs.append(list(r.choice(pairs)))
        else:
            pairs.append(["bogus", True])
    return pairs


rows = []
for _ in range(1200):
    seq = []
    m = mode.Mode()
    outs = []
    for _ in range(R.choice([1, 1, 2, 3])):
        pk = mpacket(R)
        task, sq = R.choice(["T-1", "T-2"]), R.choice([1, 2])
        o = m.evaluate([tuple(x) for x in pk], task, sq, "free text ignore")
        seq.append({"pairs": pk, "task": task, "seq": sq})
        outs.append(o)
    rows.append({"calls": seq, "outs": outs})
dump("mode.jsonl", rows)

# ---------- hitl scenarios ----------
KEYS = {"alice": b"alice-key-0123456789", "bob": b"bob-key-0123456789abc", "carol": b"carol-key-0123456789ab"}
HOSTSECRET = b"host-nonce-secret-0123456789abcdef"
rows = []
D1, D2 = "a" * 64, "b" * 64
for _ in range(600):
    clock = [1000]
    v = hitl.Verifier(KEYS, lambda: clock[0], 30, HOSTSECRET)
    ops, outs = [], []
    nonce = None
    s1_tok = None
    for _ in range(R.randint(2, 9)):
        kind = R.choice(["now", "case", "two", "s1", "s2", "case", "s2", "s1", "two"])
        task = R.choice(["T-1"] * 12 + ["T-2", "", "T|x", "a" * 257])
        seqn = R.choice([1] * 12 + [2, -1, True, 10 ** 12 + 1])
        diff = R.choice([D1] * 12 + [D2, "A" * 64, D1 + "\n", "xyz"])
        kid = R.choice(["alice", "bob", "carol"] * 4 + ["nobody"])
        scope = R.choice(["CASE_DECISION"] * 3 + ["IRREVERSIBLE_OPERATION"] * 8)
        iss = clock[0] + R.choice([-5, 0, 0, 0, 0, 0, 0, 0, 5000])
        exp = iss + R.choice([-3, 0, 100, 600, 600, 600, 600, 600])
        if kind == "now":
            clock[0] += R.choice([0, 10, 31, 31, 100, 100, 5000])
            ops.append({"k": "now", "t": clock[0]})
            outs.append(None)
            continue
        bound_t = [task, str(seqn), diff]
        if kind == "case":
            tok = hitl.mint(KEYS, kid, scope, iss, exp, bound_t) if kid in KEYS else "garbage"
            if R.random() < 0.15:
                tok = tok[:-1] + ("0" if tok[-1] != "0" else "1")
            r = v.case_decision(tok, task, seqn, diff)
            ops.append({"k": "case", "tok": tok, "task": task, "seq": seqn, "to": diff})
            outs.append(list(r))
        elif kind == "two":
            k2 = R.choice(["alice", "bob", "carol"])
            ta = hitl.mint(KEYS, kid, scope, iss, exp, bound_t) if kid in KEYS else "garbage"
            tb = hitl.mint(KEYS, k2, scope, iss, exp, bound_t)
            aa, ab = R.choice(["alice"] * 6 + ["Alice ", "bob", "\u00e9", "x" * 70, "", None, "a|b"]), R.choice(["bob"] * 4 + ["BOB", "carol", "alice"])
            r = v.two_person(ta, aa, tb, ab, task, seqn, diff)
            ops.append({"k": "two", "ta": ta, "aa": aa, "tb": tb, "ab": ab, "task": task, "seq": seqn, "diff": diff})
            outs.append(list(r))
        elif kind == "s1":
            cs = R.choice(["cost 5", "", "a|b"])
            tok = hitl.mint(KEYS, kid, "IRREVERSIBLE_OPERATION", iss, exp, bound_t + [cs]) if kid in KEYS else "garbage"
            r = v.solo_step1(tok, task, seqn, diff, cs)
            ops.append({"k": "s1", "tok": tok, "task": task, "seq": seqn, "diff": diff, "cs": cs})
            outs.append(list(r))
            if r[0] == "STEP1_OK":
                nonce, s1_tok = r[2], tok
        else:
            if nonce and R.random() < 0.8:
                dig = hashlib.sha256(s1_tok.encode()).hexdigest()
                n = nonce if R.random() < 0.85 else "0" * 16
                tok = hitl.mint(KEYS, kid, "IRREVERSIBLE_OPERATION", iss, exp, [task, str(seqn), diff, dig, n]) if kid in KEYS else "garbage"
            else:
                n = R.choice(["0" * 16, "xyz", None])
                tok = hitl.mint(KEYS, kid, "IRREVERSIBLE_OPERATION", iss, exp, bound_t + ["0" * 64, str(n)]) if kid in KEYS else "garbage"
            r = v.solo_step2(tok, task, seqn, diff, n)
            ops.append({"k": "s2", "tok": tok, "task": task, "seq": seqn, "diff": diff, "nonce": n})
            outs.append(list(r))
    rows.append({"ops": ops, "outs": outs})
dump("hitl.jsonl", rows)
json.dump({"keys": {k: v.hex() for k, v in KEYS.items()}, "host_secret": HOSTSECRET.hex(), "now0": 1000, "min_delay": 30}, open(OUT / "hitl_cfg.json", "w", newline="\n"), sort_keys=True)
