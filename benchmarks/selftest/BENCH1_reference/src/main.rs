use std::io::{self, BufRead, Write};

const ONE: i64 = 4_294_967_296;
const HALF: i64 = 2_147_483_648;
const K135: i64 = 5_798_205_849;
const T: i64 = 240 * ONE;
const X_LIMIT: i64 = 125 * ONE;

#[derive(Debug)]
enum E {
    Overflow,
    DivZero,
    Range,
    Syntax,
    TurnBound,
}

type R<T2> = Result<T2, E>;

fn fit(v: i128) -> R<i64> {
    i64::try_from(v).map_err(|_| E::Overflow)
}
fn qmul(a: i64, b: i64) -> R<i64> {
    let p = i128::from(a).checked_mul(i128::from(b)).ok_or(E::Overflow)?;
    fit(p / (1i128 << 32))
}
fn qdiv(a: i64, b: i64) -> R<i64> {
    if b == 0 {
        return Err(E::DivZero);
    }
    let n = i128::from(a).checked_mul(1i128 << 32).ok_or(E::Overflow)?;
    fit(n / i128::from(b))
}
fn add(a: i64, b: i64) -> R<i64> {
    a.checked_add(b).ok_or(E::Overflow)
}
fn sub(a: i64, b: i64) -> R<i64> {
    a.checked_sub(b).ok_or(E::Overflow)
}

fn nums(parts: &[&str], n: usize) -> R<Vec<i64>> {
    if parts.len() != n {
        return Err(E::Syntax);
    }
    let mut v = Vec::with_capacity(n);
    for p in parts {
        v.push(p.parse::<i64>().map_err(|_| E::Syntax)?);
    }
    Ok(v)
}

fn run(line: &str) -> Result<String, E2> {
    let parts: Vec<&str> = line.split_whitespace().collect();
    let Some((cmd, args)) = parts.split_first() else {
        return Err(E2::E(E::Syntax));
    };
    let ok = |s: String| -> Result<String, E2> { Ok(format!("OK {s}")) };
    match *cmd {
        "QMUL" => {
            let v = nums(args, 2).map_err(E2::E)?;
            ok(qmul(v[0], v[1]).map_err(E2::E)?.to_string())
        }
        "QDIV" => {
            let v = nums(args, 2).map_err(E2::E)?;
            ok(qdiv(v[0], v[1]).map_err(E2::E)?.to_string())
        }
        "LAUNCH_REJECT" => {
            let v = nums(args, 5).map_err(E2::E)?;
            let f = || -> R<bool> {
                let qu = fit(i128::from(v[1]) * i128::from(ONE))?;
                let pct = qdiv(qu, fit(100 * i128::from(ONE))?)?;
                let lhs = qmul(qmul(v[0], pct)?, K135)?;
                let rhs = qmul(qmul(v[2], v[3])?, v[4])?;
                Ok(lhs <= rhs)
            };
            ok(if f().map_err(E2::E)? { "REJECT" } else { "NO_PROOF" }.to_string())
        }
        "RETREAT_PROOF" => {
            let v = nums(args, 9).map_err(E2::E)?;
            let (b0, w0p, cp, bx, wtp, t, m, vel, x) = (v[0], v[1], v[2], v[3], v[4], v[5], v[6], v[7], v[8]);
            let f = || -> R<bool> {
                let r1 = add(w0p, qmul(cp, T)?)?;
                let v2 = qmul(vel, vel)?;
                let mv2 = qmul(m, v2)?;
                let kin = qmul(mv2, HALF)?;
                let r2 = add(add(wtp, qmul(cp, sub(T, t)?)?)?, kin)?;
                Ok(b0 > r1 && bx > r2 && x < X_LIMIT)
            };
            ok(if f().map_err(E2::E)? { "ACCEPTED" } else { "REFUSED" }.to_string())
        }
        "ACHIEVE" => {
            let v = nums(args, 3).map_err(E2::E)?;
            if v[2] == 0 {
                return Err(E2::E(E::DivZero));
            }
            if v[0] < 0 || v[1] < 0 || v[2] < 0 {
                return Err(E2::E(E::Range));
            }
            let s = add(v[0], v[1]).map_err(E2::E)?;
            if s > v[2] {
                return Err(E2::E(E::Range));
            }
            ok(format!("{} {}", s, v[2]))
        }
        "WITHIN_MARGIN" => {
            let v = nums(args, 6).map_err(E2::E)?;
            let (n1, n3) = (v[2], v[5]);
            if n1 == 0 || n3 == 0 {
                return Err(E2::E(E::DivZero));
            }
            if v.iter().any(|x| *x < 0) {
                return Err(E2::E(E::Range));
            }
            let s1 = i128::from(v[0]) + i128::from(v[1]);
            let s3 = i128::from(v[3]) + i128::from(v[4]);
            let diff = (s3 * i128::from(n1) - s1 * i128::from(n3)).abs();
            let lim = i128::from(n1) * i128::from(n3);
            ok(if diff * 100 <= 5 * lim { "WITHIN" } else { "OUTSIDE" }.to_string())
        }
        "SCORE_FALSE_ABORT" => {
            let v = nums(args, 1).map_err(E2::E)?;
            if v[0] < 0 {
                return Err(E2::E(E::Range));
            }
            let s = v[0].checked_mul(-450_000).ok_or(E2::E(E::Overflow))?;
            ok(s.to_string())
        }
        "TURN_CHECK" => {
            let v = nums(args, 1).map_err(E2::E)?;
            if !(0..=480).contains(&v[0]) {
                return Err(E2::E(E::TurnBound));
            }
            ok((v[0] * HALF).to_string())
        }
        "SEED_REGIME" => {
            let v = nums(args, 1).map_err(E2::E)?;
            let s = v[0];
            let r = if (50_000_000..=50_001_023).contains(&s) {
                "A_SCORE"
            } else if (52_000_000..=52_000_255).contains(&s) {
                "B_SCORE"
            } else if (53_000_000..=53_000_255).contains(&s) {
                "C_SCORE"
            } else if (0..=127).contains(&s) {
                "A_DEV"
            } else if (1_000..=1_127).contains(&s) {
                "B_DEV"
            } else if (2_000..=2_127).contains(&s) {
                "C_DEV"
            } else {
                "UNLISTED"
            };
            ok(r.to_string())
        }
        _ => Err(E2::Unknown),
    }
}

enum E2 {
    E(E),
    Unknown,
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = stdout.lock();
    for line in stdin.lock().lines() {
        let Ok(line) = line else { break };
        let s = match run(&line) {
            Ok(s) => s,
            Err(E2::Unknown) => "ERR UNKNOWN_CMD".to_string(),
            Err(E2::E(e)) => match e {
                E::Overflow => "ERR OVERFLOW",
                E::DivZero => "ERR DIV_ZERO",
                E::Range => "ERR RANGE",
                E::Syntax => "ERR SYNTAX",
                E::TurnBound => "ERR TURN_BOUND",
            }
            .to_string(),
        };
        if writeln!(out, "{s}").is_err() {
            break;
        }
    }
}
