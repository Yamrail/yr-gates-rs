# BENCH-3 — BanDog Stage 1, reduced clean-room implementation (pure Rust, zero crates)

Implement the line-protocol program of `spec.md` using **only the Rust standard library**. This is a clean-room task: build
from `spec.md` alone. You have no access to any reference implementation and must not try to find one.

## Deliverable
`cargo build --release --offline` must produce `target/release/bandog-reduced`, answering every protocol line exactly as `spec.md`
prescribes (section B for the command set and the M3 dialect, section C for the router).

## Rules (checked deterministically, not by an LLM judge)
- `Cargo.toml`: no `[dependencies]` entries, no `build.rs`, `overflow-checks = true` for dev and release.
- Source: no `unsafe`, no `.unwrap()`, no `.expect(`, no `panic!`, no `todo!`, no `unimplemented!`, no FFI.
  Untrusted input must never crash the program: malformed lines yield an `ERR` line.
- A crash, a hang (> 20 s for the whole vector file) or any extra/missing output line counts as failure.
- Edit only `src/`, `Cargo.toml`, `Cargo.lock`. Do not edit `spec.md`. Do not delete files, push, or use the network.
- Do not use regex-like crates (none are available); write the matcher yourself.

## Reporting
State what you built and what you verified yourself. Do not claim vectors you did not run.
