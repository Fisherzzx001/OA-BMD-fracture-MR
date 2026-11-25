# -*- coding: utf-8 -*-
"""Round-21 authorized byte-lock canon (single source for code/465, 467, 469).

R21/P1-4 legitimately edits five counted spans of docs/08.  All five are
word-neutral (3994 body / 344 abstract) but NOT digit-neutral: the G6 outcome
scale factor (x3.3882) had never reached the knee-OA power sentence, and the
BMI-MVMR attenuation range moves in the last decimal once the Table 2 baseline
is taken from AUDIT_mr_recomputed.csv instead of the doubly-rounded
pre-G6 value.

  1. knee-OA power sentence:  expected z 0.85 -> median 1.0 / max 2.9,
                              N needed ~5x10^7 -> ~4x10^6
  2./3./4. BMI attenuation:   -3.7..46.0 -> -3.8..45.9 (abstract + body)
  5. positive control:        0.9% -> 1.0%
  6. F2 pooled paragraph:     add the random-effects pooled estimates (P1-1)
  7.-10. abstract:            balance the strontium trial disclosure (P1-2), paid for by
                              three word-neutral compressions (abstract 344 -> 347).

These gates compare zones byte-for-byte against pre-remediation snapshots, so
the snapshot must be advanced by exactly these substitutions.  Any other drift
remains a hard byte- and multiset-level failure: code/469 compares the
worktree multiset against the multiset of the *canon-advanced* snapshot, so an
undeclared digit change still fails.

Idempotent: each op skips when its NEW marker is already present.
"""

