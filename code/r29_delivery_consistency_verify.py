#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R29 delivery-consistency gate (closes the R28 P1-7 blind spot).

Unlike the legacy literal gates, this verifier checks cross-carrier consistency
of the R29 audited claims and includes negative self-tests.
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ok = 0
bad = []


def ck(cond, name, detail=""):
    global ok
    if cond:
        ok += 1
        print("  [PASS]", name)
    else:
        bad.append(name)
        print("  [FAIL]", name, detail)


def rd(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


MAIN = ["docs/08_投稿稿_OA_BMD_fracture.md", "Manuscript_Ready/01_Manuscript.md"]
COVER = ["docs/cover_letter_OAC.md", "Manuscript_Ready/02_Cover_letter.md"]
SUP = ["docs/Supplementary", "Manuscript_Ready/Supplementary"]


def supp_files():
    out = []
    for d in SUP:
        for fn in os.listdir(os.path.join(ROOT, d)):
            # Audit_Trail.md is an internal archive and is not a zip member.
            if fn.endswith(".md") and fn != "Audit_Trail.md":
                out.append(os.path.join(d, fn).replace("\\", "/"))
    return out


CARRIERS = MAIN + COVER + supp_files()
NEGATIVE = [
    "13.5–38.5%", "14–39%", "62–87%", "67–91%", "9.5–33.2%",
    "per SD higher BMD; p=3.7", "achieved power 0.14", "power 0.14–0.26",
    "excludes |β|≥0.09", "M1 remediation", "main-text Table S14 and L67",
    "language was changed", "Why this table now", "the previous version",
    "reproduced unchanged", "MRlap audit", "no sub-phenotype or munge-pipeline",
    "not BMI-mediated", "Three independent quantities", "most conservative of them",
]

print("\n[A. negative string sweep over all delivery carriers]")
for s in NEGATIVE:
    hits = [p for p in CARRIERS if s in rd(p)]
    ck(not hits, "absent: %s" % s, str(hits[:3]))

print("\n[B. cross-carrier audited claims]")
for p in MAIN:
    t = rd(p)
    ck("OR 1.40, 95% CI 1.34–1.46 per SD lower BMD" in t, p + " fracture OR direction")
    ck("−15.8% to +25.3%" in t and "eight attenuated, two strengthened" in t,
       p + " same-set attenuation claim")
    ck("no height-independent" in t, p + " no share claim")
    ck("9/10 at α=0.005, exploratory" in t, p + " selfrep exploratory label")
    ck("5/10 family-wise (extension-only)" in t, p + " extension-only label")
for p in COVER:
    t = rd(p)
    ck("−15.8% to +25.3%" in t and "9.5–33.2%" not in t, p + " cover attenuation synced")
    ck("MDE 0.0896" in t and "0.14–0.26" not in t, p + " cover power synced")
    ck("random-effects survival at four sites at α=0.005" in t, p + " cover BMI count synced")

print("\n[C. supplementary-table consistency]")
s9 = rd("docs/Supplementary/Table_S9_mvmr_height.md")
ck("−15.8% to +25.3%" in s9 and "37.4 percentage points" in s9,
   "S9 discloses same-set range and 37.4-point gap")
ck("Values follow the published Table 2 baseline" in s9, "S9 no false 'deposited values' claim")
s16 = rd("docs/Supplementary/Table_S16_mvmr_bmi.md")
ck("sensitivity diagnostic" in s16, "S16 attenuation demoted to diagnostic")
s38 = rd("docs/Supplementary/Table_S38_selfrep_mr.md")
ck("6.9% of OA_selfrep but 100% of the BMD exposure" in s38, "S38 dual overlap denominator")
ck("20 tests, α=0.0025" in s38 and "7/10 survive" in s38, "S38 exploratory multiplicity")
s39 = rd("docs/Supplementary/Table_S39_attenuation_budget.md")
s34 = rd("docs/Supplementary/Table_S34_m1_scale_reconstruction_validation.md")
ck("does not exclude a sub-phenotype" in s39, "S39 attribution softened")
ck("quantitatively consistent with exposure-side inflation" in s34, "S34/S39 reconciled")
s28 = rd("docs/Supplementary/Table_S28_geometry_arm.md")
ck("same-set shift −15.8% to +25.3%" in s28, "S28 attenuation synced")
for fn in ("01_predictions_and_falsification.md", "STROBE-MR_checklist.md",
           "Table_S30_ldsc_site_rg.md"):
    ck("0.14–0.26" not in rd("docs/Supplementary/" + fn), fn + " power removed")

print("\n[D. deposit and generator hard gates]")
d = json.load(open(os.path.join(ROOT, "code/output/genetics/r27_ten_site_mvmr.json"), encoding="utf-8"))
ck(d.get("reproduction_gate_status") == "DOCUMENTED_DISCREPANCY", "deposit status annotated")
ck(len(d.get("published_vs_recomputed_delta", [])) == 9, "deposit retains 9 published deltas")
src521 = rd("code/521_ten_site_mvmr.py")
ck("COMPLETED_NO_HARD_EXIT" in src521 and "DOCUMENTED_DISCREPANCY" in src521,
   "reproduction gate executable and annotated")
ck("from r29_canon import canon_r29" in rd("code/465_p0p1p2_verify.py"), "canon wired into 465")
ck("canon_r29(canon_r28(canon_r27(pre)))" in rd("code/465_p0p1p2_verify.py"), "canon order 465")
ck("from r29_canon import canon_r29" in rd("code/469_z1z2_invariant_verify.py"), "canon wired into 469")

print("\n[E. negative self-tests: detectors must fire on injected bad text]")
probe = "reverse estimates were underpowered (power 0.14–0.26)"
ck(any(s in probe for s in NEGATIVE), "negative sweep detects injected stale power")
probe2 = "Height conditioning attenuated it 13.5–38.5%"
ck(any(s in probe2 for s in NEGATIVE), "negative sweep detects injected stale attenuation")
probe3 = "overlap = 6.9% of OA_selfrep"
ck("6.9% of OA_selfrep but 100% of the BMD exposure" not in probe3,
   "dual-denominator detector rejects one-sided overlap")

print("\n" + "=" * 66)
print("TOTAL: %d/%d PASS   FAIL: %d" % (ok, ok + len(bad), len(bad)))
print("VERDICT:", "PASS" if not bad else "FAIL " + str(bad[:6]))
print("=" * 66)
sys.exit(1 if bad else 0)
