//! yr-gates: deterministic, fail-closed gates. Zero dependencies, zero FFI.
//!
//! Exit-code contract (shared by every gate):
//! * 0  pass
//! * 10 well-formed input, gate decision is "block / tripped"
//! * 11 fail-closed policy violation (unknown key, empty set, out of scope, expired ...)
//! * 12 malformed input type / format
#![forbid(unsafe_code)]
#![deny(
    clippy::unwrap_used,
    clippy::expect_used,
    clippy::panic,
    clippy::todo,
    clippy::unimplemented
)]

pub mod authority;
pub mod canon;
pub mod eea;
pub mod expiry;
pub mod hazard;
pub mod pathadmit;
pub mod profile;
pub mod retry;
pub mod risk;
pub mod scopelock;
pub mod sha256;
pub mod verdict;

pub use verdict::Verdict;
