# -*- coding: utf-8 -*-
"""R32 counted-zone canon.

Applied as the OUTERMOST canon layer (after r31).  The only counted-zone edit
in R32 is the repair of two body cross-references that cited Table 3 for
per-SNP F even though Table 3 has no F column; the S9 embedded-block upgrade,
the legend-name fix and the checklist additions all sit outside the counted
zone (Figure legends / Supplementary Material).  No numeric value changes.
"""

R32_CANON = [
    ("Tables 3/S13", "Table S13"),
]


def canon_r32(text):
    for old, new in R32_CANON:
        text = text.replace(old, new)
    return text
