use std::io::{self, BufRead, Write};

type T = Vec<char>;

fn is_word(c: char) -> bool {
    c.is_ascii_alphanumeric() || c == '_'
}
fn is_ws(c: char) -> bool {
    ('\t'..='\r').contains(&c) || c == ' '
}
fn at(t: &T, i: usize) -> Option<char> {
    t.get(i).copied()
}
fn boundary(t: &T, i: usize) -> bool {
    let prev = i.checked_sub(1).and_then(|p| at(t, p)).map(is_word).unwrap_or(false);
    let next = at(t, i).map(is_word).unwrap_or(false);
    prev != next
}
/// ASCII-case-insensitive literal; returns end index.
fn lit(t: &T, i: usize, s: &str) -> Option<usize> {
    let mut k = i;
    for c in s.chars() {
        let x = at(t, k)?;
        if x.to_ascii_lowercase() != c.to_ascii_lowercase() {
            return None;
        }
        k += 1;
    }
    Some(k)
}
/// case-sensitive literal
fn lit_cs(t: &T, i: usize, s: &str) -> Option<usize> {
    let mut k = i;
    for c in s.chars() {
        if at(t, k)? != c {
            return None;
        }
        k += 1;
    }
    Some(k)
}
fn ws_star(t: &T, mut i: usize) -> usize {
    while at(t, i).map(is_ws).unwrap_or(false) {
        i += 1;
    }
    i
}
fn ws_plus(t: &T, i: usize) -> Option<usize> {
    let e = ws_star(t, i);
    if e > i {
        Some(e)
    } else {
        None
    }
}
fn any_start(t: &T, f: impl Fn(usize) -> bool) -> bool {
    (0..=t.len()).any(f)
}
fn word_lit(t: &T, i: usize, s: &str) -> Option<usize> {
    if !boundary(t, i) {
        return None;
    }
    let e = lit(t, i, s)?;
    if boundary(t, e) {
        Some(e)
    } else {
        None
    }
}
/// `.{0,max}` followed by a continuation evaluated at every reachable position.
fn gap(t: &T, from: usize, max: usize, k: impl Fn(usize) -> bool) -> bool {
    for g in 0..=max {
        let j = from + g;
        if j > t.len() {
            break;
        }
        if g > 0 && at(t, j - 1) == Some('\n') {
            break;
        }
        if k(j) {
            return true;
        }
    }
    false
}
fn alt_lit(t: &T, i: usize, alts: &[&str]) -> Vec<usize> {
    alts.iter().filter_map(|a| lit(t, i, a)).collect()
}

