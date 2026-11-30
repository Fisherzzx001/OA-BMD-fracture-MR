# -*- coding: utf-8 -*-
"""R31 counted-zone canon.

Applied as the OUTERMOST canon layer (after r30): all historical r19..r30 layers
run first, then canon_r31 advances the R30 text to the R31 wording.  Every pair
is old -> new where old is not a substring of new, so plain replace is
idempotent and declaration order need not match document order.

The single numeric change is the addition of the confirmatory threshold 0.005
(multiset 4201 -> 4251); all body-zone edits are word-neutral.
"""

R31_CANON = [
    # P1-2: 0.005 is the confirmatory family threshold; the exploratory
    # extension is 0.0025 (7/10).  Identical wording to the abstract.
    ("9/10 at exploratory α",
     "9/10 at α=0.005, exploratory"),

    # P2-2: non-significance is uninformative about pleiotropy, not a
    # post-hoc power statement.
    ("is underpowered and means undetected",
     "is uninformative and means undetected"),

    # P1-1: 0.09 is the MDE, not the reverse-MR exclusion bound, and the
    # Steiger null is non-discriminating rather than under-powered.
    ("the reverse-MR bound is only |β|≥0.09 and the reverse Steiger is underpowered",
     "the reverse-MR MDE is |β|≥0.09 and the reverse Steiger test is non-discriminating"),

    # P2-1: dashed arrows are null-or-uninformative, matching the figure footer
    # ("bounded by 95% CI limits") and the Table 3 note.
    ("dashed grey arrows denote null or underpowered relationships",
     "dashed grey arrows denote null or uninformative relationships"),

    # P1-3: the redrawn panel b has three solid orange bars, not open red marks.
    ("Filled blue bars are pairs above the MDE; red open bars are the three null pairs",
     "Filled blue bars are pairs above the MDE; orange filled bars are the three null pairs"),
]


def canon_r31(text):
    for old, new in R31_CANON:
        text = text.replace(old, new)
    return text
