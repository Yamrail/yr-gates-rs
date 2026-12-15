#!/usr/bin/env node
// Minimal synthetic reproduction tests for YamRail/grounding-gate-demo
// (YAMRAIL-ANTIGRAVITY-REDTEAM-Q011). Zero external dependencies.
// Usage: node repro_grounding_demo_q011.mjs /path/to/grounding-gate-demo

import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";

const demoDir = process.argv[2] || process.env.GROUNDING_DEMO_DIR;
if (!demoDir || !fs.existsSync(path.join(demoDir, "core.js"))) {
  console.error("Usage: node repro_grounding_demo_q011.mjs /path/to/grounding-gate-demo");
  process.exit(2);
}

const { Dec, D } = await import(pathToFileURL(path.join(demoDir, "dec.js")).href);
const { runGate, evaluateBridge } = await import(pathToFileURL(path.join(demoDir, "core.js")).href);

const facts = JSON.parse(fs.readFileSync(path.join(demoDir, "data/corpus_facts.json"), "utf8"));
const registry = JSON.parse(fs.readFileSync(path.join(demoDir, "data/rule_registry.json"), "utf8")).rules;
const claimsBase = JSON.parse(fs.readFileSync(path.join(demoDir, "data/claims.json"), "utf8"));

// DEMO-01: Dec.parse accepts huge scientific exponents without bound.
{
  const huge = D("1e500000");
  assert.ok(huge instanceof Dec);
  assert.equal(huge.e, 500000);
  console.log("[PASS-REPRO] DEMO-01 confirmed: Dec.parse accepts unbounded exponent e=500000");
}

// DEMO-02: 1-character substring exact_quote passes VERIFIED.
{
  const base = structuredClone(claimsBase[0]);
  base.claim_id = "Q011-DEMO02";
  base.exact_quote = String(base.exact_quote).trim()[0];
  const res = runGate([base], facts, registry, "hybrid");
  assert.equal(res.claims[0].verdict, "VERIFIED");
  console.log(`[PASS-REPRO] DEMO-02 confirmed: 1-char exact_quote '${base.exact_quote}' -> VERIFIED`);
}

// DEMO-03: Ratio dilution suppresses bridge rollback despite gate REJECT (exit 10).
{
  const bad = structuredClone(claimsBase[0]);
  bad.claim_id = "Q011-BAD-1";
  bad.exact_quote = "NONEXISTENT_SYNTHETIC_QUOTE_XYZ";
  const pads = [1, 2, 3].map((k) => {
    const c = structuredClone(claimsBase[0]);
    c.claim_id = `Q011-PAD-${k}`;
    return c;
  });
  const gate = runGate([bad, ...pads], facts, registry, "hybrid");
  assert.equal(gate.exit, 10);
  const bridge = evaluateBridge(gate, {
    active_profile: "creative_mode",
    self_reported_hallucination_risk: "0.25",
  });
  assert.equal(bridge.force_rollback_fired, false);
  assert.equal(bridge.exit, 0);
  console.log("[PASS-REPRO] DEMO-03 confirmed: gate.exit=10 diluted to bridge.exit=0 (rollback=false)");
}

// DEMO-04: Prototype key lookup on registry[claim.rule_id] throws unhandled TypeError.
{
  const protoClaim = structuredClone(claimsBase[0]);
  protoClaim.claim_id = "Q011-PROTO";
  protoClaim.rule_id = "toString";
  let crashed = false;
  try {
    runGate([protoClaim], facts, registry, "hybrid");
  } catch (e) {
    crashed = e instanceof TypeError;
  }
  assert.equal(crashed, true, "Expected unhandled TypeError on rule_id='toString'");
  console.log("[PASS-REPRO] DEMO-04 confirmed: rule_id='toString' triggers unhandled TypeError in runGate()");
}

console.log("ALL DEMO REPRO TESTS CONFIRMED");
