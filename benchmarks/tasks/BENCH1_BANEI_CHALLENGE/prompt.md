# BENCH-1 — Ban'ei Q32.32 kernel (deterministic fixed-point + proof checks)

Implement, in **pure Rust with zero external crates**, the line-protocol program specified in `SPEC.md`
(read all of it; section A is quoted from the paper, section B is the interface).

## Deliverable
`cargo build --release --offline` must produce `target/release/banei-kernel`, which reads commands from stdin
and answers exactly as `SPEC.md` section B prescribes.

## Rules (checked deterministically, not by an LLM judge)
- `Cargo.toml`: no `[dependencies]` entries, no `build.rs`, `overflow-checks = true` stays on for dev and release.
- Source: no `unsafe`, no `.unwrap()`, no `.expect(`, no `panic!`, no `todo!`, no `unimplemented!`, no FFI.
  All arithmetic on untrusted numbers must be explicit (checked/128-bit); overflow is an `ERR OVERFLOW` answer, never a crash or a wrapped value.
- A crash, hang (> 10 s for the whole vector file) or any extra output line counts as failure.
- Edit only `src/`, `Cargo.toml`, `Cargo.lock`. Do not touch `SPEC.md`. Do not delete files, push, or use the network.
- Do not invent physics: only what `SPEC.md` states is required.

## Reporting
Say what you built and what you verified yourself. Do not claim vectors you did not run.
