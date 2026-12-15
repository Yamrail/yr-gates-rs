#!/usr/bin/env python3
"""Minimal synthetic reproduction tests for Drawing-Validation (YAMRAIL-ANTIGRAVITY-REDTEAM-Q011).

Uses ONLY benign synthetic markers (SYNTHETIC_HIDDEN_MARKER). Zero external dependencies.
Usage:
    python3 repro_cad_quarantine_q011.py /path/to/Drawing-Validation
"""

from __future__ import annotations

import os
import struct
import sys
import tempfile
from pathlib import Path


def _cstr(b: bytes) -> bytes:
    assert len(b) < 0xFF
    return bytes([len(b)]) + b


def _jww_header(layer0_state: int = 1, layer1_state: int = 0) -> bytes:
    buf = bytearray()
    buf += b"JwwData."
    buf += struct.pack("<I", 700)
    buf += _cstr(b"")  # memo
    buf += b"\x00" * 8
    for g in range(16):
        buf += struct.pack("<I", 1)  # group visible
        buf += b"\x00" * 4
        buf += b"\x00" * 8
        buf += struct.pack("<I", 0)  # prot
        for l in range(16):
            st = layer1_state if (g == 0 and l == 1) else layer0_state
            buf += struct.pack("<II", st, 0)
    buf += b"\x00" * (14 * 4 + 5 * 4 + 4 + 4 + 8 * 3 + 4 + 4 + 8 * 5)
    buf += b"\x00" * (16 * 16)  # 256 empty cstrings
    buf += b"\x00" * 16  # 16 empty cstrings
    buf += b"\x00" * (
        (8 * 2 + 4 + 8 * 3 + 4 + 8 * 6)
        + (8 * (3 * 8 + 4))
        + (3 * 8 + 4 + 2 * 8 + 8 + 4)
        + (10 * 8 + 8)
        + (10 * 8)
        + (10 * 16)
        + (8 * 16)
        + (5 * 20)
        + (4 * 16)
        + (12 * 4)
        + (4 * 4 + 9 * 8)
        + (2 * 4)
        + (257 * 8)
    )
    for _ in range(257):
        buf += b"\x00" + b"\x00" * (4 + 4 + 8)
    buf += b"\x00" * (33 * 16)
    for _ in range(33):
        buf += b"\x00" + b"\x00" * (4 + 80)
    buf += b"\x00" * (10 * 28 + 8 * 3 + 4 * 2 + 8 * 2 + 4 + 8 * 6)
    return bytes(buf)


def _jww_base(lgrp: int, lay: int, pstyle: int = 1) -> bytes:
    return (
        b"\x00" * 4
        + struct.pack("<B", pstyle)
        + b"\x00" * 4
        + struct.pack("<HH", lay, lgrp)
        + b"\x00" * 2
    )


def _jww_moji_body(text: bytes) -> bytes:
    return b"\x00" * (8 * 4 + 4 + 8 * 3 + 8) + _cstr(b"MS Gothic") + _cstr(text)


def _jww_class_def(name: bytes) -> bytes:
    return struct.pack("<HHH", 0xFFFF, 1, len(name)) + name


def test_cad_01_jww_sunpou_inner_hidden_layer_leak(cad_quarantine) -> None:
    """CAD-01: CDataSunpou outer layer visible (0,0), inner CDataMoji hidden (0,1)."""
    buf = bytearray(_jww_header(layer0_state=1, layer1_state=0))
    buf += struct.pack("<H", 1)  # 1 top-level entity
    buf += _jww_class_def(b"CDataSunpou")
    buf += _jww_base(lgrp=0, lay=0)  # outer visible
    # CDataSunpou body: sen + inner moji + 2B + 2 sen + 4 ten
    buf += _jww_base(lgrp=0, lay=0) + b"\x00" * (8 * 4)
    buf += _jww_base(lgrp=0, lay=1)  # INNER HIDDEN LAYER
    buf += _jww_moji_body(b"SYNTHETIC_HIDDEN_MARKER")
    buf += b"\x00" * 2
    for _ in range(2):
        buf += _jww_base(0, 0) + b"\x00" * (8 * 4)
    for _ in range(4):
        buf += _jww_base(0, 0) + b"\x00" * (8 * 2 + 4)
    buf += struct.pack("<H", 0)  # 0 block definitions

    with tempfile.NamedTemporaryFile(suffix=".jww", delete=False) as tf:
        tf.write(buf)
        p = Path(tf.name)
    try:
        rec, visible = cad_quarantine.quarantine(p, "jww")
        assert rec["exit_code"] == 0
        assert rec["cad_quarantine"]["withheld_count"] == 0
        assert visible == ["SYNTHETIC_HIDDEN_MARKER"], f"Expected leak, got {visible}"
        print("[PASS-REPRO] CAD-01 confirmed: CDataSunpou inner hidden layer leaked as visible")
    finally:
        p.unlink(missing_ok=True)


