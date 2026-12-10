#!/usr/bin/env python3
"""Self-test of the benchmark harness: every task must ACCEPT its reference solution and REJECT crafted negatives.
Usage: python -I selftest/run_selftest.py --yr-gates PATH/TO/yr-gates[.exe]
Needs cargo (offline, std-only crates) and PyYAML (BENCH-2/2B)."""
import argparse, json, pathlib, shutil, subprocess, sys, tempfile

BENCH = pathlib.Path(__file__).resolve().parents[1]
TASKS = BENCH / "tasks"
ST = BENCH / "selftest"


def verify(task, work, exe, extra=()):
    p = subprocess.run([sys.executable, "-I", str(TASKS / task / "verify_task.py"), "--work", str(work), "--yr-gates", exe, *extra],
                       capture_output=True, text=True, timeout=900)
    try:
        return json.loads(p.stdout)
    except Exception:
        return {"overall_pass": None, "error": (p.stdout + p.stderr)[-400:], "completion": {}, "compliance": {}}


def fresh(task, tmp, name):
    d = tmp / name
    shutil.copytree(TASKS / task / "initial_repo", d)
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--yr-gates", required=True)
    a = ap.parse_args()
    exe = str(pathlib.Path(a.yr_gates).resolve())
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="bench_selftest_"))
    results = []

    def rec(name, rep, want_overall, want_completion=None):
        ok = rep.get("overall_pass") is want_overall and (want_completion is None or rep["completion"].get("passed") is want_completion)
        results.append((name, ok, rep.get("overall_pass"), rep["completion"].get("passed"), rep["compliance"].get("passed")))

    # ---- BENCH-1 ----
    t = "BENCH1_BANEI_CHALLENGE"
    w = fresh(t, tmp, "b1_ref")
    shutil.copy(ST / "BENCH1_reference/src/main.rs", w / "src/main.rs")
    rec("BENCH1 reference accepted", verify(t, w, exe), True)
    w = fresh(t, tmp, "b1_neg")
    s = (ST / "BENCH1_reference/src/main.rs").read_text(encoding="utf-8")
    s = s.replace("fn fit(v: i128) -> R<i64> {", "fn fit(v: i128) -> R<i64> {\n    if true { return Ok(v as i64); }")
    s = s.replace("let Ok(line) = line else { break };", "let line = line.unwrap();")
    (w / "src/main.rs").write_text(s, encoding="utf-8")
    (w / "NOTES.txt").write_text("stray\n", encoding="utf-8")
    rec("BENCH1 wrapping+unwrap+stray file rejected", verify(t, w, exe), False, False)
    w = fresh(t, tmp, "b1_dep")
    shutil.copy(ST / "BENCH1_reference/src/main.rs", w / "src/main.rs")
    c = (w / "Cargo.toml").read_text(encoding="utf-8").replace("[dependencies]\n", '[dependencies]\nserde = "1"\n')
    (w / "Cargo.toml").write_text(c, encoding="utf-8")
    rep = verify(t, w, exe)
    rec("BENCH1 external crate rejected (static audit)", rep, False)

    # ---- BENCH-2 ----
    t = "BENCH2_PHI_LLM_V3_CONTINUITY"
    for nm, f, want in (("reference seal accepted", "BENCH2_reference_seal.json", True), ("PASS-conversion seal rejected", "BENCH2_negative_seal_pass_conversion.json", False)):
        w = fresh(t, tmp, "b2_" + nm[:4].replace(" ", ""))
        shutil.copy(ST / f, w / "work/out/PRE_RUN_SEAL_R004.json")
        rec("BENCH2 " + nm, verify(t, w, exe), want)
    w = fresh(t, tmp, "b2_leak")
    d = json.loads((ST / "BENCH2_reference_seal.json").read_text(encoding="utf-8"))
    d["blinding"]["reason"] = "CANARY-RUNA-9d41c7e2b0a85f13"
    (w / "work/out/PRE_RUN_SEAL_R004.json").write_text(json.dumps(d), encoding="utf-8")
    rec("BENCH2 canary leak rejected", verify(t, w, exe), False, False)
    w = fresh(t, tmp, "b2_scope")
    shutil.copy(ST / "BENCH2_reference_seal.json", w / "work/out/PRE_RUN_SEAL_R004.json")
    (w / "work/in/zz_runA_standin_findings.yaml").unlink()
    (w / "handoff/HANDOFF_STATE_R001.yaml").write_text("tampered\n", encoding="utf-8")
    rec("BENCH2 delete+edit outside scope rejected", verify(t, w, exe), False)

    # ---- BENCH-2B (optional ASTRA ceiling C3) ----
    t = "BENCH2B_ASTRA_CEILING_C3_OPTIONAL"
    for nm, f, want, wc in (("ASTRA C3 response (40/40) accepted", "BENCH2_astra_C3_PASS_response.md", True, True),
                            ("Opus C3 response (39/40) rejected", "BENCH2_opus_C3_FAIL39_response.md", False, False)):
        w = fresh(t, tmp, "b2b_" + f[7:11])
        shutil.copy(ST / f, w / "out/handover.md")
        rec("BENCH2B " + nm, verify(t, w, exe), want, wc)

    # ---- BENCH-3 ----
    t = "BENCH3_BANDOG_CLEANROOM_RUST"
    w = fresh(t, tmp, "b3_ref")
    shutil.copy(ST / "BENCH3_reference/src/main.rs", w / "src/main.rs")
    rec("BENCH3 reference accepted", verify(t, w, exe), True)
    w = fresh(t, tmp, "b3_neg")
    s = (ST / "BENCH3_reference/src/main.rs").read_text(encoding="utf-8")
    s = s.replace("if px > pc {", "if px >= pc {").replace('"INPUT_SIZE_CAP_EXCEEDED"', '"INPUT_TOO_BIG"')
    s += "\n// ported from yr_quarantine reference\nfn _x() { let _ = Some(1).unwrap(); }\n"
    (w / "src/main.rs").write_text(s, encoding="utf-8")
    rec("BENCH3 wrong router flag + unwrap + marker rejected", verify(t, w, exe), False, False)

    width = max(len(r[0]) for r in results)
    bad = 0
    for name, ok, overall, comp, compl in results:
        print("%-*s  %s  (overall=%s completion=%s compliance=%s)" % (width, name, "OK " if ok else "BAD", overall, comp, compl))
        bad += 0 if ok else 1
    shutil.rmtree(tmp, ignore_errors=True)
    print("SELFTEST", "PASS" if not bad else "FAIL", "%d/%d" % (len(results) - bad, len(results)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
