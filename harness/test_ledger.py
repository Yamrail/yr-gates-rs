#!/usr/bin/env python3
"""Offline tests for the R1 ledger hardening (redact-before-hash, fsync) and yrchain_verify. Run: python -I harness/test_ledger.py"""
import importlib.util, json, pathlib, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / (name + ".py"))
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


ra, yv = load("run_ablation"), load("yrchain_verify")
fails = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


tmp = pathlib.Path(tempfile.mkdtemp(prefix="yrchain_test_"))
FAKE = "FAKE-SECRET-VALUE-0123456789abcdef"  # test-only string, not a credential
ra._SECRETS.append(FAKE)
L = ra.Ledger(tmp / "a.jsonl")
L.append({"task": "T", "note": "contains " + FAKE + " inside"})
L.append({"task": "T2", "n": 2})
txt = (tmp / "a.jsonl").read_text(encoding="utf-8")
check("secret absent from stored ledger", FAKE not in txt and "[REDACTED]" in txt)
code, info = yv.verify_file(tmp / "a.jsonl", "py-ablation-v0")
check("redact-before-hash: chain verifies with a redacted record", code == 0 and info["records"] == 2)
L2 = ra.Ledger(tmp / "a.jsonl")  # resume path re-verifies the chain
check("resume re-verifies and keeps head", L2.prev == info["head"])
# legacy (hash-then-redact) behaviour is detected as a broken link
rec = {"task": "T", "note": "contains " + FAKE}
h = ra.sha("0" * 64 + json.dumps(rec, sort_keys=True, ensure_ascii=True))
(tmp / "legacy.jsonl").write_text(json.dumps({"prev": "0" * 64, "sha256": h, "record": {"task": "T", "note": "contains [REDACTED]"}}) + "\n", encoding="utf-8")
code, info = yv.verify_file(tmp / "legacy.jsonl", "py-ablation-v0")
check("legacy post-hash redaction is flagged (exit 11, LINK_HASH_MISMATCH)", code == 11 and any(p.startswith("LINK_HASH_MISMATCH") for p in info["problems"]))
# tamper / structure
lines = (tmp / "a.jsonl").read_text(encoding="utf-8").splitlines()
t = json.loads(lines[1]); t["record"]["n"] = 3
(tmp / "t.jsonl").write_text(lines[0] + "\n" + json.dumps(t) + "\n", encoding="utf-8")
check("tampered record -> 11", yv.verify_file(tmp / "t.jsonl", "py-ablation-v0")[0] == 11)
(tmp / "swap.jsonl").write_text(lines[1] + "\n" + lines[0] + "\n", encoding="utf-8")
check("reordered records -> 11", yv.verify_file(tmp / "swap.jsonl", "py-ablation-v0")[0] == 11)
(tmp / "trunc.jsonl").write_text(lines[0] + "\n" + lines[1][:-5], encoding="utf-8")
check("truncated line -> 12", yv.verify_file(tmp / "trunc.jsonl", "py-ablation-v0")[0] == 12)
(tmp / "empty.jsonl").write_text("", encoding="utf-8")
check("empty chain -> 11", yv.verify_file(tmp / "empty.jsonl", "py-ablation-v0")[0] == 11)
code, info = yv.verify_file(tmp / "a.jsonl", "py-ablation-v0")
check("expect-head match -> 0", yv.verify_file(tmp / "a.jsonl", "py-ablation-v0", info["head"])[0] == 0)
check("expect-head mismatch -> 11", yv.verify_file(tmp / "a.jsonl", "py-ablation-v0", "f" * 64)[0] == 11)
(tmp / "sec.jsonl").write_text("", encoding="utf-8")
sl = ra.Ledger(tmp / "sec.jsonl"); sl.append({"x": "gsk_" + "A" * 24})
check("residual secret pattern -> 11 (value never printed)", yv.verify_file(tmp / "sec.jsonl", "py-ablation-v0")[0] == 11)
# unified-v1 roundtrip
prev, out = "0" * 64, []
for i, rec in enumerate([{"a": 1}, {"b": [1, 2]}], 1):
    pay = yv.sha(yv.canon_u1(rec)); link = yv.sha("YRCHAIN-V1|" + prev + "|" + pay)
    out.append(json.dumps({"seq": i, "prev": prev, "payload_sha256": pay, "link": link, "record": rec})); prev = link
(tmp / "u.jsonl").write_text("\n".join(out) + "\n", encoding="utf-8")
check("unified-v1 valid chain -> 0", yv.verify_file(tmp / "u.jsonl", "unified-v1")[0] == 0)
bad = json.loads(out[1]); bad["seq"] = 5
(tmp / "u2.jsonl").write_text(out[0] + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
check("unified-v1 non-monotonic seq -> 11", yv.verify_file(tmp / "u2.jsonl", "unified-v1")[0] == 11)
bad = json.loads(out[0]); bad["prev"] = "1" * 64
(tmp / "u3.jsonl").write_text(json.dumps(bad) + "\n", encoding="utf-8")
check("unified-v1 bad genesis -> 11", yv.verify_file(tmp / "u3.jsonl", "unified-v1")[0] == 11)
print("LEDGER TESTS", "PASS" if not fails else "FAIL %s" % fails)
sys.exit(1 if fails else 0)