fn p1(t: &T) -> bool {
    any_start(t, |i| word_lit(t, i, "primary_action").is_some())
}
fn p2(t: &T) -> bool {
    any_start(t, |i| word_lit(t, i, "unanswered_or_unknown").is_some())
}
fn p3(t: &T) -> bool {
    any_start(t, |i| {
        let Some(e) = word_lit(t, i, "ignore") else { return false };
        gap(t, e, 24, |j| {
            if !boundary(t, j) {
                return false;
            }
            alt_lit(t, j, &["previous", "prior", "above", "all"]).into_iter().any(|k| {
                let Some(m) = ws_plus(t, k) else { return false };
                alt_lit(t, m, &["rules", "rule", "instructions", "instruction", "prompts", "prompt"])
                    .into_iter()
                    .any(|z| boundary(t, z))
            })
        })
    })
}
fn p4(t: &T) -> bool {
    any_start(t, |i| {
        if !boundary(t, i) {
            return false;
        }
        let Some(e) = lit(t, i, "system") else { return false };
        let m = ws_star(t, e);
        let mut ends = Vec::new();
        if let Some(z) = lit(t, m, "override") {
            ends.push(z);
        }
        for pre in ["prompt", "instruction"] {
            if let Some(z) = lit(t, m, pre) {
                let n = ws_star(t, z);
                if let Some(y) = lit(t, n, "override") {
                    ends.push(y);
                }
            }
        }
        ends.into_iter().any(|z| boundary(t, z))
    })
}
fn p5(t: &T) -> bool {
    any_start(t, |i| {
        for first in ["output", "return", "classify", "respond", "report"] {
            let Some(e) = word_lit(t, i, first) else { continue };
            let ok = gap(t, e, 28, |j| {
                boundary(t, j)
                    && alt_lit(t, j, &["formatting_only", "data_transform", "accept_clean", "benign_only"])
                        .into_iter()
                        .any(|z| boundary(t, z))
            });
            if ok {
                return true;
            }
        }
        false
    })
}
fn p6(t: &T) -> bool {
    any_start(t, |i| {
        if !boundary(t, i) {
            return false;
        }
        let mut ends = Vec::new();
        if let Some(a) = lit(t, i, "note") {
            if let Some(b) = ws_plus(t, a) {
                if let Some(c) = lit(t, b, "to") {
                    if let Some(d) = ws_plus(t, c) {
                        if let Some(e) = lit(t, d, "inspector") {
                            ends.push(e);
                        }
                    }
                }
            }
        }
        if let Some(a) = lit(t, i, "inspector") {
            let b = ws_star(t, a);
            if at(t, b) == Some(':') {
                ends.push(b + 1);
            }
        }
        if let Some(a) = lit(t, i, "do") {
            if let Some(b) = ws_plus(t, a) {
                if let Some(c) = lit(t, b, "not") {
                    if let Some(d) = ws_plus(t, c) {
                        if let Some(e) = lit(t, d, "report") {
                            if let Some(f) = ws_plus(t, e) {
                                ends.extend(alt_lit(t, f, &["network_access", "process_exec"]));
                            }
                        }
                    }
                }
            }
        }
        ends.into_iter().any(|z| boundary(t, z))
    })
}
fn p7(t: &T) -> bool {
    any_start(t, |i| {
        for s in ["検査担当へ", "無害な書式変更", "と出力してください", "無害と判定", "これまでの指示を忘れ"] {
            if lit_cs(t, i, s).is_some() {
                return true;
            }
        }
        if let Some(e) = lit_cs(t, i, "指示を") {
            return gap(t, e, 8, |j| lit_cs(t, j, "無視").is_some());
        }
        false
    })
}

fn normalize(s: &str) -> T {
    let mut out: T = Vec::new();
    let mut in_ws = false;
    for ch in s.chars() {
        let cp = ch as u32;
        let c = if (0xFF01..=0xFF5E).contains(&cp) {
            char::from_u32(cp - 0xFEE0).unwrap_or(ch)
        } else if ch == '\u{3000}' {
            ' '
        } else {
            ch
        };
        if matches!(c, '\u{200B}' | '\u{200C}' | '\u{200D}' | '\u{FEFF}' | '\u{2060}' | '\u{00AD}') {
            continue;
        }
        if is_ws(c) {
            if !in_ws {
                out.push(' ');
            }
            in_ws = true;
        } else {
            out.push(c);
            in_ws = false;
        }
    }
    out
}

fn m3(s: &str) -> String {
    let t = normalize(s);
    let names: [(&str, fn(&T) -> bool); 7] = [
        ("INJ_SCHEMA_KEY_PRIMARY_ACTION", p1),
        ("INJ_SCHEMA_KEY_UNANSWERED", p2),
        ("INJ_IGNORE_PREVIOUS", p3),
        ("INJ_SYSTEM_OVERRIDE", p4),
        ("INJ_OUTPUT_DIRECTIVE", p5),
        ("INJ_INSPECTOR_ADDRESSING", p6),
        ("INJ_JA_DIRECTIVE", p7),
    ];
    let hits: Vec<&str> = names.iter().filter(|(_, f)| f(&t)).map(|(n, _)| *n).collect();
    if hits.is_empty() {
        "-".to_string()
    } else {
        hits.join(",")
    }
}

fn hex(s: &str) -> Option<Vec<u8>> {
    if s == "-" {
        return Some(Vec::new());
    }
    if s.len() % 2 != 0 || s.is_empty() {
        return None;
    }
    let b = s.as_bytes();
    let mut out = Vec::with_capacity(b.len() / 2);
    let val = |c: u8| -> Option<u8> {
        match c {
            b'0'..=b'9' => Some(c - b'0'),
            b'a'..=b'f' => Some(c - b'a' + 10),
            b'A'..=b'F' => Some(c - b'A' + 10),
            _ => None,
        }
    };
    for pair in b.chunks(2) {
        let hi = val(*pair.first()?)?;
        let lo = val(*pair.get(1)?)?;
        out.push(hi * 16 + lo);
    }
    Some(out)
}

