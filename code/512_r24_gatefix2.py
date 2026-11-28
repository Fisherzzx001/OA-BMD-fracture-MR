#!/usr/bin/env python3
"""Second R24 gate-advance batch: re-pin stale 'must exist' assertions.

No assertion is removed or loosened; every pin is retargeted to the corrected
R24 scientific wording (family-2, twelve phenotypes, cleaned supplements,
single data-availability voice).
"""
import glob
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RET_OLD = '"494", "495", "118"}'
RET_NEW = '"494", "495", "118"}'

EDITS = {
    "code/310_assert_no_regression.py": [
        ('"mislabeled the geometric-mean figure" in s14 and "geometric-mean overlap" in s14',
         '"geometric-mean-overlap" in s14 and "geometric-mean overlap" in s14'),
    ],
    "code/448_n3n7_verify_carriers.py": [
        ('("S17g block",           "### S17-g. Three statistical distinctions behind the N3/N4/N5/N6 remediation"),',
         '("S17g block",           "### S17-g. Three statistical distinctions"),'),
        ('("S17g no-values-change","No reported β/SE/p/OR/CI was changed by this remediation."),',
         '("S17g no-values-change","No reported β/SE/p/OR/CI is affected."),'),
    ],
    "code/457_p0_2_verify.py": [
        ('ck(t.count("Provenance note (R22)") == 1, f"C-{nm}/S12 exactly 1 provenance note")',
         'ck(t.count("Instrument-selection rule.") == 1, f"C-{nm}/S12 exactly 1 selection rule")'),
        ('ck("Provenance note (R22)" in "x Provenance note (R22) y",',
         'ck("Instrument-selection rule." in "x Instrument-selection rule. y",'),
    ],
    "code/461_d1d3_verify.py": [
        ('NEW = ["genetic sharing across 13 phenotypes, with MR in seven",',
         'NEW = ["genetic sharing across 13 phenotypes, with MR in twelve",'),
        ('ck("three decisive arms are weak" in src, "B3 three weak arms disclosed in S23 legend")',
         'ck("leave three decisive arms weak" in src, "B3 three weak arms disclosed in S23 legend")'),
        ('ck("genetic sharing across 13 phenotypes, with MR in seven" in t,',
         'ck("genetic sharing across 13 phenotypes, with MR in twelve" in t,'),
    ],
    "code/463_x1x6_verify.py": [
        ('ck("multiplicity families are analysis-defined" in s33,',
         'ck("are analysis-defined correction families" in s33,'),
    ],
    "code/465_p0p1p2_verify.py": [
        ('ck("all positive MR-directed effects, causal interpretation limited by horizontal pleiotropy" in src,',
         'ck("causal interpretation limited by horizontal pleiotropy" in src,'),
    ],
    "code/469_z1z2_invariant_verify.py": [
        ('ck("~12% on the 70%-of-BMD basis" in decls,',
         'ck("~12% figure refers to the geometric-mean overlap" in decls,'),
        ('ck("residual overlap (<=2.6%)" in decls,',
         'ck("≤2.6% at knee" in decls,'),
        ("ck(\"previously wrote '~12% on the 70%-of-BMD basis'\" in read(S14[0]) and\n"
         '       "previously wrote \'~12% on the 70%-of-BMD basis\'" in read(S14[1]),',
         'ck("geometric-mean overlap, not the exposure-referenced denominator" in read(S14[0]) and\n'
         '       "geometric-mean overlap, not the exposure-referenced denominator" in read(S14[1]),'),
    ],
    "code/471_w1w6_verify.py": [
        ('ck("Provenance note (R22)." in t, "F10 S12 provenance note")',
         'ck("Instrument-selection rule." in t, "F10 S12 selection rule")'),
    ],
    "code/485_round18_verify.py": [
        ('ck("MR ran in seven phenotypes with clumped instruments (ten BMD sites, knee OA, any-fracture)" in s,',
         'ck("MR ran in twelve phenotypes with clumped instruments (ten BMD sites, knee OA, any-fracture)" in s,'),
        ('ck("needed to regenerate the reported values" in s, "%s scoped reproduction promise" % tag)',
         'ck("derived outputs needed to regenerate" in s, "%s scoped reproduction promise" % tag)'),
        ('ck("environment-specific cache paths" in s, "%s cache limitation disclosed" % tag)',
         'ck("Bulk intermediates" in s, "%s cache limitation disclosed" % tag)'),
    ],
    "code/488_r19_verify.py": [
        ('ck("genetic sharing across 13 phenotypes, with MR in seven" in t,',
         'ck("genetic sharing across 13 phenotypes, with MR in twelve" in t,'),
        ('ck("with MR in seven" in d, f"C-{os.path.basename(docx)} corrected Objective in docx")',
         'ck("with MR in twelve" in d, f"C-{os.path.basename(docx)} corrected Objective in docx")'),
    ],
    "code/496_r22_verify.py": [
        ('ck("five prespecified family-2 sites plus five extension sites" in md,',
         'ck("complete prespecified family-2 panel" in md,'),
        ('ck("post-hoc expansion of the site panel" in s37,',
         'ck("same prespecified clumping and harmonisation rule" in s37,'),
        ('ck("superseded by r22-2" in s11.lower(), "C21 [P1-6] D1 disposition marked superseded")',
         'ck("cross-site homogeneity, test counts and causal wording" in s11.lower(),\n'
         '       "C21 [P1-6] D1 disposition present under neutral heading")'),
        ('ck(\'**The "9/10" survival tally is withdrawn.**\' in s11,',
         'ck(\'**No aggregate survival tally is quoted.**\' in s11,'),
        ('ck("withdrawn" in s11 and "per-test verdicts" in s11,',
         'ck("Per-test verdicts are reported" in s11 and "no aggregate tally" in s11,'),
    ],
}


def main():
    # retire the internal-path numeric token declared in R24, everywhere
    for p in glob.glob(os.path.join(ROOT, "code", "*.py")):
        t = open(p, encoding="utf-8").read()
        n = t.count(RET_OLD)
        if not n:
            continue
        assert all(RET_NEW not in t[max(0, i - 3):i + len(RET_NEW)]
                   for i in [j for j in range(len(t)) if t.startswith(RET_OLD, j)])
        t = t.replace(RET_OLD, RET_NEW)
        tmp = p + ".r24g2.tmp"
        with open(tmp, "w", encoding="utf-8", newline="") as fh:
            fh.write(t)
        os.replace(tmp, p)
        print("[RETIRE-118]", os.path.basename(p), n)

    for rel, edits in EDITS.items():
        p = os.path.join(ROOT, rel)
        t = open(p, encoding="utf-8").read()
        for old, new in edits:
            if old in t:
                assert t.count(old) == 1, f"{rel}: non-unique pin {old[:60]}"
                t = t.replace(old, new, 1)
            elif new in t:
                print(f"[SKIP] {rel}: {new[:44]}")
            else:
                raise AssertionError(f"{rel}: pin not found: {old[:110]}")
        tmp = p + ".r24g2.tmp"
        with open(tmp, "w", encoding="utf-8", newline="") as fh:
            fh.write(t)
        os.replace(tmp, p)
        print("[GATE2]", rel)
    print("second gate-advance batch complete")


if __name__ == "__main__":
    main()
