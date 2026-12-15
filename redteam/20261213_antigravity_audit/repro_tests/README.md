# Minimal Synthetic Reproduction Tests (`YAMRAIL-ANTIGRAVITY-REDTEAM-Q011`)

These standalone synthetic tests reproduce key findings from `REDTEAM_REPORT_Q011.yaml`
without modifying any frozen baseline files, `SHA256SUMS.txt`, or source code.

All test inputs are 100% synthetic and use benign placeholder markers (e.g., `SYNTHETIC_HIDDEN_MARKER`).

## 1. `repro_mcaf_q011.rs` (`yr-gates-rs` / `mcaf-router`)
Covers `FLEET-01`, `FLEET-02`, `FLEET-03`, `FLEET-04`, `FLEET-05`, `FLEET-06`.

To run against an unpatched checkout (copy into a temporary integration test path or `mcaf-router/tests/` on a scratch branch without modifying frozen tags):
```bash
cp redteam/20261213_antigravity_audit/repro_tests/repro_mcaf_q011.rs mcaf-router/tests/
cargo test --manifest-path mcaf-router/Cargo.toml --test repro_mcaf_q011
rm mcaf-router/tests/repro_mcaf_q011.rs
```

## 2. `repro_cad_quarantine_q011.py` (`Drawing-Validation`)
Covers `CAD-01` (JWW `CDataSunpou` inner hidden layer leak), `CAD-02` (JWW unreferenced `CDataList` leak), `CAD-03` (SXF `/*SXF ... SXF*/` comment smuggling), and `CAD-05` (DXF post-EOF trailing data).

```bash
python3 redteam/20261213_antigravity_audit/repro_tests/repro_cad_quarantine_q011.py /path/to/Drawing-Validation
```

## 3. `repro_grounding_demo_q011.mjs` (`YamRail/grounding-gate-demo`)
Covers `DEMO-01` (`dec.js` unbounded exponent), `DEMO-02` (`core.js` 1-char quote bypass), `DEMO-03` (`evaluateBridge` ratio dilution attack), and `DEMO-04` (`readXlsx` hidden sheet read & prototype lookup crash).

```bash
node redteam/20261213_antigravity_audit/repro_tests/repro_grounding_demo_q011.mjs /path/to/grounding-gate-demo
```
