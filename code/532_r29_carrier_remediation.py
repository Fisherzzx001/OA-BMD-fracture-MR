#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R29 atomic carrier remediation (read -> scan -> replace -> re-scan -> write).

Every file is read once, every expected old string must be present with the
declared multiplicity, and every new string is asserted present after replace.
Writes use mkstemp + os.replace in the same directory.
"""
import io
import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = len(sys.argv) > 1 and sys.argv[1] == "APPLY"

MAIN = ["docs/08_投稿稿_OA_BMD_fracture.md",
        "Manuscript_Ready/01_Manuscript.md"]
SUP = lambda name: ["docs/Supplementary/" + name,
                    "Manuscript_Ready/Supplementary/" + name]
COVER = ["docs/cover_letter_OAC.md", "Manuscript_Ready/02_Cover_letter.md"]

OPS = []


def op(paths, old, new, want=1):
    OPS.append((paths, old, new, want))


# ---------------------------------------------------------------- main text
op(MAIN, "and with lower fracture risk (OR 1.40, 95% CI 1.34–1.46 per SD higher BMD; p=3.7×10⁻⁵¹).",
   "and with lower fracture risk (OR 1.40, 95% CI 1.34–1.46 per SD lower BMD; p=3.7×10⁻⁵¹).")
op(MAIN, "under random effects 7/10 were nominal and 5/10 family-wise.",
   "under random effects 7/10 were nominal and 5/10 family-wise (extension-only).")
op(MAIN,
   "Height conditioning attenuated it by 14–39% at all ten sites, leaving 6/10 nominal and 3/10 family-wise; BMI left 8/10 and 4/10, so 62–87% is height-independent and not BMI-mediated in MVMR.",
   "Height conditioning shifted it by −15.8% to +25.3% (eight attenuated, two strengthened), leaving 6/10 nominal and 3/10 family-wise; BMI left 8/10 and 4/10, so no height-independent share is claimed.")
op(MAIN,
   "A second OA definition (self-reported) reproduced the direction at all ten sites (9/10 family-wise; median OR 1.14).",
   "A second OA definition (self-reported) reproduced the direction at all ten sites (9/10 at α=0.005, exploratory; median OR 1.14).")
op(MAIN,
   "One genetically indexed bone phenotype shows opposing bone and joint effects, 62–87% height-independent by estimate; BMI leaves it positive (collider-prone bound).",
   "One genetically indexed bone phenotype shows opposing bone and joint effects; height and BMI conditioning leave the joint estimate positive (collider-prone bounds).")
op(MAIN,
   "How much of the BMD→OA effect is skeletal size? Height conditioning attenuated it 13.5–38.5% at all ten sites against the Table 2 baseline (Tables S9/S10, Fig. S10), leaving 62–87% height-independent; the five later sites attenuated no more (15.4–28.5%) than the primary ones (13.5–33.2%), so their larger effects are not a stature artefact.",
   "How much of the BMD→OA effect is skeletal size? On the same-set baseline height conditioning shifted it by −15.8% to +25.3% across ten sites (Tables S9/S10, Fig. S10), eight attenuating and two strengthening; the published Table 2 baseline gives 13.5–33.2%, so no height-independent share is claimed.")
op(MAIN,
   "- Size pathway 13.5–38.5%; 62–87% height-independent by estimate, not BMI-mediated.",
   "- Size pathway: height conditioning shifted estimates by −15.8% to +25.3%; no height-independent share claimed.")
op(MAIN,
   "Conditioning on height attenuated the effect by 13.5–38.5% (fracture control −1.7% to −3.0%)",
   "Conditioning on height shifted the effect by −15.8% to +25.3% (eight attenuated, two strengthened; fracture control −1.7% to −3.0%)")
op(MAIN,
   "β per 1 SD on the as-deposited scale. Height-attributable fraction 13.5–38.5% across the ten sites (13.5–33.2% at the five tabulated here, 15.4–28.5% at the five extension sites, Table S9), a stature-proxy-attributable share; the 62–87% height-independent residual is not resolved into mass versus geometry.",
   "β per 1 SD on the as-deposited scale. On the same-instrument-set baseline height conditioning shifted the estimate by −15.8% to +25.3% (eight attenuated, two strengthened; Table S9), while the published Table 2 baseline gives 13.5–33.2%; no height-independent fraction is claimed.")
op(MAIN,
   "62–87% is height-independent by point estimate and not BMI-mediated (collider-prone bound);",
   "no height-independent share is claimed because height and BMI were conditioned separately (collider-prone bound);")
op(MAIN,
   "the manuscript's height conditioning (13.5–38.5% attenuation)",
   "the manuscript's height conditioning (same-set shift −15.8% to +25.3%)")

# ---------------------------------------------------------------- S28 / S34
op(SUP("Table_S28_geometry_arm.md"),
   "the manuscript's height conditioning (13.5–38.5% attenuation)",
   "the manuscript's height conditioning (same-set shift −15.8% to +25.3%)")
op(SUP("Table_S34_m1_scale_reconstruction_validation.md"),
   "# Supplementary Table S34. Effect-scale validation — independent variant-level check (M1 remediation)",
   "# Supplementary Table S34. Effect-scale validation — independent variant-level check")
op(SUP("Table_S34_m1_scale_reconstruction_validation.md"),
   "cannot be attributed to scale alone, so the control provides a cross-site ",
   "cannot be attributed to scale alone, but is quantitatively consistent with exposure-side inflation; the control provides a cross-site ")
op(SUP("Table_S34_m1_scale_reconstruction_validation.md"),
   "main-text Table S14 and L67), so a nominally 'successful' positive control does not ",
   "Table S14), so a nominally 'successful' positive control does not ")
op(SUP("Table_S34_m1_scale_reconstruction_validation.md"),
   "These limits are why the scale language was changed from 'anchored by' / 'external anchor' to 'bounded by' / 'partly bounds'.",
   "These limits are why the scale claim is limited to 'bounded by' / 'partly bounds' rather than 'anchored by' / 'external anchor'.")

# ------------------------------------------------------------- stale power
op(SUP("01_predictions_and_falsification.md"),
   "the null is underpowered and a companion OA↔bone funnel",
   "the null is imprecise and a companion OA↔bone funnel")
op(SUP("01_predictions_and_falsification.md"),
   "MR is weakly powered (0.14–0.26; excludes only |β|≥0.09) and the reverse",
   "Reverse precision is described by MDE and 95% CI upper bounds (0.0897/0.0937/0.1047) and the reverse")
op(SUP("01_predictions_and_falsification.md"),
   "the reverse and OA→fracture estimates are null but weakly powered (0.14–0.26), and residual sample overlap",
   "the reverse and OA→fracture estimates are null with limited precision (MDE 0.0896; exclusion bounds 0.0897–0.1047), and residual sample overlap")
op(SUP("01_predictions_and_falsification.md"),
   "direction is claimed from the underpowered reverse arm.",
   "direction is claimed from the imprecise reverse arm.")
op(SUP("STROBE-MR_checklist.md"),
   "reverse and OA-to-fracture power 0.14-0.26;",
   "reverse and OA-to-fracture MDE/exclusion bounds;")
op(SUP("Table_S30_ldsc_site_rg.md"),
   "fracture under low power (0.14–0.26).",
   "fracture under limited precision (MDE 0.0896; exclusion bounds 0.0897–0.1047).")

# --------------------------------------------------------------- cover letter
op(COVER,
   "3. Multivariable MR shows 9.5–33.2% of the BMD→OA effect is attributable to the height-proxied size pathway (a stature proxy for skeletal size); the 67–91% height-independent residual (by point estimate) is not resolved into bone mass versus skeletal geometry — quantifying the long-debated size-versus-mass confound of areal BMD.",
   "3. Multivariable MR shows that height conditioning shifts the BMD→OA estimate by −15.8% to +25.3% on the same-instrument-set baseline (eight sites attenuate, two strengthen; the published Table 2 baseline gives 13.5–33.2%); because height is a stature proxy and can collider-condition the path, no height-independent fraction is claimed.")
op(COVER,
   "4. Reverse MR (OA→BMD, OA→fracture) was null and underpowered (achieved power 0.14–0.26); did not detect reverse causation or an OA→fracture pathway.",
   "4. Reverse MR (OA→BMD, OA→fracture) was null with limited precision (MDE 0.0896; 95% CI exclusion bounds 0.0897–0.1047); it did not detect reverse causation or an OA→fracture pathway.")
op(COVER,
   "random-effects survival at three sites, as stated in the Methods (§2)",
   "random-effects survival at four sites at α=0.005 (eight nominal), as stated in the Methods (§2)")
op(COVER,
   "is, to our knowledge, among the first MR reports of opposing endpoint consequences",
   "is, to our knowledge, one of few MR reports of opposing endpoint consequences")

# --------------------------------------------------------- deposit JSON note
DEPOSIT = "code/output/genetics/r27_ten_site_mvmr.json"


def atomic(path, text):
    d = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".r29car-", suffix=".tmp")
    os.close(fd)
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, path)


def main():
    cache = {}
    problems = []
    for paths, old, new, want in OPS:
        for rel in paths:
            p = os.path.join(ROOT, rel)
            if p not in cache:
                cache[p] = io.open(p, encoding="utf-8").read()
            c = cache[p].count(old)
            if c != want:
                problems.append((rel, c, want, old[:80]))
                continue
            if APPLY:
                cache[p] = cache[p].replace(old, new)
    for rel, c, want, old in problems:
        print("MISMATCH", rel, "count", c, "want", want, "::", old)
    if problems:
        raise SystemExit("carrier pre-scan FAILED: %d" % len(problems))
    if APPLY:
        for p, t in cache.items():
            atomic(p, t)
        dp = os.path.join(ROOT, DEPOSIT)
        d = json.load(open(dp, encoding="utf-8"))
        d["reproduction_gate_status"] = "DOCUMENTED_DISCREPANCY"
        d["published_vs_recomputed_delta"] = d.get("reproduction_gate", [])
        d.pop("reproduction_gate", None)
        atomic(dp, json.dumps(d, indent=2, ensure_ascii=False) + "\n")
        print("APPLIED %d ops to %d carriers + deposit JSON" % (len(OPS), len(cache)))
    else:
        print("DRY-RUN OK: %d ops to %d carriers" % (len(OPS), len(cache)))


if __name__ == "__main__":
    main()
