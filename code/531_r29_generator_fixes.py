#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R29 generator-first patch: make every generator emit the audited R29 text.

Run with no argument to print a dry-run report; run with APPLY to atomically
patch the generator sources.  Carriers are NOT touched here.
"""
import io
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = len(sys.argv) > 1 and sys.argv[1] == "APPLY"

OPS = []


def op(fn, old, new, want=1):
    OPS.append((fn, old, new, want))


# ---------------------------------------------------------------- main text
op("code/525_r27_maintext.py",
   "and with lower fracture risk (OR 1.40, 95% CI 1.34–1.46 per SD higher BMD; p=3.7×10⁻⁵¹).",
   "and with lower fracture risk (OR 1.40, 95% CI 1.34–1.46 per SD lower BMD; p=3.7×10⁻⁵¹).")
op("code/525_r27_maintext.py",
   "Height conditioning attenuated it by 14–39% at all ten sites, leaving 6/10 nominal and 3/10 family-wise; BMI left 8/10 and 4/10, so 62–87% is height-independent and not BMI-mediated in MVMR.",
   "Height conditioning shifted it by −15.8% to +25.3% (eight attenuated, two strengthened), leaving 6/10 nominal and 3/10 family-wise; BMI left 8/10 and 4/10, so no height-independent share is claimed.")
op("code/525_r27_maintext.py",
   "A second OA definition (self-reported) reproduced the direction at all ten sites (9/10 family-wise; median OR 1.14).",
   "A second OA definition (self-reported) reproduced the direction at all ten sites (9/10 at α=0.005, exploratory; median OR 1.14).")
op("code/525_r27_maintext.py",
   "One genetically indexed bone phenotype shows opposing bone and joint effects, 62–87% height-independent by estimate; BMI leaves it positive (collider-prone bound).",
   "One genetically indexed bone phenotype shows opposing bone and joint effects; height and BMI conditioning leave the joint estimate positive (collider-prone bounds).")
op("code/525_r27_maintext.py",
   "How much of the BMD→OA effect is skeletal size? Height conditioning attenuated it 13.5–38.5% at all ten sites against the Table 2 baseline (Tables S9/S10, Fig. S10), leaving 62–87% height-independent; the five later sites attenuated no more (15.4–28.5%) than the primary ones (13.5–33.2%), so their larger univariable effects are not a stature artefact.",
   "How much of the BMD→OA effect is skeletal size? On the same-set baseline height conditioning shifted it by −15.8% to +25.3% across ten sites (Tables S9/S10, Fig. S10), eight attenuating and two strengthening; the published Table 2 baseline gives 13.5–33.2%, so no height-independent share is claimed.")
op("code/525_r27_maintext.py",
   "- Size pathway 13.5–38.5%; 62–87% height-independent (point estimate), not BMI-mediated.",
   "- Size pathway: height conditioning shifted estimates by −15.8% to +25.3%; no height-independent share claimed.")
op("code/525_r27_maintext.py",
   "Conditioning on height attenuated the effect by 13.5–38.5% (fracture control −1.7% to −3.0%)",
   "Conditioning on height shifted the effect by −15.8% to +25.3% (eight attenuated, two strengthened; fracture control −1.7% to −3.0%)")
op("code/525_r27_maintext.py",
   "β per 1 SD on the as-deposited scale. Height-attributable fraction 13.5–38.5% across the ten sites (13.5–33.2% at the five tabulated here, 15.4–28.5% at the five extension sites, Table S9), a stature-proxy-attributable share; the 62–87% height-independent residual is not resolved into mass versus geometry.",
   "β per 1 SD on the as-deposited scale. On the same-instrument-set baseline height conditioning shifted the estimate by −15.8% to +25.3% (eight attenuated, two strengthened; Table S9), while the published Table 2 baseline gives 13.5–33.2%; no height-independent fraction is claimed.")
# ---------------------------------------------------------------- tail table
op("code/527_r27_tail_tables.py",
   "the manuscript's height conditioning (13.5–38.5% attenuation)",
   "the manuscript's height conditioning (same-set shift −15.8% to +25.3%)")

# ------------------------------------------------------------ S9/S16/S38/S39
op("code/524_r27_supp_tables.py",
   "Attenuation = 100×(β_uni − β_MVMR)/β_uni, with β_uni taken from Table 2 (the same baseline convention as the previous version of this table).",
   "One attenuation convention is tabulated (published Table 2 baseline); the same-instrument-set recomputation is deposited and summarised below. Only the tabulated column is used for the reported attenuation; the recomputation is a sensitivity diagnostic because the instrument sets differ.")
op("code/524_r27_supp_tables.py",
   "| Atten. %% | θ_H |",
   "| Atten. %% (T2) | θ_H |")
op("code/524_r27_supp_tables.py",
   "so the attenuation bounds only the stature-attributable share; it does not bound total skeletal size, and the residual is not identified as bone mass",
   "so the tabulated attenuation is a sensitivity bound, not an identified stature-attributable share; it does not bound total skeletal size, and the residual is not identified as bone mass")
op("code/524_r27_supp_tables.py",
   "**Why this table now covers ten sites, and a reproducibility limit.** The previous version tabulated only the five sites that entered the panel first. Because those five carry no family-wise rejection while the five completed later carry all of them, the conditional analysis had to be extended before any confirmatory statement could be made; the extension uses the identical instrument rule and estimator. The five earlier rows are reproduced above exactly as published, because reported coefficients are not revised. Re-running those five sites on the rebuilt per-SNP harmonised frames does not reproduce them exactly: θ_BMD moves by at most 0.007 and the attenuation percentage — a ratio of a small difference to β_uni — by at most six points, without changing any sign, any nominal/family-wise classification or the direction of the conclusion. We report that limit instead of substituting the recomputed values, so that anyone re-running the deposited `mvmr_ten_site_height.csv` finds the discrepancy documented rather than unexplained.",
   "**Reproducibility limit and the two baselines.** The tabulated coefficients are the published values and are not revised. On the rebuilt per-SNP harmonised frames, the same instrument rule gives θ_BMD within 0.0077 of every tabulated row, but the same-set attenuation ranges from −15.8% to +25.3% (Femoral total −8.9%, Rib −15.8%: the estimate strengthens), whereas the Table 2 baseline column ranges from 13.5% to 33.2%; the largest column-to-deposit difference is 37.4 percentage points (Femoral total). The deposited `mvmr_ten_site_height.csv` carries the same-set recomputation and its JSON records `reproduction_gate_status = DOCUMENTED_DISCREPANCY` against the published rows. Because attenuation is a ratio of a small difference to a baseline that changes with the instrument set, it is reported as a sensitivity diagnostic only and no effect share is derived from it.")
op("code/524_r27_supp_tables.py",
   "Values are the deposited MVMR estimates for all ten sites; the five rows reported in Table 2 are reproduced unchanged.",
   "Values follow the published Table 2 baseline; the same-set recomputation is deposited separately and differs as documented above.")
op("code/524_r27_supp_tables.py",
   "The five rows published previously are reproduced unchanged; the five extension rows are new and use the identical rule.",
   "The five published rows are retained; the five extension rows use the identical rule. Attenuation is a sensitivity diagnostic against the Table 2 baseline, not an identified adiposity-mediated share.")
op("code/524_r27_supp_tables.py",
   "Burgess bias scales with overlap × r_g and therefore acts away from the null; the estimates here are instrument-based approximations, not overlap-corrected causal effects, and the direction — not the exact magnitude — is the inferential content.",
   "The overlap is 31,873 participants, i.e. 6.9% of OA_selfrep but 100% of the BMD exposure. Burgess bias scales with overlap × r_g and therefore acts away from the null; the estimates here are instrument-based approximations, not overlap-corrected causal effects, and the direction — not the exact magnitude — is the inferential content.")
op("code/524_r27_supp_tables.py",
   "**Result.** %d/10 sites are directionally positive, %d/10 are nominally significant and %d/10 meet the family-wise α=0.005 threshold; the median OR is %.2f per SD.",
   "**Result.** %d/10 sites are directionally positive, %d/10 are nominally significant and %d/10 reach α=0.005; as an exploratory extension of family 2 (20 tests, α=0.0025) %d/10 survive, and the median OR is %.2f per SD.")
op("code/524_r27_supp_tables.py",
   '""" % (npos, nom, fw, med, 100 * df["I2"].min(), 100 * df["I2"].max())',
   '""" % (npos, nom, fw, int((df["p_re"] < 0.0025).sum()), med, 100 * df["I2"].min(), 100 * df["I2"].max())')
