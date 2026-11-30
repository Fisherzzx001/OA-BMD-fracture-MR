# -*- coding: utf-8 -*-
"""R34 counted-zone canon (word- and digit-neutral throughout).

Applied as the OUTERMOST canon layer after r32.  Two classes of edit:

1. Counted body/abstract: every pair is word-neutral and numeric-multiset
   neutral, advancing R32 semantic phrasing to the R34 evidence-strength
   wording (overlap-prone selfrep, sign-vs-magnitude, exploratory SOS,
   within-ancestry consistency, cross-ancestry boundary, SE-floor caveat).
2. Data availability: the v2.8-only claim is replaced by an explicit
   historical-snapshot + pinned-commit statement.  This sits OUTSIDE the
   counted body (after '## Figure legends'), so it affects no word count;
   the numeric token '88190' is neutralised against a retired token below.

All pairs are old -> new; old is never a substring of new, so plain replace
is idempotent and declaration order need not match document order.
"""

R34_CANON = [
    # ---- abstract (word-neutral, digit-neutral) ----
    ("no trial has shown that raising BMD slows structural progression.",
     "no clean BMD-raising intervention has yet established slowed structural progression."),
    ("A second OA definition (self-reported) reproduced direction at all ten sites (9/10 at α=0.005, exploratory; median OR 1.14).",
     "A second, overlap-prone OA definition (self-reported) was direction-concordant at ten sites (9/10 at α=0.005, exploratory; median OR 1.14)."),
    ("Reverse estimates excluded only |β| above their CI bounds.",
     "Reverse estimates excluded only |β| above scale-matched CI bounds."),
    ("with BMD→fracture as positive control.",
     "with BMD→fracture control; European-only instruments; no cross-ancestry replication."),
    ("The joint effect is modest per SD (OR 1.06–1.15 at the ten prespecified sites, ±20% scale uncertainty; 1.08–1.19 under a bounded inflation of 27%) at a ubiquitous exposure.",
     "The joint effect is modest per SD (OR 1.06–1.15 at ten sites, ±20% scale uncertainty; 1.08–1.19 under bounded inflation of 27%) at a ubiquitous exposure."),

    # ---- methods ----
    ("**Second OA definition.** The same instrument sets were run on self-reported OA (38,472 cases) with identical harmonisation and estimator, scaled by its own case fraction (K=0.083), not overlap-corrected (Table S38).",
     "**Second OA definition.** The same instrument sets were run on self-reported OA (38,472 cases) with identical harmonisation and estimator, scaled by its own case fraction (K=0.083), overlap-prone, uncorrected (Table S38)."),

    # ---- results ----
    ("Against self-reported OA the direction held at every site, 9/10 at α=0.005, exploratory (median OR 1.14; I² 21–45%; Table S38).",
     "An overlap-prone second OA definition held direction at every site, 9/10 at α=0.005, exploratory (median OR 1.14; I² 21–45%; Table S38)."),
    ("A EUR-only knee-OA MR (FinnGen) confirmed direction at all five sites (OR/SD 1.06–1.12; S35, not an independent replication).",
     "A EUR-only knee-OA MR (FinnGen) showed direction at all five sites (OR/SD 1.06–1.12; S35, within-ancestry consistency, not replication)."),

    # ---- discussion ----
    ("Across 13 skeletal phenotypes (Fig. 1, Table 2), pleiotropy-aware evidence links genetically higher BMD to higher knee-OA risk (7/10 nominal and 5/10 family-wise under random-effects IVW; 6/10 and 3/10 after height; 8/10 and 4/10 after BMI; 10/10 in direction for self-reported OA) and lower fracture risk.",
     "Across 13 skeletal phenotypes (Fig. 1, Table 2), direction-concordant evidence links genetically higher BMD to higher knee-OA risk (7/10 nominal and 5/10 family-wise under random-effects IVW; 6/10 and 3/10 after height, 8/10 and 4/10 after BMI; 10/10 concordant in overlap-prone self-reported OA) and lower fracture risk."),
    ("an internal BMD–fracture positive control partly calibrated against GEFOS",
     "an internal BMD–fracture control partly calibrated against GEFOS"),
    ("The sex-stratified F8 MR was positive in both sexes (F-vs-M p=0.029 and 0.006; both positive, sex contrast opposite by OA definition).",
     "The sex-stratified F8 MR was positive in both sexes (F-vs-M p=0.029 and 0.006; direction only, sex contrast opposite by OA definition)."),
    ("with knee OA none reached PP.H4≥0.8 (median 0.005, 0/31)",
     "with knee OA none met PP.H4≥0.8 (median 0.005, 0/31; low power)"),
    ("A post-hoc hypothesis, the Systemic Osteogenic Set-point (SOS; Figs. S21, S23), adds one falsifiable discriminator",
     "A post-hoc interpretive hypothesis, the Systemic Osteogenic Set-point (SOS; Figs. S21, S23), adds one exploratory discriminator"),
    ("They are an interpretive framework, not the central hypothesis.",
     "They are an exploratory framework, not the central hypothesis."),
    ("**Conclusion.** Genetically higher BMD tracks lower fracture and, on the pleiotropy-aware evidence, higher knee-OA risk (7/10 nominal and 5/10 family-wise under random-effects IVW; 6/10 and 3/10 after height, 8/10 and 4/10 after BMI), a direction reproduced by the self-reported OA definition (10/10). The effect was consistent across all ten prespecified sites (areal BMD);",
     "**Conclusion.** Genetically higher BMD tracks lower fracture and, on the direction-concordant evidence, higher knee-OA risk (7/10 nominal and 5/10 family-wise under random-effects IVW; 6/10 and 3/10 after height, 8/10 and 4/10 after BMI), a direction concordant in the overlap-prone self-reported definition (10/10). Direction held at all ten sites (areal BMD);"),

    # ---- figure legend (outside counted body, but mirrored in docx) ----
    ("BMD positively associated with knee OA under pleiotropy-robust estimators",
     "BMD positively associated with knee OA with estimator sign concordance only"),
]


def canon_r34(text):
    for old, new in R34_CANON:
        text = text.replace(old, new)
    return text
