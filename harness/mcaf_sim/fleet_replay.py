"""3-tier offline fleet replay: T2 (Gemma candidate) -> T3 (gpt-oss-120b) -> T4 (nemotron-3-ultra 550B), every escalate/stop decision made by the
Rust mcaf-router (mcaf-router/examples/fleet_replay.rs). Reads recorded G3 trials only; 0 API calls. Writes docs/mcaf/fleet_replay_3tier.json.

usage: python -I harness/mcaf_sim/fleet_replay.py <gemma26_run_dir> <gemma31_run_dir>"""
import json, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import replay, fingerprint  # noqa: E402

ROOT = HERE.parents[1]
T3, T4 = "openai/gpt-oss-120b", "nvidia/nemotron-3-ultra-550b-a55b:free"


def attempts_of(rec):
    rows = []
    for a in [x for x in rec["attempts"] if "completion_passed" in x]:
        code, body = replay.primary_code(a)
        fp = fingerprint.fingerprint(code, None, body or "") if code != "PASS" else None
        u = a.get("usage") or {}
        rows.append((code, fp, int(u.get("total_tokens") or 0), int(round(float(u.get("cost") or 0) * 1_000_000)), int(round(float(a.get("latency_s") or 0) * 1000))))
    return rows


def tier_runs(model):
    """{(task, run): attempts} from the n=3 G3 trials."""
    out = {}
    for run, parts in replay.PLAN[model].items():
        for d, restrict in parts:
            for (t, arm), rec in replay.load_latest(d).items():
                if arm == "G3" and (restrict is None or (t, arm) in restrict):
                    out[(t, run)] = attempts_of(rec)
    return out


def main():
    cands = {"26B": sys.argv[1], "31B": sys.argv[2]}
    t3, t4 = tier_runs(T3), tier_runs(T4)
    lines, meta = [], {}
    for cname, d in cands.items():
        g = {t: attempts_of(rec) for (t, arm), rec in replay.load_latest(d).items() if arm == "G3"}
        for task, t2a in sorted(g.items()):
            for run in (1, 2, 3):
                sid = f"{cname}|{task}|run{run}"
                meta[sid] = {"candidate": cname, "task": task, "run": run}
                for tier, att in (("T2", t2a), ("T3", t3.get((task, run), [])), ("T4", t4.get((task, run), []))):
                    for i, (code, fp, tk, usd, ms) in enumerate(att):
                        lines.append(f"{sid}\t{tier}\t{i}\t{code}\t{fp or '-'}\t{tk}\t{usd}\t{ms}")
    p = subprocess.run(["cargo", "run", "-q", "--example", "fleet_replay", "--manifest-path", str(ROOT / "mcaf-router" / "Cargo.toml")], input="\n".join(lines) + "\n", capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit(p.stderr)
    res = [json.loads(x) for x in p.stdout.splitlines() if x.strip()]
    for r in res:
        r.update(meta[r["scenario"]])
    # baselines from the same recorded trials: T3-only and T4-only (G3, the same tasks/runs)
    base = []
    for tier, tr in (("T3-only", t3), ("T4-only", t4)):
        for (task, run), att in sorted(tr.items()):
            base.append({"baseline": tier, "task": task, "run": run, "attempts": len(att), "tokens": sum(a[2] for a in att), "micro_usd": sum(a[3] for a in att), "latency_ms": sum(a[4] for a in att),
                         "last_code": att[-1][0] if att else None})
    out = {"scenarios": res, "baselines": base, "source": {"T2_26B": cands["26B"], "T2_31B": cands["31B"]}}
    (ROOT / "docs" / "mcaf" / "fleet_replay_3tier.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"scenarios": len(res), "baselines": len(base)}))


if __name__ == "__main__":
    main()
