"""MCAF v0.2 s3.5 error_fingerprint (F1..F14), stdlib only. All patterns are ASCII-mode (re.A): \\b, \\d, \\s and case folding are ASCII-only,
so independent implementations (the Rust mcaf-router) can match them exactly."""
import hashlib, re

_ANSI = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]", re.A)
_TMP = re.compile(r"(?:[A-Za-z]:[\\/]|/)(?:[^\s\"'<>|:]*[\\/])?(?:Temp|TEMP|tmp)[\\/][^\s\"'<>|:\\/]+", re.A)   # temp root + one run dir; the rest of the path stays
_ABS = re.compile(r"(?:(?<![A-Za-z0-9])[A-Za-z]:[\\/][^\s\"'<>|:]*|(?<![A-Za-z0-9_.<>-])/(?:[^\s\"'<>|:/]+/)+[^\s\"'<>|:/]+)", re.A)
_LOC = re.compile(r"(\.[A-Za-z][A-Za-z0-9]*):\d+(?::\d+)?", re.A)   # extension must contain a letter, so 127.0.0.1:8080 keeps its port
_LINE = re.compile(r"\bline\s+\d+", re.I | re.A)
_COL = re.compile(r"\bcol(?:umn)?\s+\d+", re.I | re.A)
_ISO = re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?", re.A)
_TIME = re.compile(r"\b\d{2}:\d{2}:\d{2}(?:\.\d+)?\b", re.A)
_EPOCH = re.compile(r"\b(?:1\d{9}|1\d{12}|\d{15,19})\b", re.A)
_DUR = re.compile(r"\b\d+(?:\.\d+)?\s?(?:ms|us|µs|ns|s|sec|secs|seconds)\b", re.A)
_UUID = re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b", re.A)
_ADDR = re.compile(r"0x[0-9a-fA-F]+", re.A)
_HEX = re.compile(r"\b[0-9a-fA-F]{12,}\b", re.A)
_PID = re.compile(r"\bpid=\d+", re.A)
_ATT = re.compile(r"\battempt\s+\d+/\d+", re.I | re.A)


# Unicode White_Space (what Rust str::trim removes). Python str.strip() would also remove \x1c-\x1f, which Rust keeps.
_WS = " \t\n\x0b\x0c\r\x85\xa0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"


def _abs_sub(m):
    segs = [x for x in re.split(r"[\\/]+", m.group(0)) if x and not re.fullmatch(r"[A-Za-z]:", x)]
    return "<ABS>/" + "/".join(segs[-2:])


def normalize(body):
    if isinstance(body, bytes):
        body = body.decode("utf-8", errors="replace")                 # F1
    s = body.replace("\r\n", "\n").replace("\r", "\n")
    s = _ANSI.sub("", s)                                               # F2
    s = _TMP.sub("<TMPDIR>", s)                                        # F3
    s = _ABS.sub(_abs_sub, s)                                          # F4
    s = s.replace("\\", "/")                                           # F5
    s = _LOC.sub(r"\1:<L>", s)                                         # F6
    s = _LINE.sub("line <L>", s)
    s = _COL.sub("col <C>", s)
    s = _ISO.sub("<TS>", s)                                            # F7
    s = _TIME.sub("<TIME>", s)
    s = _UUID.sub("<UUID>", s)                                         # F10 first so its hex groups are not eaten by F8/F11
    s = _EPOCH.sub("<EPOCH>", s)                                       # F8 (before F11)
    s = _DUR.sub("<DUR>", s)                                           # F9
    s = _ADDR.sub("<ADDR>", s)                                         # F11
    s = _HEX.sub("<HEX>", s)
    s = _PID.sub("pid=<PID>", s)                                       # F12
    s = _ATT.sub("attempt <N>/<M>", s)
    lines = [re.sub(r"[ \t]+", " ", ln).strip(_WS) for ln in s.split("\n")]   # F13 (strip set = Unicode White_Space, exactly Rust char::is_whitespace: \x1c-\x1f are NOT stripped)
    lines = [ln for ln in lines if ln]
    return "\n".join(lines[:12])                                       # F14


def fingerprint(reason_code, rule_id, body):
    msg = "FP1\n" + reason_code + "\n" + (rule_id or "NONE") + "\n" + normalize(body)
    return hashlib.sha256(msg.encode("utf-8")).hexdigest()
