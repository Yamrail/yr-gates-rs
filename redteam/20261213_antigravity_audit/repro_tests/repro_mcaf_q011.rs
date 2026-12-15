//! Standalone synthetic reproduction tests for YAMRAIL-ANTIGRAVITY-REDTEAM-Q011.
//! Each test asserts the *current vulnerable behavior* on baseline commit 0192142
//! so reviewers can confirm reproducibility before applying patches.

use std::collections::BTreeMap;
use std::sync::{Arc, Mutex};

use mcaf_router::genka::{table_sha256, Genka};
use mcaf_router::hitl::{mint, Verifier};
use mcaf_router::mode::{Authorized, Mode};
use mcaf_router::router::{step, topup_clear, Ctx};
use mcaf_router::value::{parse_json, Value};

fn mk_rate_table(in_rate: i128, out_rate: i128) -> Value {
    let model = Value::Map(vec![
        ("ctx_tokens".into(), Value::Int(128_000)),
        ("max_tokens_cap".into(), Value::Int(4096)),
        ("in_micro_usd_per_mtok".into(), Value::Int(in_rate)),
        ("out_micro_usd_per_mtok".into(), Value::Int(out_rate)),
    ]);
    Value::Map(vec![("m1".into(), model)])
}

#[test]
fn fleet_01_genka_settle_unpinned_and_overflow() {
    let orig = mk_rate_table(1_000_000, 2_000_000);
    let pin = table_sha256(&orig);
    let tampered = mk_rate_table(0, 0);
    let g = Genka::new(tampered, &pin, Value::Int(0));

    let usage = Value::Map(vec![
        ("prompt_tokens".into(), Value::Int(1000)),
        ("completion_tokens".into(), Value::Int(1000)),
    ]);
    let (actual, flags) = g.settle(&Value::Int(100), &usage, "m1");
    // Vulnerable: settle() does not check table_sha256 == pinned, returns 0 with empty flags.
    assert_eq!(actual, Value::Int(0));
    assert!(flags.is_empty());

    // Overflow / negative usage is misclassified as "usage_missing" instead of ARITH.
    let g_ok = Genka::new(orig, &pin, Value::Int(0));
    let neg_usage = Value::Map(vec![
        ("prompt_tokens".into(), Value::Int(-5)),
        ("completion_tokens".into(), Value::Int(10)),
    ]);
    let (actual_neg, flags_neg) = g_ok.settle(&Value::Int(100), &neg_usage, "m1");
    assert_eq!(actual_neg, Value::Int(100));
    assert_eq!(flags_neg, vec!["usage_missing"]);
}

