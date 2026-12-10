#!/bin/sh
# Banned-construct and hygiene audit. Prints hit counts; exits 1 on any hit.
cd "$(dirname "$0")/.." || exit 2
fail=0
for pat in '\bunsafe\b' '\.unwrap\(\)' '\.expect\(' 'panic!\(' 'todo!\(' 'unimplemented!\('; do
  n=$(grep -rnE "$pat" src tests Cargo.toml 2>/dev/null | wc -l | tr -d ' ')
  echo "banned $pat : $n hits"
  [ "$n" != "0" ] && { grep -rnE "$pat" src tests Cargo.toml; fail=1; }
done
deps=$(sed -n '/^\[dependencies\]/,/^\[/p' Cargo.toml | grep -vE '^\[|^$|^#' | wc -l | tr -d ' ')
echo "external crates in Cargo.toml : $deps"; [ "$deps" != "0" ] && fail=1
ffi=$(grep -rnE 'extern "C"|#\[link|libc::|std::ffi' src tests | wc -l | tr -d ' ')
echo "ffi constructs : $ffi"; [ "$ffi" != "0" ] && fail=1
oc=$(grep -c 'overflow-checks = true' Cargo.toml)
echo "overflow-checks=true entries : $oc"; [ "$oc" -lt 2 ] && fail=1
hy=$(grep -rniE 'C:\\Users|/Users/|siden|ghp_|sk-[A-Za-z0-9]{10}|BEGIN (RSA|PRIVATE)|password\s*=' src tests artifacts README.md Cargo.toml 2>/dev/null | wc -l | tr -d ' ')
echo "host-path/secret hygiene hits (src, tests, artifacts, README) : $hy"; [ "$hy" != "0" ] && { grep -rniE 'C:\\Users|/Users/|siden|ghp_|sk-[A-Za-z0-9]{10}|BEGIN (RSA|PRIVATE)|password\s*=' src tests artifacts README.md Cargo.toml; fail=1; }
[ $fail = 0 ] && echo "AUDIT PASS" || echo "AUDIT FAIL"
exit $fail
