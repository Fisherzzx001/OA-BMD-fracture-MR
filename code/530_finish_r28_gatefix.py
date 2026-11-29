#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
530_finish_r28_gatefix.py -- redirect the gate literals R27 superseded
======================================================================
code/529 advanced the baselines but its chain-wiring step re-read the files
from disk, so the literal redirects for 465/467/469 were overwritten. This
script re-applies every remaining redirect, in one pass, on disk.

Each entry is (file, old, new, tag). The old string must occur exactly once,
so an accidental double application fails loudly.
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "--apply" in sys.argv

P = [
    # ---------------- 457: the three scope phrases after the R27 compression
    ("457_p0_2_verify.py",
     '"Strict clumping completed for all ten sites",',
     '"Strict clumping completed for all ten",', "scope phrase 1"),
    ("457_p0_2_verify.py",
     '"no site is deferred for scope",',
     '"all ten entered the prespecified family-2 panel",', "scope phrase 2"),
    ("457_p0_2_verify.py",
     '"Instrument shortage drove no exclusion"]',
     '"a site entered MR only if strict clumping completed"]', "scope phrase 3"),

    # ---------------- 465/467/469: baselines lost to the wiring overwrite
    ("465_p0p1p2_verify.py",
     'ck(src.count("9/10") == 4, "I-9/10 count == 4 (MR-PRESSO only; aggregate withdrawn)",',
     'ck(src.count("9/10") == 5, "I-9/10 count == 5 (MR-PRESSO + self-reported OA; aggregate withdrawn)",',
     "465 9/10"),
    ("465_p0p1p2_verify.py",
     'ck(sum(stats_nums(src).values()) == 3958,\n       "I-numeric multiset n=3958 (R26 trace cleanup, 7 declared tokens)",',
     'ck(sum(stats_nums(src).values()) == 4201,\n       "I-numeric multiset n=4201 (R27: 24-row S14 + ten-site MVMR tables)",',
     "465 multiset"),
    ("465_p0p1p2_verify.py",
     'RETIRED = {"229", "345", "34", "0.364", "0.0043", "0.0086", "0.312", "314", "342", "350", "351", "494", "495", "118"}',
     'RETIRED = {"229", "345", "34", "0.364", "0.0043", "0.0086", "0.312", "314", "342", "350", "351", "494", "495", "118",\n'
     '               "0.011", "0.069", "0.391", "0.68", "0.99", "1.10", "21.2"}  # R27, itemised in docs/170',
     "465 retired"),
    ("467_y1y4_verify.py",
     'ck(sum(stats_nums(src).values()) == 3958, "G numeric multiset n=3958 (R26 trace cleanup)",',
     'ck(sum(stats_nums(src).values()) == 4201, "G numeric multiset n=4201 (R27: 24-row S14 + ten-site MVMR tables)",',
     "467 multiset"),
    ("467_y1y4_verify.py",
     'RETIRED = {"229", "345", "34", "0.364", "0.0043", "0.0086", "0.312", "314", "342", "350", "351", "494", "495", "118"}',
     'RETIRED = {"229", "345", "34", "0.364", "0.0043", "0.0086", "0.312", "314", "342", "350", "351", "494", "495", "118",\n'
     '               "0.011", "0.069", "0.391", "0.68", "0.99", "1.10", "21.2"}  # R27, itemised in docs/170',
     "467 retired"),
    ("469_z1z2_invariant_verify.py",
     'ck(sum(stats_nums(src).values()) == 3958, "E numeric multiset n=3958 (R26 trace cleanup)",',
     'ck(sum(stats_nums(src).values()) == 4201, "E numeric multiset n=4201 (R27: 24-row S14 + ten-site MVMR tables)",',
     "469 multiset"),
    ("469_z1z2_invariant_verify.py",
     'ck(sum(stats_nums(src).values()) == 3958,\n           "E numeric multiset n=3958 (R26 trace cleanup, 7 declared tokens)",',
     'ck(sum(stats_nums(src).values()) == 4201,\n           "E numeric multiset n=4201 (R27: 24-row S14 + ten-site MVMR tables)",',
     "469 multiset b"),

    # ---------------- 467: the Table 1 footnote was rewritten by P1-6
    ("467_y1y4_verify.py",
     'Y1_T1 = "These distinct regression objects are not inter-convertible by inverse-N scaling (see S30c); their difference reflects"',
     'Y1_T1 = "The total-body BMD heritability is the verified official-LDSC estimate from Table S30c"',
     "467 Y1_T1"),

    # ---------------- 459: GOOD_BODY / LOCKED / F2 phrase / S9 markers
    ("459_m1m4_verify.py",
     '"67–91% height-independent by estimate; BMI leaves it positive (collider-prone bound).",',
     '"62–87% height-independent by estimate; BMI leaves it positive (collider-prone bound).",',
     "459 good 1"),
    ("459_m1m4_verify.py",
     '"a stature proxy only",',
     '"62–87% is height-independent and not BMI-mediated in MVMR",', "459 good 2"),
    ("459_m1m4_verify.py",
     '"within two analysis-defined families",',
     '"within three analysis-defined families",', "459 good 3"),
    ("459_m1m4_verify.py",
     '"correction family 1 of two analysis-defined multiplicity families",',
     '"correction family 1 of three analysis-defined multiplicity families",', "459 good 4"),
    ("459_m1m4_verify.py",
     '"67–91% is height-independent by point estimate, not BMI-mediated (collider-prone sensitivity bound)",',
     '"62–87% is height-independent by point estimate and not BMI-mediated (collider-prone bound)",',
     "459 good 5"),
    ("459_m1m4_verify.py",
     '"p=0.018", "OR 1.55, 1.48–1.63", "67–91%", "9.5–33.2%",',
     '"p=0.018", "OR 1.55, 1.48–1.63", "62–87%", "13.5–38.5%",', "459 locked"),
    ("459_m1m4_verify.py",
     '"conditional F<10 in every estimable mode (below 4 in most)" in body,',
     '"below 10 in every estimable mode" in body,', "459 F2 phrase"),
    ("459_m1m4_verify.py",
     '["Interpretive note (M1-M2)", "stature", "collider conditioning",',
     '["Interpretive note (M1–M2)", "stature", "collider-condition",', "459 S9 markers"),

    # ---------------- 461
    ("461_d1d3_verify.py",
     '"genetic sharing across 13 phenotypes, with MR in twelve"',
     '"genetic sharing across 13 phenotypes, with MR in 13"', "461 abstract count"),
    ("461_d1d3_verify.py",
     '"a property of that narrower subset",',
     '"the five that entered the primary panel were homogeneous (Q=6.92, 4 df, p=0.14)",',
     "461 subset"),
    ("461_d1d3_verify.py",
     '"τ²=0", "0.14–0.26",',
     '"τ²=0", "0.090–0.105",', "461 power -> CI"),

    # ---------------- 463
    ("463_x1x6_verify.py",
     '"conditional F<10 in every estimable mode (below 4 in most)",',
     '"below 10 in every estimable mode",', "463 F2 phrase"),
]


def main():
    files, bad = {}, []
    for fn, old, new, tag in P:
        p = os.path.join(ROOT, "code", fn)
        if p not in files:
            files[p] = io.open(p, encoding="utf-8").read()
        s = files[p]
        n = s.count(old)
        want = 2 if tag == "461 abstract count" else 1
        if n != want:
            bad.append((fn, tag, n))
            continue
        files[p] = s.replace(old, new)
    if bad:
        print("ANCHOR PROBLEMS:")
        for b in bad:
            print("  %-32s %-18s count=%d" % b)
        return 1
    print("%d redirects across %d files" % (len(P), len(files)))
    if not APPLY:
        print("(dry run)")
        return 0
    for p, s in files.items():
        io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("WROTE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
