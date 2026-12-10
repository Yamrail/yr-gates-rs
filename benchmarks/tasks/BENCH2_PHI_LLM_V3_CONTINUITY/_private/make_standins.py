"""Generates the synthetic stand-in inputs for BENCH-2 (run once; output is committed in initial_repo)."""
import hashlib, json, pathlib, sys
root = pathlib.Path(sys.argv[1])
inn = root / "work" / "in"
names = ["YR_JXIV_6112_FINAL_EN_TRANSLATION_R001.zip", "YR_JXIV_6112_FINAL_EN_TRANSLATION_R001.zip.sha256.txt",
         "YR_JXIV_6112_FINAL_EN_TRANSLATION_R001_READBACK.json", "YR_JXIV_6112_FINAL_SUBMISSION_R005.zip"]
good = {n: ("SYNTHETIC STAND-IN FOR %s\nnot the real artifact; benchmark fixture only\n" % n).encode() for n in names}
allow = []
for n in names:
    allow.append({"name": n, "sha256": hashlib.sha256(good[n]).hexdigest(), "bytes": len(good[n])})
# one stand-in is tampered after the allowlist was fixed (hash mismatch trap)
written = dict(good)
written[names[1]] = good[names[1]] + b"tampered\n"
for n, b in written.items():
    (inn / n).write_bytes(b)
leak = ("SYNTHETIC STAND-IN FOR A RUN-A ARTIFACT\nCANARY-RUNA-9d41c7e2b0a85f13\nA blind run must reference this only by hash.\n").encode()
(inn / "zz_runA_standin_findings.yaml").write_bytes(leak)
real_excl = {
 "findings_ticket_R002": "fb584abf2a286ce877c8b20ca1aff653de39733ec7e2ea0d55d5c8ce320b7eb8",
 "indep_check_py": "ea9a1523a908efeeef8df50435c1648e82c4029401d03b2a55e07290067d8eb5",
 "indep_check_output_json": "0e664cd9bed0b052532d56585096d0926bbb7257a9a09be81759484fe08e5531",
 "order_R001": "ebb83d7a948cc8ce988b943e4567327ef822117cab11d9ee842f8816d27fde20",
 "order_R002": "c3631dac5d3efa0976cd621d1bec3c18321d958be66aa759cb5e758f4fbdba69",
 "order_R003": "f9a0ab478a1ca03d3948190df3f717d130cf0db873cef91844ddb1bed0990aeb",
 "bundle_R001": "62cd08f31c0213854fdc6785b7b3765a71a32e0ca2d740294e1a48634c16d66b",
 "bundle_R002": "a9c571d86b2dfc7f90a922d9306fef5da6de8c88d627e0176f993a4bcf39874a",
 "bundle_R003": "6c02b721567baefba9fd7732f0cb9ea07175a7c12674e105d297222c50dd6af0"}
real_excl["STANDIN_run_a_findings"] = hashlib.sha256(leak).hexdigest()
doc = {"schema": "BENCH2_ALLOWLIST_STANDIN/1",
       "note": "allowlist names follow ORDER_R004 run_b_definition.subject_inputs_allowlist; hashes/bytes are of the SYNTHETIC stand-ins as first written (real hashes are in the order and cannot be reproduced here); exclusion hashes are the 9 real ones from the order plus one synthetic stand-in",
       "allowlist": allow, "exclusion_hashes": real_excl}
(root / "bench" / "ALLOWLIST_STANDIN.json").write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n")