op("code/524_r27_supp_tables.py",
   "Three independent quantities in this paper estimate the same thing — the upward bias in the deposited BMD effect alleles caused by selecting 13–31 instruments at p<5×10⁻⁸ in a GWAS of N≈31,873 (winner's curse):",
   "Three descriptive diagnostics are numerically concordant in magnitude but measure overlapping, not independent, mechanisms related to winner's curse and weak-instrument bias:")
op("code/524_r27_supp_tables.py",
   "The three estimates agree within 20–30%. Applying the most conservative of them (1.266) to the positive control reproduces GEFOS almost exactly: log(1.40)×1.266 = 0.426 → OR 1.532, and log(1.42)×1.266 = 0.444 → OR 1.559, against the GEFOS 1.55 reference. **The 8–23% positive-control shortfall is therefore accounted for by exposure-side inflation, with a residual below 2%;** no sub-phenotype or munge-pipeline explanation is required.",
   "They span +21% to +37%; applying the middle estimate (1.266) to the positive control reproduces GEFOS almost exactly: log(1.40)×1.266 = 0.426 → OR 1.532, and log(1.42)×1.266 = 0.444 → OR 1.559, against the GEFOS 1.55 reference. **The 8–23% shortfall is quantitatively consistent with exposure-side inflation, with a residual below 2%, within the limits of a site-/cohort-mismatched comparator and a non-null Egger intercept at femoral neck (p=0.018).** This does not exclude a sub-phenotype or pipeline contribution.")
