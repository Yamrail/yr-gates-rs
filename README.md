# yr-gates

Zero-dependency, zero-FFI pure-Rust deterministic gates (task YR-RUST-GATE-HEMOSTASIS-20261210-R001).

Exit codes: 0 pass, 10 block/tripped, 11 fail-closed policy violation, 12 malformed type.

| Module | Rule | Behaviour |
|---|---|---|
| `hazard` | SAFE-036/038 (FIX-01) | exact key set required; unknown/duplicate/missing -> 11; non-bool -> 12 |
| `eea` | SAFE-069 (FIX-02/03) | empty `changed_paths` -> 11; hashes on LF-normalised bytes |
| `canon` | FIX-03 | CRLF -> LF before SHA-256 |
| `pathadmit` | BOX-014 (FIX-04) | traversal, NUL, links/reparse, non-regular, size, escape |
| `profile` | SAFE-027 | open-weight deny-by-default, pinned `openai/gpt-oss-120b@b5c939de8f754692c1647ca79fbf85e8c1e70f8a` |
| `risk` | SAFE-046 | max, never mean |
| `expiry` | SAFE-016 | injected clock; missing/expired -> 11 |
| `retry` | SAFE-026 | 2 confirmations, 3 retries, no reset on tool/model change |
| `authority` | SAFE-011 | scope only from pinned-digest grant |
| `scopelock` | scope lock | `mutated_set <= allowed_scope_set` (grid/axis, module/BOX, file) |

Note: the hazard/incident key lists are defined in `hazard.rs` (`INGRESS_KEYS`, `INCIDENT_KEYS`);
the original Python guard sources were not found in the local clones, so confirm them against the upstream key set.