#[test]
fn fleet_02_value_json_strictness_gaps() {
    // 1. Duplicate JSON keys silently overwritten (last-write-wins).
    let v = parse_json(r#"{"prompt_tokens":999999999,"prompt_tokens":1}"#).unwrap();
    assert_eq!(v.get("prompt_tokens"), Some(&Value::Int(1)));

    // 2. Overflowing float accepted as +inf and serialized as invalid JSON "inf".
    let inf = parse_json("1e999").unwrap();
    assert_eq!(inf.canonical(), "inf");

    // 3. Raw unescaped control char accepted inside JSON string.
    let ctrl = parse_json("\"ok\x01ctrl\"").unwrap();
    assert_eq!(ctrl.as_str(), Some("ok\x01ctrl"));
}

#[test]
fn fleet_03_solo_step2_does_not_consume_step1() {
    let mut keys = BTreeMap::new();
    keys.insert("k1".to_string(), b"0123456789abcdef0123456789abcdef".to_vec());
    keys.insert("k2".to_string(), b"fedcba9876543210fedcba9876543210".to_vec());

    let clock = Arc::new(Mutex::new(1000i64));
    let clk_ref = Arc::clone(&clock);
    let mut v = Verifier::new(
        keys.clone(),
        b"host-secret-0123456789abcdef".to_vec(),
        30,
        Box::new(move || *clk_ref.lock().unwrap()),
    );

    let task = Value::str("TASK-1");
    let seq = Value::Int(1);
    let diff = Value::str(&"a".repeat(64));
    let cost = Value::str("100");

    let tok1 = mint(
        "k1",
        &keys["k1"],
        "IRREVERSIBLE_OPERATION",
        1600,
        &["TASK-1".into(), "1".into(), "a".repeat(64), "100".into()],
    );
    let (verdict1, _, nonce_opt) = v.solo_step1(&Value::str(&tok1), &task, &seq, &diff, &cost);
    assert_eq!(verdict1, "STEP1_OK");
    let nonce = nonce_opt.unwrap();

    // Advance past min_delay (30s)
    *clock.lock().unwrap() = 1030;
    let tok1_digest = mcaf_router::sha256::sha256_hex(tok1.as_bytes());

    let tok2a = mint(
        "k2",
        &keys["k2"],
        "IRREVERSIBLE_OPERATION",
        1600,
        &["TASK-1".into(), "1".into(), "a".repeat(64), tok1_digest.clone(), nonce.clone()],
    );
    assert_eq!(
        v.solo_step2(&Value::str(&tok2a), &task, &seq, &diff, &Value::str(&nonce)),
        ("APPROVED", "OK")
    );

    // Vulnerable: step1 entry was NOT removed; a fresh step-2 token (expires=1601)
    // passes immediately at t=1030 with zero cooling-off delay and no new step1.
    let tok2b = mint(
        "k2",
        &keys["k2"],
        "IRREVERSIBLE_OPERATION",
        1601,
        &["TASK-1".into(), "1".into(), "a".repeat(64), tok1_digest, nonce.clone()],
    );
    assert_eq!(
        v.solo_step2(&Value::str(&tok2b), &task, &seq, &diff, &Value::str(&nonce)),
        ("APPROVED", "OK")
    );
}

#[test]
fn fleet_04_mode_grant_exit_unbound_signoff_case() {
    let mut m = Mode::new();
    let pairs = vec![
        ("intent".to_string(), Value::str("WRITE")),
        ("target_authority".to_string(), Value::str("SHARED_REPO")),
    ];
    let state = m.evaluate(&pairs, &Value::Null, &Value::Null);
    assert_eq!(state, "REFUSE");

    // Vulnerable: default Mode::new() (legacy_unbound == false) still accepts
    // unbound Authorized::Bool(true) for SIGNOFF_CASE (T5) when to_sha256 is None.
    let granted = m.grant_exit(
        &Value::str("T5"),
        &Value::str("SIGNOFF_CASE"),
        &Authorized::Bool(true),
        &Value::Null,
        &Value::Null,
        &pairs,
        None,
    );
    assert!(granted);
}

#[test]
fn fleet_05_router_negative_counters_bypass_retry_cap() {
    let mut c = Ctx::new("T2");
    c.state = "GATED".into();
    c.pr_retry = -5;
    c.provider_count = -5;
    let next = step(&c, Some("PROVIDER_ERROR"), None, true, Some("429"), false);
    // Vulnerable: negative pr_retry/provider_count not rejected; stays DISPATCHED.
    assert_eq!(next.state, "DISPATCHED");
    assert_eq!(next.pr_retry, -4);
}

#[test]
fn fleet_06_topup_clear_loses_promotion() {
    let mut c = Ctx::new("T2");
    c.state = "GATED".into();
    c.tier_left = 1;
    // Fail last T2 attempt while promotion_genka_ok = false -> HOLD_GENKA_PROMOTION_DENIED
    let held = step(&c, Some("BUILD_FAILED"), Some("fp1"), false, None, false);
    assert_eq!(held.state, "HOLD");
    assert_eq!(held.reason.as_deref(), Some("HOLD_GENKA_PROMOTION_DENIED"));
    assert_eq!(held.tier, "T2");
    assert_eq!(held.tier_left, 0);

    // Vulnerable: topup_clear re-dispatches at exhausted T2 (tier_left == 0) instead of promoting to T3.
    let resumed = topup_clear(&held, true);
    assert_eq!(resumed.state, "DISPATCHED");
    assert_eq!(resumed.tier, "T2");
    assert_eq!(resumed.tier_left, 0);
}