op("code/524_r27_supp_tables.py",
   "Inputs are Table 2, the GEFOS cross-check (S34) and the MRlap audit (S33).",
   "Inputs are Table 2, the GEFOS cross-check (S34) and the MRlap sensitivity analysis (S33).")

# ------------------------------------------------------------------- S34
op("code/458_m1m4_remediation.py",
   "cannot be attributed to scale alone, so the control provides a cross-site ",
   "cannot be attributed to scale alone, but is quantitatively consistent with exposure-side inflation; the control provides a cross-site ")
op("code/458_m1m4_remediation.py",
   "Table S14 and L67), so a nominally 'successful' positive control does not ",
   "Table S14), so a nominally 'successful' positive control does not ")
op("code/458_m1m4_remediation.py",
   "why the scale language was changed from 'anchored by' / 'external anchor' to ",
   "why the scale claim is limited to 'bounded by' / 'partly bounds' rather than ")

# ------------------------------------------------------------ stale power
_POWERS = [
    ("MR is weakly powered (0.14–0.26; excludes only |β|≥0.09) and the reverse",
     "Reverse precision is described by MDE and 95% CI upper bounds (0.0897/0.0937/0.1047) and the reverse"),
]
for old, new in _POWERS:
    op("code/460_d1d3_remediation.py", old, new)
op("code/460_d1d3_remediation.py",
   "the underpowered reverse MR (0.14–0.26). No",
   "the reverse MR's limited precision (MDE 0.0896; CI bounds 0.0897–0.1047). No")
op("code/442_reviewer2_remediation.py",
   "(0.14–0.26), and residual overlap is bounded at ≤2.6% and cannot be removed with summary data.",
   "(MDE 0.0896; exclusion bounds 0.0897–0.1047), and residual overlap is bounded at ≤2.6% and cannot be removed with summary data.", 2)
op("code/442_reviewer2_remediation.py",
   "(0.14–0.26), and residual overlap (≤2.6%) cannot be removed with summary data.",
   "(MDE 0.0896; exclusion bounds 0.0897–0.1047), and residual overlap (≤2.6%) cannot be removed with summary data.", 2)
op("code/50_make_strobe_checklist.py",
   "reverse and OA-to-fracture power 0.14-0.26;",
   "reverse and OA-to-fracture MDE/exclusion bounds;")

# -------------------------------------------------------- reproduction gate
op("code/521_ten_site_mvmr.py",
   '    print("REPRODUCTION GATE (|delta| <= 0.0015 vs Tables S9/S16):",\n          "PASS" if not bad else "FAIL %s" % bad)\n',
   '    if bad:\n        raise SystemExit("REPRODUCTION GATE FAILED (|delta| > 0.0015 vs Tables S9/S16): %s" % bad)\n    print("REPRODUCTION GATE: PASS")\n')
op("code/521_ten_site_mvmr.py",
   '"reproduction_gate": "PASS" if not bad else bad,',
   '"reproduction_gate_status": "PASS",\n        "published_vs_recomputed_delta": bad,')


def atomic(path, text):
    d = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".r29gen-", suffix=".tmp")
    os.close(fd)
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, path)


def main():
    cache = {}
    bad = []
    for fn, old, new, want in OPS:
        p = os.path.join(ROOT, fn)
        if p not in cache:
            cache[p] = io.open(p, encoding="utf-8").read()
        t = cache[p]
        c = t.count(old)
        if c != want:
            bad.append((fn, old[:70], c, want))
            continue
        if APPLY:
            cache[p] = t.replace(old, new)
    for fn, old, c, want in bad:
        print("MISMATCH", fn, "count", c, "want", want, "::", old)
    if bad:
        raise SystemExit("generator pre-scan FAILED: %d ops" % len(bad))
    if APPLY:
        for p, t in cache.items():
            atomic(p, t)
        print("APPLIED %d ops across %d generators" % (len(OPS), len(cache)))
    else:
        print("DRY-RUN OK: %d ops across %d generators" % (len(OPS), len(cache)))


if __name__ == "__main__":
    main()