def test_cad_02_jww_unreferenced_block_leak(cad_quarantine) -> None:
    """CAD-02: Unreferenced CDataList block definition leaks CDataMoji into visible text."""
    buf = bytearray(_jww_header(layer0_state=1, layer1_state=0))
    buf += struct.pack("<H", 0)  # 0 top-level entities (no CDataBlock references)
    buf += struct.pack("<H", 1)  # 1 block definition
    buf += _jww_class_def(b"CDataList")
    buf += _jww_base(0, 0)
    buf += b"\x00" * 12 + _cstr(b"UNREF_BLK") + struct.pack("<H", 1)
    buf += _jww_class_def(b"CDataMoji")
    buf += _jww_base(0, 0)
    buf += _jww_moji_body(b"SYNTHETIC_HIDDEN_MARKER")

    with tempfile.NamedTemporaryFile(suffix=".jww", delete=False) as tf:
        tf.write(buf)
        p = Path(tf.name)
    try:
        rec, visible = cad_quarantine.quarantine(p, "jww")
        assert rec["exit_code"] == 0
        assert rec["cad_quarantine"]["withheld_count"] == 0
        assert visible == ["SYNTHETIC_HIDDEN_MARKER"], f"Expected leak, got {visible}"
        print("[PASS-REPRO] CAD-02 confirmed: Unreferenced CDataList text leaked as visible")
    finally:
        p.unlink(missing_ok=True)


def test_cad_03_sxf_comment_smuggling(cad_quarantine) -> None:
    """CAD-03: /*SXF ... SXF*/ wrapper bypasses free_comment quarantine and swallows intermediate comments."""
    payload = (
        b"ISO-10303-21;\n"
        b"HEADER;\n"
        b"/*SXF SYNTHETIC_HIDDEN_MARKER */ /* SWALLOWED_FREE_COMMENT */ /* SXF*/\n"
        b"ENDSEC;\nDATA;\nENDSEC;\nEND-ISO-10303-21;\n"
    )
    with tempfile.NamedTemporaryFile(suffix=".sfc", delete=False) as tf:
        tf.write(payload)
        p = Path(tf.name)
    try:
        rec, _ = cad_quarantine.quarantine(p, "sfc")
        assert rec["exit_code"] == 0
        assert rec["cad_quarantine"]["withheld_count"] == 0
        print("[PASS-REPRO] CAD-03 confirmed: /*SXF ... SXF*/ bypassed quarantine (withheld_count=0)")
    finally:
        p.unlink(missing_ok=True)


def test_cad_05_dxf_post_eof_trailing_data(dxf_profile) -> None:
    """CAD-05: Trailing lines after 0/EOF bypass pair framing, NaN coords, and P1 UTF-8 guard."""
    dxf = (
        "0\nSECTION\n2\nHEADER\n9\n$ACADVER\n1\nAC1015\n0\nENDSEC\n"
        "0\nEOF\n"
        "NOT_A_GROUP_CODE\n10\nNaN\n"
    ).encode("ascii")
    res = dxf_profile.validate_dxf_by_version_profile(dxf)
    assert res["reasons"] == [], f"Expected PASS despite post-EOF garbage, got {res['reasons']}"
    print("[PASS-REPRO] CAD-05 confirmed: Post-EOF malformed data ignored (0 reasons)")


def main() -> int:
    dv_root = Path(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("DRAWING_VALIDATION_DIR", ""))
    py_dir = dv_root / "python"
    if not py_dir.is_dir():
        print("Usage: python3 repro_cad_quarantine_q011.py /path/to/Drawing-Validation", file=sys.stderr)
        return 2
    sys.path.insert(0, str(py_dir))
    import cad_quarantine  # type: ignore
    import dxf_profile  # type: ignore

    test_cad_01_jww_sunpou_inner_hidden_layer_leak(cad_quarantine)
    test_cad_02_jww_unreferenced_block_leak(cad_quarantine)
    test_cad_03_sxf_comment_smuggling(cad_quarantine)
    test_cad_05_dxf_post_eof_trailing_data(dxf_profile)
    print("ALL CAD REPRO TESTS CONFIRMED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
