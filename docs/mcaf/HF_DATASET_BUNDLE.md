# Hugging Face dataset bundle (`Yamrail/mcaf-fleet-benchmark`)

This page describes how the dataset bundle published at <https://huggingface.co/datasets/YamRail/mcaf-fleet-benchmark> relates to this repository. The bundle is a mirror: if the two differ, this repository (tag `v0.1.0-fleet-jxiv-freeze`) governs.

## Scope
The bundle exports the `/Fleet` layer (MCAF, `mcaf-router`) evidence: 10,698 parity vectors, 36 adversarial probes, 96 trial summaries and 36 replay scenarios, with a Python reference harness (standard library only). `/BanDog` is an upstream layer and is not evaluated; the frozen `/Gate` paths (`src/`, `tests/`, `Cargo.toml`, `Cargo.lock`, `tools/`) are unchanged relative to `9a960a8`.

## Prerequisites
- Python 3, standard library only (`python -I harness/build_hf_dataset.py`).
- A checkout containing the committed artifacts that the builder reads: `mcaf-router/tests/golden/`, `harness/mcaf_sim/`, `docs/mcaf/fleet_replay_3tier.json` and `artifacts/ablation_runs/`.
- No network access and no API call is made (0 API calls).
- The Rust crate (`mcaf-router`) is not needed to build the bundle; re-running claims C-02 and C-03 needs `cargo`.

## Build
```bash
python -I harness/build_hf_dataset.py     # writes dist/hf_dataset/ (the directory is removed and recreated)
```
The builder writes `data/` (the four JSON Lines files and `data/configs/`) and `harness/reference/`. `README.md`, `CLAIMS_EVIDENCE_MAP.md`, `GLOSSARY_EN_JA.md`, `harness/run_local_eval.py`, `harness/model_swap_example.yaml` and `SHA256SUMS.txt` are written by hand and are not produced by the builder.

## Integrity
`SHA256SUMS.txt` in the bundle lists the SHA-256 of 16 files (every file except `SHA256SUMS.txt` and `.gitattributes`; `LICENSE` is included), byte for byte as stored in the dataset repository (LF line endings). From the bundle root run `sha256sum -c SHA256SUMS.txt`; on a working tree converted to CRLF by `core.autocrlf`, compare `git show HEAD:<path> | sha256sum` instead.

## Verification record
The original test runs of the `/Fleet` suites: environment not recorded. Re-run on 2026-12-14 from a scratch export of commit `005e1ca` (no file under `mcaf-router/` or `harness/mcaf_sim/` differs from commit `0192142`) on Windows 11 Pro 10.0.26300, rustc 1.100.1, cargo 1.100.1, Python 3.12.10: `cargo test` 40 passed (7 in `falsification_8358488` + 33 in `parity_and_redteam`), Python falsification checks 15/15, red-team tests 39/39, edge cases 407/407. The exhaustive exploration of claim C-03 was not re-run. Not checked in this revision: the current state of the remote repositories, the Jxiv site (no Jxiv identifier is recorded in the repository), and the PDF files of the manuscripts.

The builder `harness/build_hf_dataset.py` is in commit `005e1ca`; a re-run on a scratch copy reproduced the 10 generated files byte for byte (Python 3.12.10, Windows).

## Limitations
- Measurements cover three tasks at temperature 0 on named checkpoints and one provider route each; repetitions are near-deterministic replays, not independent samples. The T2 comparison is N=1 and is not pooled. There is no Tier 1 data and no per-tier safety rate.
- Only the suites `fingerprint`, `sha_hmac` and `router_step` of the parity vectors are replayed by the bundled harness.
- License: GNU General Public License v3.0 (`LICENSE` in this repository, from tag `v0.1.0-fleet-docs.1`; the dataset card sets `license: gpl-3.0`). GPL-3.0 applies to the code and documents written by the author; third-party quotations and reference data remain under the licenses and copyrights of their original authors. The tag `v0.1.0-fleet-jxiv-freeze` does not contain the `LICENSE` file.
- Not peer reviewed. Model-specific findings can have a short shelf life (Queen & Zou, 2026, arXiv:2612.14811); re-run before relying on them for a different checkpoint.
