#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R29 counted-zone canon: R27/R28 text -> audited R29 text.

Cursor-style replacements (one forward pass) keep the module idempotent and
avoid the insertion-drift failure mode seen with r28's first draft.
"""

R29_CANON = [
    # abstract
    ("and with lower fracture risk (OR 1.40, 95% CI 1.34–1.46 per SD higher BMD; p=3.7×10⁻⁵¹).",
     "and with lower fracture risk (OR 1.40, 95% CI 1.34–1.46 per SD lower BMD; p=3.7×10⁻⁵¹)."),
    ("under random effects 7/10 were nominal and 5/10 family-wise.",
     "under random effects 7/10 were nominal and 5/10 family-wise (extension-only)."),
    ("Height conditioning attenuated it by 14–39% at all ten sites, leaving 6/10 nominal and 3/10 family-wise; BMI left 8/10 and 4/10, so 62–87% is height-independent and not BMI-mediated in MVMR.",
     "Height conditioning shifted it by −15.8% to +25.3% (eight attenuated, two strengthened), leaving 6/10 nominal and 3/10 family-wise; BMI left 8/10 and 4/10, so no height-independent share is claimed."),
    ("A second OA definition (self-reported) reproduced the direction at all ten sites (9/10 family-wise; median OR 1.14).",
     "A second OA definition (self-reported) reproduced direction at all ten sites (9/10 at α=0.005, exploratory; median OR 1.14)."),
    ("Reverse estimates excluded only |β| above their upper confidence bounds.",
     "Reverse estimates excluded only |β| above their CI bounds."),
    ("MRlap moved all ten estimates away from the null (median 20.5%);",
     "MRlap moved all ten estimates from the null (median 20.5%);"),
    ("One genetically indexed bone phenotype shows opposing bone and joint effects, 62–87% height-independent by estimate; BMI leaves it positive (collider-prone bound).",
     "One genetically indexed bone phenotype shows opposing bone and joint effects; height and BMI conditioning leave the joint estimate positive (collider-prone bounds)."),
    # highlights
    ("- Size pathway 13.5–38.5%; 62–87% height-independent by estimate, not BMI-mediated.",
     "- Size pathway: height shifted estimates −15.8% to +25.3%; no share claimed."),
    # body
    ("How much of the BMD→OA effect is skeletal size? Height conditioning attenuated it 13.5–38.5% at all ten sites against the Table 2 baseline (Tables S9/S10, Fig. S10), leaving 62–87% height-independent; the five later sites attenuated no more (15.4–28.5%) than the primary ones (13.5–33.2%), so their larger effects are not a stature artefact.",
     "How much of the BMD→OA effect is skeletal size? On the same-set baseline height conditioning shifted it by −15.8% to +25.3% (Tables S9/S10, Fig. S10), eight attenuating and two strengthening; the published Table 2 baseline gives 13.5–33.2%, so no height-independent share is claimed."),
    ("BMI raises joint- but not bone-endpoint risk, so the height-independent residual is not BMI-mediated.",
     "BMI raises joint- but not bone-endpoint risk, so the residual mediator is still unidentified."),
    ("Conditioning on height attenuated the effect by 13.5–38.5% (fracture control −1.7% to −3.0%)",
     "Conditioning on height shifted the effect by −15.8% to +25.3% (eight attenuated, two strengthened; fracture control −1.7% to −3.0%)"),
    ("β per 1 SD on the as-deposited scale. Height-attributable fraction 13.5–38.5% across the ten sites (13.5–33.2% at the five tabulated here, 15.4–28.5% at the five extension sites, Table S9), a stature-proxy-attributable share; the 62–87% height-independent residual is not resolved into mass versus geometry.",
     "β per 1 SD on the as-deposited scale. On the same-instrument-set baseline height conditioning shifted the estimate by −15.8% to +25.3% (eight attenuated, two strengthened; Table S9), while the published Table 2 baseline gives 13.5–33.2%; no height-independent fraction is claimed."),
    ("62–87% is height-independent by point estimate and not BMI-mediated (collider-prone bound);",
     "no height-independent share is claimed because height and BMI were conditioned separately (collider-prone bound);"),
    ("the manuscript's height conditioning (13.5–38.5% attenuation)",
     "the manuscript's height conditioning (same-set shift −15.8% to +25.3%)"),
]


def canon_r29(text):
    # Every replacement is old -> new where old is not a substring of new, so
    # plain replace is idempotent; a forward cursor would skip pairs whose
    # document order differs from the declaration order (L103 vs L222).
    for old, new in R29_CANON:
        text = text.replace(old, new)
    return text


if __name__ == "__main__":
    print("r29 canon pairs:", len(R29_CANON))
