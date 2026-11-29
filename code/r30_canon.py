# -*- coding: utf-8 -*-
"""R30 counted-zone canon.

Applied as the OUTERMOST canon layer: all historical r19..r29 layers run first,
then canon_r30 advances the R29 final text to the R30 semantic text.  Every pair
is old -> new where old is not a substring of new, so plain replace is idempotent.
"""

R30_CANON = [
    # P1-1: remove the false family-wise label; abstract already carries the
    # exploratory count.  Word count and numeric multiset are unchanged.
    ("Against self-reported OA the direction held at every site, 9/10 meeting family-wise significance (median OR 1.14; I² 21–45%; Table S38).",
     "Against self-reported OA the direction held at every site, 9/10 at exploratory α (median OR 1.14; I² 21–45%; Table S38)."),

    # P1-2: drop the排他式归因 without adding or removing numeric tokens.
    ("That gap is neither sampling error nor sub-phenotype:",
     "That gap is exposure-side inflation within comparator limits:"),

    # P1-3: compatibility language, not mechanism identification.  Same token count.
    ("so attenuation reflects size confounding, not dilution.",
     "so attenuation is size-consistent, not simple dilution."),

    # P1-9: novelty claim aligned with the cover letter.  Same token count.
    ("Among the first direct MR tests of OA→any-fracture, it excludes large but not moderate effects.",
     "One of few direct MR tests of OA→any-fracture, it excludes large but not moderate effects."),

    # P0-1 companion: the Figure S16 legend must stop treating 0.09 as an
    # exclusion bound.  The literal token 0.09 is preserved for multiset parity.
    (" **Supplementary Figure S16.** Statistical power of the two-sample MR design. Filled blue circles are the seven well-powered pairs; red open circles the three null pairs (excluding only |β|≥0.09).",
     " **Supplementary Figure S16.** Design sensitivity of the two-sample MR design. Filled blue bars are pairs above the MDE; red open bars are the three null pairs (0.09 is MDE, not the exclusion bound)."),
]


def canon_r30(text):
    # Plain replace, NOT a forward cursor: declaration order need not match
    # document order (the R29 lesson in code/r29_canon.py).
    for old, new in R30_CANON:
        text = text.replace(old, new)
    return text
