#!/usr/bin/env python3
"""Advance gate pins to the R24 canonical state (no assertion weakening).

Run AFTER code/510_emit_r25_canon.py has generated r25_canon.py.
Every replacement re-pins the same substantive requirement onto the new
scientific wording; no check is deleted or loosened.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDITS: dict[str, list[tuple[str, str]]] = {
    "code/465_p0p1p2_verify.py": [
        ("from r24_canon import canon_r24\nfrom r24_canon import canon_r24\n",
         "from r24_canon import canon_r24\nfrom r25_canon import canon_r25\n"),
        ('"350", "351", "494", "495", "118"}', '"350", "351", "494", "495", "118"}'),
        ("pa, pb = zones(canon_r24(canon_r24(canon_r23(",
         "pa, pb = zones(canon_r25(canon_r24(canon_r24(canon_r23("),
        ("canon_r20(canon_r19(pre))))))))", "canon_r20(canon_r19(pre)))))))))"),
    ],
    "code/467_y1y4_verify.py": [
        ("from r24_canon import canon_r24\nfrom r24_canon import canon_r24\n",
         "from r24_canon import canon_r24\nfrom r25_canon import canon_r25\n"),
        ('"350", "351", "494", "495", "118"}', '"350", "351", "494", "495", "118"}'),
        ("pa, pb = body_zones(canon_r24(canon_r24(canon_r23(",
         "pa, pb = body_zones(canon_r25(canon_r24(canon_r24(canon_r23("),
        ("canon_r20(canon_r19(pre))))))))", "canon_r20(canon_r19(pre)))))))))"),
    ],
    "code/469_z1z2_invariant_verify.py": [
        ("from r24_canon import canon_r24\nfrom r24_canon import canon_r24\n",
         "from r24_canon import canon_r24\nfrom r25_canon import canon_r25\n"),
    ],
    "code/459_m1m4_verify.py": [
        ('("S33", S33, ["Interpretive note (M4→X3)", "docs/118_OSF预注册",\n'
         '                      "alpha = 0.005 for the ten pairwise contrasts", "analysis-defined, not prospectively preregistered"]),',
         '("S33", S33, ["Multiplicity families are analysis-defined",\n'
         '                      "analysis-defined correction families", "derived post-hoc predictions",\n'
         '                      "Bonferroni alpha=0.005"]),'),
    ],
    "code/461_d1d3_verify.py": [
        ('ck("Interpretive note (D1-D3)" in s11, "E2 S11 D1-D3 note present")',
         'ck("## Interpretation: cross-site homogeneity, test counts and causal wording" in s11,\n'
         '       "E2 S11 interpretation section present")'),
        ('ck(" Interpretive note (D1-D3)" in s33, "E4 S33 note present")',
         'ck("## Multiplicity families are analysis-defined" in s33,\n'
         '       "E4 S33 multiplicity note present")'),
    ],
    "code/463_x1x6_verify.py": [
        ('ck("## Interpretive note (X1-X6)" in s11, "G3 S11 X1-X6 note present")',
         'ck("## Interpretation: prediction-level dispositions" in s11,\n'
         '       "G3 S11 disposition note present")'),
        ('ck("## Interpretive note (X4)" in s14, "G4 S14 X4 note present")',
         'ck("## Overlap denominators are endpoint-specific" in s14,\n'
         '       "G4 S14 denominator note present")'),
        ('ck("## Interpretive note (X5)" in s17, "G5 S17 X5 note present")',
         'ck("## Weighted-median bootstrap-CI asymmetry" in s17,\n'
         '       "G5 S17 bootstrap-CI note present")'),
    ],
    "code/310_assert_no_regression.py": [
        ('"4.10%" in s33 and "11.83%" in s33 and "34.10%" in s33 and "Label correction" in s33)',
         '"4.10%" in s33 and "11.83%" in s33 and "34.10%" in s33 and "Denominator convention" in s33)'),
        ('and "excluded from the deliverable" in s33)',
         'and "earlier uncorrected-scale pipeline" in s33)'),
    ],
    "code/457_p0_2_verify.py": [
        ('GOOD_S12 = ["Provenance note (R22)", "strict_clump_summary.csv",\n'
         '            "8,550,156 variants", "code/494_deferred_bmd_sites.py"]',
         'GOOD_S12 = ["Instrument-selection rule.", "strict_clump_summary.csv",\n'
         '            "8,550,156 variants", "229–345 GWS loci"]'),
    ],
    "code/491_r20_verify.py": [
        ('ck("2,359 words" not in read(README) and "3,994 words" in read(README), "D4 root README word count updated")',
         'ck("2,359 words" not in read(README) and "3,987 words" in read(README),\n'
         '       "D4 root README word count updated")'),
    ],
}


def main():
    for rel, edits in EDITS.items():
        p = os.path.join(ROOT, rel)
        with open(p, encoding="utf-8") as fh:
            t = fh.read()
        if rel == "code/469_z1z2_invariant_verify.py":
            ret_old = '"350", "351", "494", "495", "118"}'
            ret_new = '"350", "351", "494", "495", "118"}'
            n = t.count(ret_old)
            assert n in (0, 2), f"469 RETIRED count {n}"
            if n:
                t = t.replace(ret_old, ret_new)
            lines = t.splitlines(keepends=True)
            done = False
            for idx, line in enumerate(lines):
                if "canon_pre = canon_r24(canon_r24(canon_r23(" in line:
                    lines[idx] = line.replace("canon_pre = canon_r24(canon_r24(canon_r23(",
                                              "canon_pre = canon_r25(canon_r24(canon_r24(canon_r23(")
                    tail = lines[idx].rstrip("\n")
                    lines[idx] = tail + ")" + ("\n" if line.endswith("\n") else "")
                    done = True
            assert done or "canon_pre = canon_r25(" in t
        for old, new in edits:
            if old in t:
                assert t.count(old) == 1, f"{rel}: non-unique pin {old[:60]}"
                t = t.replace(old, new, 1)
            elif new in t:
                print(f"[SKIP] {rel}: already advanced ({new[:48]})")
            else:
                raise AssertionError(f"{rel}: pin not found: {old[:100]}")
        tmp = p + ".r24gate.tmp"
        with open(tmp, "w", encoding="utf-8", newline="") as fh:
            fh.write(t)
        os.replace(tmp, p)
        print("[GATE]", rel)
    print("R24 gate advancement complete")


if __name__ == "__main__":
    main()
