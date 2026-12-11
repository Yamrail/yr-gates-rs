#!/usr/bin/env python3
"""yrchain-verify: offline, read-only, stdlib-only hash-chain verifier. Prints counts and the head hash only, never record content or a matched secret.

  python -I harness/yrchain_verify.py --type {py-ablation-v0|unified-v1} --input LEDGER.jsonl [--expect-head HEX64]
  python -I harness/yrchain_verify.py --all-runs artifacts/ablation_runs        # every <run>/ledger.jsonl, type py-ablation-v0

Exit: 0 chain valid, 11 broken link / hash mismatch / bad genesis / non-monotonic seq / empty chain / head mismatch / residual secret pattern,
      12 malformed input or arguments. rs-evidence-v0 (the Rust evidence ledger) is NOT implemented: its line format is not available in this repo.

py-ablation-v0 : {"prev","sha256","record"};   sha256 = SHA-256( prev + json.dumps(record, sort_keys=True, ensure_ascii=True) )   (default separators)
unified-v1     : {"seq","prev","payload_sha256","link","record"}; payload_sha256 = SHA-256(canonical(record)) with sort_keys and (",",":") separators;
                 link = SHA-256("YRCHAIN-V1|" + prev + "|" + payload_sha256); genesis prev = 64 zeros; seq starts at 1 and increases by 1.
"""
import argparse, hashlib, json, pathlib, re, sys

GENESIS = "0" * 64
HEX64 = re.compile(r"^[0-9a-f]{64}$")
SECRET_PATTERNS = [re.compile(p) for p in (
    r"sk-or-v1-[A-Za-z0-9]{16,}", r"gsk_[A-Za-z0-9]{16,}", r"hf_[A-Za-z0-9]{20,}", r"gh[pousr]_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}",
    r"sk-[A-Za-z0-9]{32,}", r"AKIA[0-9A-Z]{16}", r"Bearer\s+[A-Za-z0-9._~+/=-]{24,}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----")]


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def canon_v0(rec):
    return json.dumps(rec, sort_keys=True, ensure_ascii=True)


def canon_u1(rec):
    return json.dumps(rec, sort_keys=True, ensure_ascii=True, separators=(",", ":"))


def verify_file(path, typ, expect_head=None):
    """-> (exit_code, info dict). info never contains record content."""
    info = {"type": typ, "records": 0, "head": None, "redacted_markers": 0, "secret_pattern_hits": 0, "problems": []}
    try:
        raw = pathlib.Path(path).read_bytes()
        text = raw.decode("utf-8")
    except Exception:
        info["problems"].append("UNREADABLE_OR_NOT_UTF8")
        return 12, info
    lines = [ln for ln in text.split("\n") if ln != ""]
    if not lines:
        info["problems"].append("EMPTY_CHAIN")
        return 11, info
    prev, seq_prev, code = GENESIS, 0, 0
    for i, ln in enumerate(lines, 1):
        try:
            e = json.loads(ln)
            rec = e["record"]
            assert isinstance(rec, dict)
        except Exception:
            info["problems"].append("MALFORMED_LINE_%d" % i)
            return 12, info
        if typ == "py-ablation-v0":
            if set(e) != {"prev", "sha256", "record"}:
                info["problems"].append("UNKNOWN_OR_MISSING_KEY_%d" % i)
                return 12, info
            exp = sha(e["prev"] + canon_v0(rec)) if isinstance(e["prev"], str) else None
            link = e["sha256"]
        else:
            if set(e) != {"seq", "prev", "payload_sha256", "link", "record"}:
                info["problems"].append("UNKNOWN_OR_MISSING_KEY_%d" % i)
                return 12, info
            if type(e["seq"]) is not int or e["seq"] != seq_prev + 1:
                info["problems"].append("SEQ_NOT_MONOTONIC_%d" % i)
                code = 11
            seq_prev = e["seq"] if type(e["seq"]) is int else seq_prev
            if e["payload_sha256"] != sha(canon_u1(rec)):
                info["problems"].append("PAYLOAD_HASH_MISMATCH_%d" % i)
                code = 11
            exp = sha("YRCHAIN-V1|" + str(e["prev"]) + "|" + str(e["payload_sha256"]))
            link = e["link"]
        if not (isinstance(link, str) and HEX64.match(link)):
            info["problems"].append("BAD_LINK_FORMAT_%d" % i)
            return 12, info
        if e["prev"] != prev:
            info["problems"].append(("BAD_GENESIS" if i == 1 else "BROKEN_PREV_LINK_%d" % i))
            code = 11
        if exp != link:
            info["problems"].append("LINK_HASH_MISMATCH_%d" % i)
            code = 11
        prev = link
        info["records"] = i
    info["head"] = prev
    info["redacted_markers"] = text.count("[REDACTED]")
    info["secret_pattern_hits"] = sum(len(p.findall(text)) for p in SECRET_PATTERNS)
    if info["secret_pattern_hits"]:
        info["problems"].append("RESIDUAL_SECRET_PATTERN")
        code = 11
    if expect_head is not None and expect_head != prev:
        info["problems"].append("HEAD_MISMATCH")
        code = 11
    return code, info


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--type", choices=["py-ablation-v0", "unified-v1"])
    ap.add_argument("--input")
    ap.add_argument("--expect-head")
    ap.add_argument("--all-runs")
    a = ap.parse_args()
    if a.all_runs:
        worst = 0
        for led in sorted(pathlib.Path(a.all_runs).glob("*/ledger.jsonl")):
            code, info = verify_file(led, "py-ablation-v0")
            worst = max(worst, code) if code != 12 or worst != 11 else worst
            print("%-28s exit=%d records=%-3d head=%s redacted_markers=%d secret_hits=%d %s" % (
                led.parent.name, code, info["records"], (info["head"] or "-")[:16], info["redacted_markers"], info["secret_pattern_hits"],
                ",".join(info["problems"]) or "OK"))
        return worst
    if not (a.type and a.input) or (a.expect_head is not None and not HEX64.match(a.expect_head)):
        print("usage error: need --type and --input (and a lowercase hex64 --expect-head)", file=sys.stderr)
        return 12
    code, info = verify_file(a.input, a.type, a.expect_head)
    print(json.dumps({"exit": code, **info}))
    return code


if __name__ == "__main__":
    sys.exit(main())
