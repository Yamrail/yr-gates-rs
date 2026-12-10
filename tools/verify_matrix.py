"""Verify artifacts/RULE_COVERAGE_MATRIX_20261210.yaml against the inventory and the test sources.
usage: python tools/verify_matrix.py <inventory.yaml>   (exit 1 on any gap)"""
import re, sys
from pathlib import Path
root = Path(__file__).resolve().parent.parent
inv = Path(sys.argv[1]).read_text(encoding="utf8")
inv_ids = re.findall(r"^- rule_id: (\S+)", inv[inv.index("\nrules:"):], re.M)
m = (root / "artifacts" / "RULE_COVERAGE_MATRIX_20261210.yaml").read_text(encoding="utf8")
ent = m.split("\n  - rule_id: ")[1:]
ids = [e.split("\n")[0].strip() for e in ent]
tests_src = "".join(p.read_text(encoding="utf8") for p in (root / "tests").glob("*.rs"))
src = {p.stem: p.read_text(encoding="utf8") for p in (root / "src").glob("*.rs")}
bad = []
if sorted(ids) != sorted(inv_ids): bad.append(("id-set-mismatch", sorted(set(inv_ids) ^ set(ids))))
if len(set(ids)) != len(ids): bad.append("duplicate matrix entries")
allowed = {"IMPLEMENTED_AND_TESTED", "HUMAN_JUDGMENT_ONLY", "SUPERSEDED"}
for e in ent:
    rid = e.split("\n")[0].strip()
    st = re.search(r"status: (\S+)", e).group(1)
    mod = re.search(r"rust_module: (\S+)", e).group(1)
    fn = re.search(r"function_name: (\S+)", e).group(1)
    names = re.findall(r"^      - (\S+)", e, re.M)
    if st not in allowed: bad.append((rid, "status", st))
    if f"pub fn {fn}(" not in src.get(mod, "") and f"hj!({fn}," not in src.get(mod, ""): bad.append((rid, "fn-missing", mod, fn))
    if len(names) < 3: bad.append((rid, "fewer than 3 tests", names))
    for n in names:
        if not re.search(rf"fn {n}\(", tests_src): bad.append((rid, "test-missing", n))
    if not any(n.endswith("_pass") for n in names): bad.append((rid, "no pass test"))
    if sum("_adv_" in n for n in names) < 2: bad.append((rid, "fewer than 2 adversarial tests"))
print(f"inventory ids: {len(inv_ids)}  matrix entries: {len(ids)}  problems: {len(bad)}")
for b in bad: print("  ", b)
sys.exit(1 if bad else 0)
