#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""506_advance_r24_gates.py -- advance all lint/gate constants after R23 remediation.

New locked state (measured from code/504 output, not assumed):
    abstract 349 / 350, body 3987 / 4000, numeric multiset 3965, refs 50, display 8
New declared numeric retirement (SET-wise, all from P0-4 audit-path removal):
    {"0.312", "314", "342", "350", "351", "494", "495", "118"}
New canon chain: canon_r24(canon_r23(...canon_r19(pre))) in 465/467/469.

Idempotent: every replacement is counted; already-advanced files are skipped.
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

def read(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()

def write(p, s):
    tmp = p + ".r24tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(s)
    os.replace(tmp, p)

def rep(s, old, new, label, expected=None):
    n = s.count(old)
    if n == 0:
        if expected is not None and expected != 0:
            # idempotent only if new already present
            assert new in s, f"{label}: old gone but new absent"
        print("  [SKIP]", label)
        return s
    if expected is not None:
        assert n == expected, f"{label}: expected {expected}, found {n}"
    print(f"  [EDIT] {label} x{n}")
    return s.replace(old, new)

OLD_RETIRED = 'RETIRED = {"229", "345", "34", "0.364", "0.0043", "0.0086"}'
NEW_RETIRED = ('RETIRED = {"229", "345", "34", "0.364", "0.0043", "0.0086", '
               '"0.312", "314", "342", "350", "351", "494", "495", "118"}')

COUNT_GATES = [
    "457_p0_2_verify.py", "463_x1x6_verify.py", "465_p0p1p2_verify.py",
    "467_y1y4_verify.py", "469_z1z2_invariant_verify.py", "471_w1w6_verify.py",
    "473_round14_verify.py", "477_round16_verify.py", "479_round17_verify.py",
    "485_round18_verify.py", "488_r19_verify.py", "491_r20_verify.py",
    "496_r22_verify.py",
]

ABS_PATTERNS = [
    ("aw == 347", "aw == 349"),
    ("words(abs_zone(md))==347", "words(abs_zone(md))==349"),
    ("words(abs_zone(md)) == 347", "words(abs_zone(md)) == 349"),
    ("words(ca) == 347", "words(ca) == 349"),
    ("len(words(za)) == 347", "len(words(za)) == 349"),
    ("len(words(c0a)) == 347", "len(words(c0a)) == 349"),
    ('"abstract 347"', '"abstract 349"'),
    ("abstract 347", "abstract 349"),
    ("347/350", "349/350"),
    ("摘要 347 / 正文 3987 / multiset 3973",
     "摘要 349 / 正文 3987 / multiset 3965"),
    ("3998/345（R22 后）", "3987/349（R23 后）"),
    ("abstract 347/body 3987", "abstract 349/body 3987"),
]

print("=== advance counts + retired set ===")
for fn in COUNT_GATES:
    p = "code/" + fn
    s = read(p)
    s = rep(s, OLD_RETIRED, NEW_RETIRED, f"{fn} retired set")
    s = rep(s, "3973", "3965", f"{fn} multiset total")
    for old, new in ABS_PATTERNS:
        s = rep(s, old, new, f"{fn} {old[:30]}")
    write(p, s)

print("\n=== canon_r24 chain (byte-lock gates) ===")
CANON_GATES = ["465_p0p1p2_verify.py", "467_y1y4_verify.py",
               "469_z1z2_invariant_verify.py"]
for fn in CANON_GATES:
    p = "code/" + fn
    s = read(p)
    s = rep(s, "from r23_canon import canon_r23\n",
            "from r23_canon import canon_r23\nfrom r24_canon import canon_r24\n",
            f"{fn} import r24")
    s = rep(s, "canon_r23(canon_r22(",
            "canon_r24(canon_r23(canon_r22(", f"{fn} chain wrap")
    # Each wrapped chain gains exactly one closing paren on its call line.
    lines = s.split("\n")
    for i, ln in enumerate(lines):
        if "canon_r24(canon_r23(canon_r22(" in ln:
            # Close the canon chain immediately after its final ')', NOT at
            # end-of-line: 467 has a second statement after a semicolon.
            _target = "canon_r19(pre)"
            if _target in ln:
                _anchor = _target + ")"
            else:
                _anchor = "canon_w_round(pre_remed)"
            _j = ln.find(_anchor)
            assert _j >= 0, f"{fn}: chain anchor missing"
            _cut = _j + len(_anchor)
            lines[i] = ln[:_cut] + ")" + ln[_cut:]
            print(f"  [EDIT] {fn} chain closure line {i+1}")
    s = "\n".join(lines)
    s = rep(s, '"whose falsification condition was met"',
            '"whose conjunctive ordering rule was non-discriminating"',
            f"{fn} F1 LOCK phrase")
    write(p, s)

print("\n=== conditional-F wording gates ===")
CF_NEW = "conditional F<10 in every estimable mode (below 4 in most)"
s = read("code/459_m1m4_verify.py")
s = rep(s, '"conditional F below 4",', '"conditional F<10",', "459 lock list")
s = rep(s, '"conditional F below 4 in most of the modes" in body',
           f'"{CF_NEW}" in body', "459 B3 assertion")
s = rep(s, '"conditional F below 4", "sensitivity bounds"',
           '"conditional F<10", "sensitivity bounds"', "459 S9 lock list")
write("code/459_m1m4_verify.py", s)

s = read("code/463_x1x6_verify.py")
s = rep(s, '"conditional F below 4 in most of the modes",',
           f'"{CF_NEW}",', "463 LOCK entry")
write("code/463_x1x6_verify.py", s)

s = read("code/491_r20_verify.py")
s = rep(s, '"conditional F below 4 in most of the modes" in src',
           f'"{CF_NEW}" in src', "491 C1")
s = rep(s, '"conditional F below 4 in most of the modes" in read(rel)',
           f'"{CF_NEW}" in read(rel)', "491 I6 S9")
s = rep(s, "'ck(\"conditional F below 4 in most of the modes\" in body'",
           f"'ck(\"{CF_NEW}\" in body'", "491 I8 459 mapping")
s = rep(s, "'\"conditional F below 4 in most of the modes\"'",
           f"'\"{CF_NEW}\"'", "491 I8 463 mapping")
write("code/491_r20_verify.py", s)

print("\n=== R22 gate semantic updates (P1-2 / P1-6 / P1-3) ===")
s = read("code/496_r22_verify.py")
s = rep(s, '"outside the prespecified family-2 multiplicity set" in md',
           '"All ten sites belong to the prespecified ten-pair family-2 multiplicity set" in md',
           "496 C19 family-2")
s = rep(s, 'ck("Superseded by R22-1" in s11, "C20 [P1-6] X1 disposition marked superseded")',
           'ck("**F1 is recorded as non-discriminating, not met.**" in s11,\n       "C20 [P1-6] X1 disposition replaced by the live non-discriminating verdict")',
           "496 C20 S11 X1")
s = rep(s, 'ck("Superseded by R22-1 and R22-3" in s11, "C22 [P1-6] P2 note marked superseded")',
           'ck(\'**The "9/10" survival tally is withdrawn.**\' in s11,\n       "C22 [P1-6] P2 note carries the live withdrawn-tally verdict")',
           "496 C22 S11 P2")
write("code/496_r22_verify.py", s)

print("\n=== S9 dual-carrier p-column gate ===")
p = "code/173_verify_s9_table.py"
s = read(p)
if "p (fixed)" not in s:
    s = s.rstrip() + """

# --- R23 P1-1: inline (docs/08) and standalone S9 p columns must agree -------
import io as _io
_INL = _io.open("docs/08_投稿稿_OA_BMD_fracture.md", encoding="utf-8").read()
_P_COLS = [c.strip(" *") for c in
           "| p (fixed) | p (random) |".strip("|").split("|")]
assert "**p (fixed)**" in _INL and "**p (random)**" in _INL, \\
    "P1-1 inline S9 lacks fixed/random p columns"
for _fn in ("docs/Supplementary/Table_S9_mvmr_height.md",
            "Manuscript_Ready/Supplementary/Table_S9_mvmr_height.md"):
    _t = _io.open(_fn, encoding="utf-8").read()
    assert "**p (fixed)**" in _t and "**p (random)**" in _t, \\
        f"P1-1 {_fn} lacks fixed/random p columns"
print("R23-P1-1 S9 fixed/random p columns present in all three carriers")
"""
    write(p, s)
    print("  [EDIT] 173 S9 p-column assertion appended")
else:
    print("  [SKIP] 173 S9 p-column assertion already present")

print("\n=== syntax check ===")
import py_compile
for fn in COUNT_GATES + ["173_verify_s9_table.py", "504_r23_full_remediation.py",
                         "505_emit_r24_canon.py", "506_advance_r24_gates.py"]:
    py_compile.compile("code/" + fn, doraise=True)
print("  all compiled OK")
