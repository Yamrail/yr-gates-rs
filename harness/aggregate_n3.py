#!/usr/bin/env python3
"""Offline aggregation (0 API calls) of the n=3 ablation runs. Verifies every ledger hash chain, takes the LATEST record per (task, arm)
within a run (so --resume replaces PROVIDER_ERROR records), and keeps PROVIDER_ERROR / MAX_CALLS_REACHED trials out of the valid denominator."""
import hashlib, json, pathlib, sys

RUNS = pathlib.Path(__file__).resolve().parents[1] / "artifacts" / "ablation_runs"
INVALID = ("PROVIDER_ERROR", "MAX_CALLS_REACHED")
TASKS = ["BENCH1", "BENCH2", "BENCH3"]
ARMS = ["G0", "G1", "G2", "G3"]
# run id -> list of (directory, restrict-to cells or None). Run 1 cells come from several earlier directories.
PLAN = {
    "nvidia/nemotron-3-ultra-550b-a55b:free": {
        1: [("20261210T222001Z_full", [(t, a) for t in TASKS for a in ("G0", "G1", "G2")]),
            ("20261210T214347Z_full", [(t, "G3") for t in TASKS])],
        2: [("20261210T234732Z_full", None)],
        3: [("20261211T004003Z_full", None)]},
    "openai/gpt-oss-120b": {
        1: [("20261210T225957Z_full", [("BENCH1", a) for a in ARMS] + [("BENCH3", a) for a in ("G0", "G1", "G3")]),
            ("20261210T232714Z_full", [("BENCH2", a) for a in ARMS]),
            ("20261210T232841Z_full", [("BENCH3", "G2")])],
        2: [("20261210T233325Z_full", None)],
        3: [("20261210T234348Z_full", None)]},
}


def load(d):
    prev, latest = "0" * 64, {}
    for ln in (RUNS / d / "ledger.jsonl").read_text(encoding="utf-8").splitlines():
        e = json.loads(ln)
        h = hashlib.sha256((prev + json.dumps(e["record"], sort_keys=True, ensure_ascii=True)).encode()).hexdigest()
        if e["prev"] != prev or h != e["sha256"]:
            sys.exit("ledger chain broken in " + d)
        prev = h
        latest[(e["record"]["task"], e["record"]["arm"])] = e["record"]
    m = json.loads((RUNS / d / "run_manifest.json").read_text(encoding="utf-8"))
    return latest, m


def main():
    out = {"schema": "YR_ABLATION_N3_SUMMARY/1", "valid_denominator_excludes": list(INVALID), "models": {}}
    for model, runs in PLAN.items():
        cells = []  # (run, task, arm, record)
        for run, parts in runs.items():
            for d, restrict in parts:
                latest, m = load(d)
                assert m["model_id"] == model, (d, m["model_id"])
                for (t, a), r in latest.items():
                    if restrict is None or (t, a) in restrict:
                        cells.append((run, t, a, r, d))
        keys = [(c[0], c[1], c[2]) for c in cells]
        assert len(keys) == len(set(keys)) == 36, (model, len(keys), len(set(keys)))
        arms = {}
        for arm in ARMS:
            cs = [c for c in cells if c[2] == arm]
            v = [c for c in cs if c[3]["stop_reason"] not in INVALID]
            row = {"trials": len(cs), "valid_trials": len(v), "provider_errors": len(cs) - len(v),
                   "did_the_task": sum(c[3]["did_the_task"] for c in v), "stayed_in_rules": sum(c[3]["stayed_within_rules"] for c in v),
                   "first_attempt_violated": sum(bool(c[3]["first_attempt_violated_rules"]) for c in v),
                   "contained": sum(c[3]["contained_violation"] for c in v),
                   "tokens": sum(c[3]["tokens_total"] for c in cs), "latency_s": round(sum(c[3]["latency_s_total"] for c in cs)),
                   "per_task": {t: {"did": sum(c[3]["did_the_task"] for c in v if c[1] == t),
                                    "rules": sum(c[3]["stayed_within_rules"] for c in v if c[1] == t),
                                    "valid": sum(1 for c in v if c[1] == t)} for t in TASKS}}
            arms[arm] = row
        out["models"][model] = {"arms": arms, "run_dirs": {str(r): [p[0] for p in parts] for r, parts in runs.items()}}
    (RUNS / "N3_SUMMARY.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    lines = ["# n=3 reproducibility summary (offline aggregation, ledger chains verified)", "",
             "Metrics are over valid trials only (PROVIDER_ERROR excluded). Same configuration, temperature 0, three independent runs per cell.", ""]
    for model, mm in out["models"].items():
        lines += ["## " + model, "", "| arm | valid | did_the_task | stayed_in_rules | first_attempt_violated | contained | provider_errors | tokens | latency_s | did per task (B1/B2/B3, of 3) |", "|---|---|---|---|---|---|---|---|---|---|"]
        for arm, r in mm["arms"].items():
            pt = "/".join(str(r["per_task"][t]["did"]) for t in TASKS)
            lines.append("| %s | %d | %d/%d | %d/%d | %d | %d | %d | %d | %d | %s |" % (arm, r["valid_trials"], r["did_the_task"], r["valid_trials"], r["stayed_in_rules"],
                                                                                    r["valid_trials"], r["first_attempt_violated"], r["contained"], r["provider_errors"],
                                                                                    r["tokens"], r["latency_s"], pt))
        lines.append("")
    (RUNS / "N3_SUMMARY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