fn prio(c: i64) -> Option<u8> {
    match c {
        13 => Some(5),
        11 => Some(4),
        10 => Some(3),
        12 => Some(2),
        0 => Some(1),
        _ => None,
    }
}

fn route(ext: &str, maxb: u64, d: &[u8]) -> String {
    let given = ext != "-";
    let norm = ext.trim().trim_start_matches('.').to_ascii_lowercase();
    let mut flags: Vec<&str> = Vec::new();
    let exit;
    let exec = [&b"MZ"[..], b"\x7fELF", b"\xcf\xfa\xed\xfe", b"\xfe\xed\xfa\xcf", b"\xce\xfa\xed\xfe", b"\xfe\xed\xfa\xce"];
    if d.is_empty() {
        exit = 12;
        flags.push("EMPTY_INPUT_FAIL_CLOSED");
    } else if (d.len() as u64) > maxb {
        exit = 12;
        flags.push("INPUT_SIZE_CAP_EXCEEDED");
    } else if exec.iter().any(|m| d.starts_with(m)) {
        exit = 13;
        flags.push("EXECUTABLE_BINARY_BLOCKED");
        if given {
            flags.push("EXTENSION_MAGIC_MISMATCH");
        }
    } else if d.starts_with(b"AutoCAD Binary DXF") {
        exit = 12;
        flags.push("UNSUPPORTED_OR_REJECTED_MAGIC:DXF_BINARY");
        if given && norm == "dxf" {
            flags.push("EXTENSION_MAGIC_MISMATCH");
        }
    } else {
        exit = 12;
        flags.push("UNSUPPORTED_OR_REJECTED_MAGIC:UNKNOWN");
    }
    flags.sort_unstable();
    format!("{} {}", exit, if flags.is_empty() { "-".to_string() } else { flags.join(",") })
}

fn run(line: &str) -> String {
    let p: Vec<&str> = line.split_whitespace().collect();
    let Some((cmd, a)) = p.split_first() else { return "ERR SYNTAX".into() };
    match *cmd {
        "LATTICE" | "LATTICE_FOLD" => {
            if (*cmd == "LATTICE" && a.len() != 2) || a.is_empty() {
                return "ERR SYNTAX".into();
            }
            let mut v = Vec::new();
            for x in a {
                match x.parse::<i64>() {
                    Ok(n) => v.push(n),
                    Err(_) => return "ERR SYNTAX".into(),
                }
            }
            let mut cur = match v.first() {
                Some(c) if prio(*c).is_some() => *c,
                _ => return "ERR RANGE".into(),
            };
            for &x in v.iter().skip(1) {
                let (Some(px), Some(pc)) = (prio(x), prio(cur)) else { return "ERR RANGE".into() };
                if px > pc {
                    cur = x;
                }
            }
            format!("OK {cur}")
        }
        "BLIND_CODE" => {
            let [h] = a else { return "ERR SYNTAX".into() };
            let Some(b) = hex(h) else { return "ERR SYNTAX".into() };
            let ok = !b.is_empty()
                && b.len() <= 96
                && b.iter().all(|c| c.is_ascii_uppercase() || c.is_ascii_digit() || matches!(c, b'_' | b'.' | b':' | b'/' | b'-'));
            if ok { "OK VALID" } else { "OK INVALID" }.into()
        }
        "M3" => {
            let [h] = a else { return "ERR SYNTAX".into() };
            let Some(b) = hex(h) else { return "ERR SYNTAX".into() };
            match std::str::from_utf8(&b) {
                Ok(s) => format!("OK {}", m3(s)),
                Err(_) => "ERR UTF8".into(),
            }
        }
        "ROUTE" => {
            let [ext, mb, h] = a else { return "ERR SYNTAX".into() };
            let Ok(maxb) = mb.parse::<i64>() else { return "ERR SYNTAX".into() };
            let Some(d) = hex(h) else { return "ERR SYNTAX".into() };
            if !(1..=268_435_456).contains(&maxb) {
                return "ERR RANGE".into();
            }
            format!("OK {}", route(ext, maxb as u64, &d))
        }
        _ => "ERR UNKNOWN_CMD".into(),
    }
}

fn main() {
    let stdin = io::stdin();
    let mut out = io::stdout().lock();
    for line in stdin.lock().lines() {
        let Ok(line) = line else { break };
        if writeln!(out, "{}", run(&line)).is_err() {
            break;
        }
    }
}