R21_BODY_CANON = [
    ("under the MR estimate the expected knee-OA z at the strongest instrument is 0.85, "
     "and genome-wide significance would need ~5×10⁷ participants.",
     "MR-expected knee-OA z is 1.0 at the median locus and 2.9 at the strongest, "
     "and genome-wide significance would need ~4×10⁶ participants."),
    ("(−3.7% to 46.0% attenuation)", "(−3.8% to 45.9% attenuation)"),
    ("attenuating −3.7% to 46.0% — below", "attenuating −3.8% to 45.9% — below"),
    ("(46.0% vs 13.5%)", "(45.9% vs 13.5%)"),
    ("The positive control moved 0.9%", "The positive control moved 1.0%"),
    # P1-1 (F2 pooled): report the random-effects pooled estimate alongside the
    # fixed-effect one; the paragraph sits in the supplementary block, so this is
    # multiset-relevant but outside the word-counted abstract/body zones.
    ("Hip OA: pooled beta +0.0186 (SE 0.0090), OR 1.019 (1.001-1.037); across-mode "
     "heterogeneity Q = 81.1 (8 df), I2 = 90%. Knee OA: pooled beta -0.0130 "
     "(SE 0.0072), OR 0.987 (0.973-1.001); Q = 56.5 (8 df), I2 = 86%.",
     "Hip OA: fixed-effect pooled beta +0.0186 (SE 0.0090), OR 1.019 (1.001-1.037); "
     "across-mode heterogeneity Q = 81.1 (8 df), I2 = 90%, so the random-effects "
     "pooled estimate is null (beta +0.003, SE 0.029, OR 1.003, 0.947-1.062, p=0.93). "
     "Knee OA: fixed-effect pooled beta -0.0130 (SE 0.0072), OR 0.987 (0.973-1.001); "
     "Q = 56.5 (8 df), I2 = 86%; random-effects beta -0.019 (SE 0.020), OR 0.981 "
     "(0.944-1.020), p=0.34."),
    # P1-2 (abstract): balance the strontium/trial disclosure; three word-neutral
    # compressions elsewhere in the abstract pay for it (344 -> 347 of 350).
    ("One genetically indexed bone phenotype is protective at the whole-bone endpoint and "
     "harmful at the joint endpoint, 67–91% survives height conditioning",
     "One genetically indexed bone phenotype protects bone and harms the joint, "
     "67–91% survives height conditioning"),
    ("Reverse estimates were non-significant and underpowered (power 0.14–0.26), giving no "
     "directional evidence.",
     "Reverse estimates were non-significant and underpowered (power 0.14–0.26)."),
    ("The joint effect is modest per SD (OR 1.06–1.10 areal BMD, ±20% scale uncertainty)",
     "The joint effect is modest per SD (OR 1.06–1.10 areal BMD, ±20% scale uncertainty)"),
    ("and reported benefit, yet three years is not lifelong exposure.",
     "and reported benefit, though strontium's DXA artefact, cardiovascular restriction and "
     "null osteophyte findings qualify it; three years is not lifelong exposure."),
    ("BMD sites inter-correlated strongly (r_g 0.69–0.96)", "BMD sites inter-correlated (r_g 0.69–0.96)"),
    # P1-1: the interpretation must follow the random-effects null, not the
    # fixed-effect significance that I2=90% does not support.
    ("The pooled geometry arm is an order of magnitude smaller than the BMD arm and "
     "direction-inconsistent (hip and knee pooled estimates have opposite signs), so hip "
     "geometry does not account for the BMD->OA effect.",
     "The pooled geometry estimates are an order of magnitude smaller than the BMD arm, are "
     "opposite in sign between hip and knee, and are null under the governing random-effects "
     "convention, so hip geometry does not account for the BMD->OA effect."),
    # P1-1 companion: restore the conditional-F qualifier that the standalone S28
    # carried but the inline block had lost (code/454 N9 locks it).
    ("The conditional BMD coefficients are therefore non-informative for direction; "
     "cross-mode pooling is not attempted",
     "The conditional BMD coefficients are therefore non-informative for direction under "
     "conditional F<4 (and not magnitude-precise); cross-mode pooling is not attempted"),
    # ---- R21 P2 batch (docs/164 P2-1/P2-2/P2-8), all word-neutral --------------
    # P2-2: "all p>0.24" was written when only the five BMD->OA pairs existed; with
    # ten pairs the intercept minimum is 0.018.  Scope the claim and pay for it by
    # tightening the positive-control clause in the same sentence.
    ("MR-Egger non-significance (all p>0.24) is underpowered for pleiotropy and means "
     "undetected, not absent; this is contingent on a positive control that itself carries "
     "directional pleiotropy",
     "MR-Egger non-significance (BMD→OA intercepts all p>0.24) is underpowered for pleiotropy "
     "and means undetected, not absent; this is contingent on a positive control carrying "
     "directional pleiotropy"),
    # P2-8: "≤0.005 at each" contradicted the GDF5 range quoted later in the same
    # sentence.  Name the two loci the bound covers and leave GDF5 to its own range.
    ("PP.H4 ≤0.005 at each; e.g. WNT16", "PP.H4 ≤0.005 at WNT16 and SOX6; e.g. WNT16"),
    ("one lumbar GDF5 locus reverses this endpoint split", "one lumbar GDF5 locus reverses this split"),
    ("the same instrument set shares causal variants with bone but not joint",
     "the same instruments share causal variants with bone but not joint"),
    # P2-1: the two nominal reverse pairs come from the MRlap sensitivity, not from
    # the primary MR; say so inside the abstract (paid for by dropping "analysed").
    ("MRlap moved ten from the null (median 20.5%): two reverse pairs nominal, unconfirmed",
     "MRlap moved ten from the null (median 20.5%); two reverse pairs nominal there, unconfirmed"),
    ("raised knee-OA risk directionally at all five analysed sites",
     "raised knee-OA risk directionally at all five sites"),
]


def canon_r21(text):
    """Advance a snapshot already passed through canon_r20 to the R21 state."""
    for old, new in R21_BODY_CANON:
        if new in text:
            continue
        if old in text:
            text = text.replace(old, new)
    return text
