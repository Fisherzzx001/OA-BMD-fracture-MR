# -*- coding: utf-8 -*-
"""Round-19 authorized byte-lock canon (single source for code/465,467,469).

R19 legitimately edits the counted abstract/body zones.  These gates compare
zones byte-for-byte against a pre-remediation snapshot, so the snapshot must be
advanced by EXACTLY the authorized substitutions before comparison.  Any other
drift remains a hard byte-level failure.  Substitutions are the zone-A/zone-B
ops of code/487_r19_remediation.py; Highlights/after-legend ops are outside the
counted zones and are checked separately by code/488_r19_verify.py.

No reported beta/SE/p/OR/CI is touched; numeric multiset and word counts stay
at 3776 / 344 / 3994 (counted-zone text tokens); the narrow regex that excludes numeric-only tokens yields 3761.  Idempotent: safe before and after the R19 commit.
"""

R19_CANON = [
    # --- abstract (zone A), net 0 words, digit-neutral ---
    ("We quantified genetic sharing and MR effect estimates across 13 phenotypes, then examined",
     "We quantified genetic sharing across 13 phenotypes, with MR in seven, then examined"),
    ("under random effects 2 of 5 remained significant.",
     "under random effects 2/5 nominal, not family-wise confirmed."),
    ("MRlap moved all ten estimates further from the null (median 20.5%), reversing none.",
     "MRlap moved ten from the null (median 20.5%): two reverse pairs nominal, unconfirmed; none reversed."),
    ("Further configurations conditioned on height and BMI separately, applied MRlap overlap correction, and reverse MR.",
     "Further configurations conditioned on height and BMI, applied MRlap correction, and reverse MR."),
    # --- counted body (zone B), net 0 words, digit-neutral ---
    ("(2/5 sites significant under random-effects IVW)",
     "(2/5 nominal under random-effects IVW; family-wise unconfirmed)"),
    ("Knee OA as exposure gave non-significant effects on total-body BMD",
     "Knee OA as exposure gave non-significant effects on total-body BMD in primary MR"),
    ("(F-vs-M p=0.029 and 0.006; direction, not magnitude, consistent)",
     "(F-vs-M p=0.029 and 0.006; both positive, sex contrast opposite by OA definition)"),
    ("dual FDR/Bonferroni correction", "family-wise and FDR correction"),
    ("The IVW estimate is therefore not read as a single clean causal parameter",
     "The IVW estimate is not read as a single clean causal parameter"),
    ("one non-exclusive explanation is partial mediation by skeletal size",
     "one explanation is partial mediation by skeletal size"),
    ("This descriptive separation is explicitly neutral about whether",
     "This descriptive separation is neutral about whether"),
    ("so attenuation reflects size confounding, not dilution by a null covariate.",
     "so attenuation reflects size confounding, not dilution."),
    ("the reverse estimates exclude only |β| above 0.090–0.105;",
     "reverse estimates exclude only |β| above 0.090–0.105;"),
    ("but strontium inflates DXA areal BMD as a measurement artefact and is restricted for cardiovascular risk",
     "but strontium inflates DXA BMD as an artefact and is restricted for cardiovascular risk"),
]


def canon_r19(text):
    """Advance a PRE-remediation snapshot to the R19 landing state.

    Idempotence guard is directional: when `old` is a prefix/substring of
    `new` (e.g. "... total-body BMD" -> "... total-body BMD in primary MR"),
    the landed state still contains `old`.  Drive by the NEW marker first so
    re-applying after the commit cannot append the suffix twice.
    """
    for old, new in R19_CANON:
        # Case 1: old is a substring of new (e.g. "... total-body BMD" ->
        # "... total-body BMD in primary MR").  The landed text still carries
        # old, so the NEW marker must drive the idempotence guard.
        if new != old and new.count(old) > 0 and new in text:
            continue
        # Case 2: new is a substring of old (e.g. "the reverse estimates..."
        # -> "reverse estimates...").  Pre-state always carries new, so only
        # the OLD marker can drive; replacement removes old, hence idempotent.
        if old in text:
            text = text.replace(old, new)
    return text


# Standalone supplements also legitimately changed in R19 (they are outside
# counted zones but inside code/485's "dual == HEAD" byte lock).  Keep the
# snapshot advancement explicit and file-scoped; other drift still fails.
R19_SUPP_CANON = {
    "docs/Supplementary/Table_S27_hip_oa_replication.md": [
        ("Steiger-type directionality +0.312.",
         "An earlier aggregate-R² directionality ratio of +0.312 was withdrawn; "
         "Table S13 reports the verified Steiger z."),
    ],
    "docs/Supplementary/Table_S35_eur_only_mr.md": [
        ("An ancestry-restricted replication of the primary BMD→knee-OA MR.",
         "An ancestry-restricted consistency check of the primary BMD→knee-OA MR."),
        ("is a small-sample artefact with 10 instruments",
         "is a low-power, interpretation-uncertain estimate with 10 instruments"),
        ("not an independent replication", "not an independent cohort replication"),
    ],
}


def canon_r19_supp(rel, text):
    for old, new in R19_SUPP_CANON.get(rel, []):
        if old in text:
            text = text.replace(old, new)
    return text
