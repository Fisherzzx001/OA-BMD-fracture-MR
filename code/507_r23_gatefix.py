#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""507_r23_gatefix.py -- reconcile the 9 gates that still pinned pre-R23 text.

Two content fixes (not gate relaxations):
  * restore the "three decisive arms are weak" disclosure in S23 (P2-9 asked
    for compression, not deletion of a substantive limitation);
  * sync the S28 conditional-F sentence between the inline table and its
    standalone dual, using a digit-free phrase so the multiset stays 3965.
All other changes replace a stale literal in a gate with the R23 literal.
"""
import os, re, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

def read(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()

def write(p, s):
    tmp = p + ".r23fix"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(s)
    os.replace(tmp, p)

def rep(s, old, new, label, expect=None, required=True):
    n = s.count(old)
    if n == 0:
        if new and new in s:
            print("  [SKIP]", label); return s
        if not required:
            print("  [SKIP]", label); return s
        raise AssertionError(f"{label}: old absent")
    if expect is not None:
        assert n == expect, f"{label}: expected {expect}, found {n}"
    print(f"  [EDIT] {label} x{n}")
    return s.replace(old, new)

CF_OLD_INL = "non-informative for direction under conditional F<4 (and not magnitude-precise)"
CF_NEW = "non-informative for direction under these weak conditional-F diagnostics (and not magnitude-precise)"
CF_OLD_SUPP = ("non-informative for direction under these weak conditional-F diagnostics "
               "(all below the conventional F<10 threshold; and not magnitude-precise)")

print("=== content: S23 limitation restored + S28 dual sync ===")
p = "docs/08_投稿稿_OA_BMD_fracture.md"
s = read(p)
if "three decisive arms are weak" not in s and "three decisive arms weak" not in s:
    anchor = "the osteogenic set-point mechanism is supported indirectly, not demonstrated (§4)."
    assert s.count(anchor) == 1
    s = s.replace(anchor,
                  "F2's volumetric arm, F5's public-data surrogate and F10's ancestry-composition proxy leave three decisive arms weak; "
                  + anchor, 1)
    print("  [EDIT] S23 three-arms limitation restored")
s = rep(s, CF_OLD_INL, CF_NEW, "inline S28 conditional-F sentence", expect=1)
write(p, s)
write("Manuscript_Ready/01_Manuscript.md", s)

for folder in ("docs/Supplementary", "Manuscript_Ready/Supplementary"):
    fp = os.path.join(folder, "Table_S28_geometry_arm.md")
    t = read(fp)
    t = rep(t, CF_OLD_SUPP, CF_NEW, f"{folder} S28 conditional-F sentence", expect=1)
    write(fp, t)

# S31 slice hash refreshed after P0-4 removal of an inline script path.
p = "docs/08_投稿稿_OA_BMD_fracture.md"
inline = read(p)
heads = re.split(r"(?=^## Supplementary Table S31\.)", inline, flags=re.M)
blk = None
for h in heads:
    if h.startswith("## Supplementary Table S31."):
        nxt = re.search(r"(?m)^## ", h[1:])
        blk = h if nxt is None else h[:nxt.start()+1]
        break
assert blk is not None
blk = blk.rstrip() + "\n"
sha = hashlib.sha256(blk.encode("utf-8")).hexdigest()
print(f"  S31 inline slice sha256: {sha}")
for folder in ("docs/Supplementary", "Manuscript_Ready/Supplementary"):
    fp = os.path.join(folder, "Table_S31_mvmr_oa_fracture.md")
    t = read(fp)
    t2 = re.sub(r"Source slice sha256: [0-9a-f]{64}",
                f"Source slice sha256: {sha}", t)
    if t2 != t:
        write(fp, t2); print(f"  [EDIT] {folder} S31 slice hash")
    else:
        assert sha in t

print("\n=== gate literal updates ===")
# 310: MANIFEST authoritative line + S33 index title
s = read("code/150_build_submission_zip.py")
if s.count("AUTHORITATIVE MR table:") == 0:
    s = rep(s, '        f"--- table source data ---\\n"\n',
            '        f"--- table source data ---\\n"\n'
            '        f"AUTHORITATIVE MR table: mr_results_corrected.csv (Table 2 source)\\n"\n',
            "150 MANIFEST authoritative line")
else:
    # Normalise any prefix-driven duplicates in one shot.
    _line = '        f"AUTHORITATIVE MR table: mr_results_corrected.csv (Table 2 source)\\n"\n'
    while _line + _line in s:
        s = s.replace(_line + _line, _line)
    assert s.count("AUTHORITATIVE MR table:") == 1
    print("  [SKIP] 150 MANIFEST authoritative line (normalised to 1)")
write("code/150_build_submission_zip.py", s)

s = read("code/310_assert_no_regression.py")
s = rep(s, '"**Table S33.** Section-2 review remediation audit"',
           '"**Table S33.** Overlap, ancestry and instrument-attrition sensitivity analyses"',
           "310 S33 index title")
write("code/310_assert_no_regression.py", s)

# 454 / 485: S28 conditional-F literal
for fn in ("454_n8n11_verify.py", "485_round18_verify.py"):
    s = read("code/" + fn)
    s = rep(s, '"non-informative for direction under conditional F<4"',
               '"non-informative for direction under these weak conditional-F diagnostics"',
               f"{fn} S28 phrase", required=False)
    s = rep(s, '"under conditional F<4" in d28',
               '"under these weak conditional-F diagnostics" in d28',
               f"{fn} S28 inline phrase", required=False)
    write("code/" + fn, s)

# 461: S23 three-arms literal (now restored, no gate change needed) -- check only
assert "three decisive arms are weak" in read("docs/08_投稿稿_OA_BMD_fracture.md")

# 463: S11 F1 outcome literal
s = read("code/463_x1x6_verify.py")
s = rep(s, '"Outcome: non-discriminating → P6 unresolved (R22 adjudication)" in s11',
           '"**Outcome: non-discriminating → P6 unresolved**" in s11',
           "463 G2 S11 F1 outcome")
write("code/463_x1x6_verify.py", s)

# 471: family-2 sites literal
s = read("code/471_w1w6_verify.py")
s = rep(s, '"five entered the prespecified family-2 panel" in t',
           '"all ten entered the prespecified family-2 panel" in t',
           "471 F3 family-2 wording")
write("code/471_w1w6_verify.py", s)

# 477: SUBMISSION word counts
s = read("code/477_round16_verify.py")
s = rep(s, '("body", "3,994 / 4,000"), ("abstract", "344 / 350"),',
           '("body", "3,987 / 4,000"), ("abstract", "349 / 350"),',
           "477 E1 SUBMISSION counts")
write("code/477_round16_verify.py", s)

# 485: scoped reproduction promise + S25/S26 semantic branch
s = read("code/485_round18_verify.py")
s = rep(s, '"reproduce the tabulated results" in s',
           '"needed to regenerate the reported values" in s',
           "485 scoped reproduction promise")
_BLK = ('        if num in ("S25", "S26"):\n'
        '            # R23 P0-4 removed "(this revision)" from both the inline\n'
        '            # title and its standalone dual; pin the live semantic pair.\n'
        '            d = read(P(rel_d))\n'
        '            ck(d == read(P(rel_m)) and "this revision" not in d and\n'
        '               d.startswith("# Supplementary Table S" + num[1:]),\n'
        '               f"{num} R23 title cleaned in both carriers")\n'
        '            continue\n')
if s.count(_BLK) == 0:
    s = rep(s, '        if num == "S28":\n', _BLK + '        if num == "S28":\n',
            "485 S25/S26 semantic branch")
else:
    while _BLK + _BLK in s:
        s = s.replace(_BLK + _BLK, _BLK)
    assert s.count(_BLK) == 1
    print("  [SKIP] 485 S25/S26 semantic branch (normalised to 1)")
write("code/485_round18_verify.py", s)

# 488: withdrawn Steiger derivative -- now removed entirely (P0-4), invert checks
s = read("code/488_r19_verify.py")
s = rep(s, 'ck("aggregate-R² directionality ratio of +0.312 was withdrawn" in t,\n'
           '           f"C-{lab} invalid Steiger derivative withdrawn")',
           'ck("aggregate-R² directionality ratio" not in t and "+0.312" not in t,\n'
           '           f"C-{lab} invalid Steiger derivative absent")',
           "488 C Steiger derivative")
s = rep(s, 'ck("aggregate-R² directionality ratio of +0.312 was withdrawn" in s27t and\n'
           '       "Steiger-type directionality" not in s27t,',
           'ck("aggregate-R² directionality ratio" not in s27t and "+0.312" not in s27t and\n'
           '       "Steiger-type directionality" not in s27t,',
           "488 D S27 derivative")
write("code/488_r19_verify.py", s)

print("\n=== rebuild zip after MANIFEST line ===")
import subprocess
subprocess.run(["python3", "code/150_build_submission_zip.py"], check=True,
               stdout=subprocess.DEVNULL)

print("\n=== compile touched gates ===")
import py_compile
for fn in ("150_build_submission_zip.py", "310_assert_no_regression.py",
           "454_n8n11_verify.py", "463_x1x6_verify.py", "471_w1w6_verify.py",
           "477_round16_verify.py", "485_round18_verify.py", "488_r19_verify.py"):
    py_compile.compile("code/" + fn, doraise=True)
print("  OK")
