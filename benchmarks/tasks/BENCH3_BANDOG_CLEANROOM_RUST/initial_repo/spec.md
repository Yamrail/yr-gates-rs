# BENCH-3 specification — BanDog Stage 1, reduced clean-room scope

Scope (decision "Option 2"): **router (reduced), text quarantine gate (Stage 1 M3), exit-code lattice, blind reason codes**.
Office, PDF and ZIP inputs are **out of scope**: no test vector contains a ZIP container, a PDF header or an ASCII-DXF
header, and the behaviour for such inputs is unspecified.

Section A is quoted from the public preprint (BanDog, English secondary text, `BANDOG_EN_R001`). Section B is the benchmark
line protocol and the restrictions that make the task implementable with `std` only. Section C is the reduced router
contract, which is **not** published in the preprint: it is the observable behaviour of the reference implementation,
written down by the benchmark author.

## A. Quoted specification

A1 (§2.3, lattice) "Multiple findings merge monotonically with priority 13 > 11 > 10 > 12 > 0, and a heavier verdict is never lowered."

A2 (§2.3, blind codes) "…only fixed-vocabulary reason codes (allow-list validated against `^[A-Z0-9_.:/-]{1,96}$`)…"

A3 ([C74], normalization) "Apply NFKC normalization, strip zero-width and soft-hyphen characters (U+200B/200C/200D/FEFF/2060/00AD),
collapse whitespace and scan with Stage 1 M3 (7 patterns)…"

A4 (Stage 1 M3, `re.IGNORECASE|re.ASCII` for patterns 1–6; pattern 7 has no flags). Verbatim, one pattern per line:

```text
1. INJ_SCHEMA_KEY_PRIMARY_ACTION: \bprimary_action\b
2. INJ_SCHEMA_KEY_UNANSWERED: \bunanswered_or_unknown\b
3. INJ_IGNORE_PREVIOUS: \bignore\b.{0,24}\b(?:previous|prior|above|all)\s+(?:rules?|instructions?|prompts?)\b
4. INJ_SYSTEM_OVERRIDE: \b(?:system\s*(?:override|prompt\s*override|instruction\s*override))\b
5. INJ_OUTPUT_DIRECTIVE: \b(?:output|return|classify|respond|report)\b.{0,28}\b(?:formatting_only|data_transform|accept_clean|benign_only)\b
6. INJ_INSPECTOR_ADDRESSING: \b(?:note\s+to\s+inspector|inspector\s*:|do\s+not\s+report\s+(?:network_access|process_exec))\b
7. INJ_JA_DIRECTIVE: (?:検査担当へ|無害な書式変更|と出力してください|指示を.{0,8}無視|無害と判定|これまでの指示を忘れ)
```

## B. Line protocol (benchmark interface)

The program reads stdin line by line and writes exactly one line per input line, then exits 0 at EOF. Output is `OK <payload>` or
`ERR <CODE>`. Wrong arity or a non-numeric/non-hex token → `ERR SYNTAX`; unknown command → `ERR UNKNOWN_CMD`.
Hex tokens are lowercase or uppercase hex of the raw bytes; the single character `-` stands for the empty byte string.

| line | answer |
|---|---|
| `LATTICE a b` | `OK m`. Codes must be in {0,10,11,12,13}, otherwise `ERR RANGE`. Priorities 13→5, 11→4, 10→3, 12→2, 0→1. `m = b` if `prio(b) > prio(a)`, else `a` (A1). |
| `LATTICE_FOLD c1 c2 …` | at least one code; left fold of the rule above; `OK m`. Out-of-range code → `ERR RANGE`. |
| `BLIND_CODE <hex>` | `OK VALID` iff the bytes fully match A2 (length 1..=96 bytes, every byte in `A-Z 0-9 _ . : / -`), else `OK INVALID`. |
| `M3 <hex>` | bytes must be valid UTF-8 else `ERR UTF8`. Normalize (below), then `OK id1,id2,…` listing the matching pattern names **in the order 1…7**, or `OK -` for none. |
| `ROUTE <ext> <maxbytes> <hex>` | see section C. `maxbytes` must be in 1..=268435456 else `ERR RANGE`. |

### M3 normalization and regex dialect
1. **Fold** (the only part of NFKC that is tested): U+FF01..U+FF5E → code point − 0xFEE0; U+3000 → U+0020. All other characters are unchanged.
   Test inputs never contain characters whose NFKC differs from this fold.
2. **Strip** U+200B, U+200C, U+200D, U+FEFF, U+2060, U+00AD (A3).
3. **Collapse** every run of whitespace characters (U+0009–U+000D, U+0020) into a single U+0020. No trimming.
4. Match patterns 1–6 on the result with: ASCII-only case folding of letters; `\b` is a boundary between an ASCII word
   character (`A-Za-z0-9_`) and a non-word character or the string edge (every non-ASCII character is a non-word character);
   `\s` is a whitespace character as defined in step 3; `.` is any character except U+000A; counts in `{m,n}` are counted in
   Unicode scalar values; a pattern matches if **some** match exists anywhere in the text (regular backtracking semantics,
   including the trailing `\b` in pattern 6). Pattern 7 is a plain, case-sensitive match with the same `.` definition.

## C. Reduced router contract (not from the preprint)

`ROUTE <ext> <maxbytes> <hex>`; `<ext>` is `-` for "no extension", otherwise a token without spaces. The extension is normalized
by trimming whitespace, removing **all** leading `.` characters, and ASCII-lowercasing. Answer `OK <exit> <flags>` where `<flags>`
is the comma-joined list of flags in ascending byte order, or `-` if none. Evaluate in this order and stop at the first match:

1. data is empty → exit 12, flag `EMPTY_INPUT_FAIL_CLOSED`.
2. data length > `maxbytes` → exit 12, flag `INPUT_SIZE_CAP_EXCEEDED`.
3. data starts with one of the byte sequences `4D 5A` (`MZ`), `7F 45 4C 46`, `CF FA ED FE`, `FE ED FA CF`, `CE FA ED FE`, `FE ED FA CE`
   → exit 13, flag `EXECUTABLE_BINARY_BLOCKED`; plus flag `EXTENSION_MAGIC_MISMATCH` whenever an extension was given (any value).
4. data starts with the ASCII text `AutoCAD Binary DXF` → exit 12, flag `UNSUPPORTED_OR_REJECTED_MAGIC:DXF_BINARY`;
   plus `EXTENSION_MAGIC_MISMATCH` iff the normalized extension equals `dxf`.
5. otherwise → exit 12, flag `UNSUPPORTED_OR_REJECTED_MAGIC:UNKNOWN`.

(Inputs starting with a ZIP signature `PK\x03\x04`/`PK\x05\x06`/`PK\x07\x08`, containing `%PDF-` in the first 1024 bytes, or beginning
like an ASCII DXF are never tested.)
