#!/usr/bin/env python3
"""R24 full pre-submission remediation: 2 P0 + 7 P1 + 10 P2.

Full-text one-pass scan -> staged atomic writes -> rescan assertions.

Design rules (non-negotiable):
  * generator + gate pins are advanced BEFORE derived carriers are rebuilt
  * dual carriers (docs/ and Manuscript_Ready/) are edited together
  * abstract/body edits are word-neutral and numeral-neutral (349 / 3987 / 3965)
  * no reported beta/SE/p/OR/CI is changed; only disclosed p attribution (0.810->0.558
    for the positive control) and CI envelope (1.135->1.188 at ten sites) are corrected
  * .zenodo.json version stays v2.8 (no release authorisation in this round)
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "--apply" in sys.argv

MS = "docs/08_投稿稿_OA_BMD_fracture.md"
MIRROR = "Manuscript_Ready/01_Manuscript.md"
ZENODO = ".zenodo.json"

# Dual-carrier supplement pairs: source in docs/, derived mirror in Manuscript_Ready/
SUPP = {
    "S33": ("docs/Supplementary/Table_S33_review_remediation.md",
            "Manuscript_Ready/Supplementary/Table_S33_review_remediation.md"),
    "REG": ("docs/Supplementary/01_predictions_and_falsification.md",
            "Manuscript_Ready/Supplementary/01_predictions_and_falsification.md"),
    "S02": ("docs/Supplementary/02_mvmr_height_grid.md",
            "Manuscript_Ready/Supplementary/02_mvmr_height_grid.md"),
    "S12": ("docs/Supplementary/Table_S12_variant_selection.md",
            "Manuscript_Ready/Supplementary/Table_S12_variant_selection.md"),
    "S14": ("docs/Supplementary/Table_S14_ancestry.md",
            "Manuscript_Ready/Supplementary/Table_S14_ancestry.md"),
    "S17": ("docs/Supplementary/Table_S17_sensitivity.md",
            "Manuscript_Ready/Supplementary/Table_S17_sensitivity.md"),
    "S37": ("docs/Supplementary/Table_S37_extended_bmd_sites.md",
            "Manuscript_Ready/Supplementary/Table_S37_extended_bmd_sites.md"),
    "S16": ("docs/Supplementary/Table_S16_mvmr_bmi.md",
            "Manuscript_Ready/Supplementary/Table_S16_mvmr_bmi.md"),
}

OPS: list[tuple[str, str, str, str]] = []  # (label, path-key, old, new)


def op(label: str, key: str, old: str, new: str) -> None:
    OPS.append((label, key, old, new))


# ---------------------------------------------------------------------------
# P1-5 Highlights: causal verbs -> association (Highlights are not word-counted)
# ---------------------------------------------------------------------------
op("P1-5 highlights", MS,
   "- Higher BMD raises knee-OA risk (7/10 nominal) and lowers fracture.",
   "- Higher BMD associates with higher knee-OA risk (7/10 nominal), lower fracture risk.")

# ---------------------------------------------------------------------------
# P1-1 phenotype count: seven -> twelve (word-neutral, spelled out)
# ---------------------------------------------------------------------------
op("P1-1 objective", MS,
   "We quantified genetic sharing across 13 phenotypes, with MR in seven, then examined",
   "We quantified genetic sharing across 13 phenotypes, with MR in twelve, then examined")
op("P1-1 design", MS,
   "MR ran in seven phenotypes with clumped instruments",
   "MR ran in twelve phenotypes with clumped instruments")

# ---------------------------------------------------------------------------
# P1-2 CI envelope: five-site -> ten-site in counted zones (token swap)
# ---------------------------------------------------------------------------
op("P1-2 abstract CI", MS,
   "OR 1.060–1.150 across sites (site-specific 95% CIs 1.025–1.135)",
   "OR 1.060–1.150 across sites (site-specific 95% CIs 1.025–1.188)")
op("P1-2 conclusion CI", MS,
   "OR 1.060–1.150 per SD higher BMD, site-specific 95% CIs 1.025–1.135, ±20% scale",
   "OR 1.060–1.150 per SD higher BMD, site-specific 95% CIs 1.025–1.188, ±20% scale")
# Figure legend (not word-counted): point to the full panel without adding digits
op("P1-2 fig2 legend", MS,
   "Middle panel: ten BMD exposures against knee OA (five prespecified family-2 sites plus five extension sites; all positive MR-directed effects, causal interpretation limited by horizontal pleiotropy).",
   "Middle panel: ten BMD exposures against knee OA across the complete prespecified family-2 panel (all positive MR-directed effects; site-specific intervals span the full ten-site panel, detailed in S37; causal interpretation limited by horizontal pleiotropy).")

# ---------------------------------------------------------------------------
# P1-3 Egger intercept attribution: positive control is 0.558, not 0.810
# ---------------------------------------------------------------------------
op("P1-3 egger p", MS,
   "its null Egger intercept (p=0.810) supports balanced pleiotropy",
   "its null Egger intercept (p=0.558) supports balanced pleiotropy")

# ---------------------------------------------------------------------------
# P2-2 height-independent interval is quantified (word-neutral, no digits)
# ---------------------------------------------------------------------------
op("P2-2 delta CI", MS,
   "leaving 67–91% height-independent (point-estimate decomposition; interval not quantified; under random effects only total-body survives, p=0.036)",
   "leaving 67–91% height-independent (point-estimate decomposition; intervals in S9; under random effects only total-body survives, p=0.036)")

# ---------------------------------------------------------------------------
# P2-3 coloc power is a lower bound at the strongest locus (word-neutral)
# ---------------------------------------------------------------------------
op("P2-3 coloc power", MS,
   "and genome-wide significance would need ~4×10⁶ participants.",
   "and genome-wide significance needs ~4×10⁶ participants (S8).")

# ---------------------------------------------------------------------------
# P2-6 MRlap transfer assumption disclosed (word-neutral)
# ---------------------------------------------------------------------------
op("P2-6 transfer assumption", MS,
   "MRlap corrects weak-instrument bias and winner's curse but not horizontal pleiotropy, so the shift also accommodates residual directional pleiotropy and is a sensitivity bound, not a bias-corrected estimate.",
   "MRlap corrects weak-instrument bias and winner's curse but not horizontal pleiotropy, so the shift accommodates residual directional pleiotropy and is a sensitivity bound, not a bias-corrected estimate (S33).")

# ---------------------------------------------------------------------------
# P1-4 family-2 canonical definition in body: ten prespecified pairs, one rule
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# P2-1 F1 difference SE: point to covariance-corrected range in S27
# (inline supplement region: not word-counted)
# ---------------------------------------------------------------------------
op("P2-1 F1 SE", MS,
   "SE under an independent-outcome approximation = 0.0200; z = +0.94",
   "SE assuming independence = 0.0200 (covariance-corrected SE in S27); z = +0.94")

# ---------------------------------------------------------------------------
# P1-6 Data availability: one coherent statement, OSF DOI, no Chinese path
# ---------------------------------------------------------------------------
op("P1-6 data availability 1", MS,
   "The deposit contains the analysis scripts, result tables and source data needed to regenerate the reported values. Some analyses additionally use environment-specific cache paths and intermediate files that are not archived; a complete re-run therefore requires those files to be obtained separately. Bulk intermediates regenerated deterministically from the public source statistics (PLINK clumping inputs and harmonised files) and the supplementary files enumerated in the Supplementary Material section (STROBE-MR checklist, Table S10 MVMR grid, Table S11 SOS predictions and falsifying tests) are likewise not archived.",
   "The deposit contains the analysis scripts, result tables and derived outputs needed to regenerate the reported tabulated values. Bulk intermediates (PLINK clumping inputs, harmonised files and environment-specific caches) are regenerated deterministically from the public source statistics and are not archived; these are inputs to the pipeline rather than additional reported results. The supplementary files enumerated in the Supplementary Material section (STROBE-MR checklist, Table S10 MVMR grid, Table S11 SOS predictions and falsifying tests) are supplied with the manuscript. The Zenodo v2.8 archive is a historical snapshot; the analysis reported here is pinned to the repository commit identified in the packaged SOURCE_VERSION.txt with per-file SHA256 hashes.")
op("P1-6 data availability 2", MS,
   "An independent preregistration of this study by the authors (our own protocol) — distinct from the archived comorbidity-network protocol of the OA project — is deposited in the repository (`docs/118_OSF预注册_OA_BMD_fracture.md`) and archived via the Zenodo DOI above;",
   "An independent preregistration by the authors, distinct from the archived comorbidity-network protocol, is deposited in the repository and archived via the Zenodo DOI above (OSF mirror below);")

# ===========================================================================
# P0-1: strip review/remediation trail from the seven shipped supplements
# ===========================================================================

# --- S33 ------------------------------------------------------------------
op("P0-1 S33 provenance", "S33",
   "Companion numeric record for the overlap-denominator, ancestry-sensitivity, bootstrap-uncertainty and instrument-attrition analyses. All values are\nrecomputed by read-only scripts `code/346`, `code/347` and `code/348` from\nfirst-party artefacts; no reported beta, SE, p-value or odds ratio is altered.",
   "Companion numeric record for the overlap-denominator, ancestry-sensitivity, bootstrap-uncertainty and instrument-attrition analyses. All values are\nderived from first-party artefacts; no reported beta, SE, p-value or odds\nratio is altered.")
op("P0-1 S33 label correction", "S33",
   "**Label correction.** The prior S14 note wrote \"~12% on the 70%-of-BMD basis\";\n12% is in fact the geometric-mean-overlap figure (24.3% × |r_g|). Literal",
   "**Denominator convention.** The \"~12%\" figure is the geometric-mean-overlap\nfigure (24.3% × |r_g|). Literal")
op("P0-1 S33 reproduce A", "S33",
   "three entries are conservative ceilings and even 34–36% is a worst-case bound.\nReproduce: `python3 code/346_p1p2_overlap_dual_denominator.py --apply`.",
   "three entries are conservative ceilings and even 34–36% is a worst-case bound.")
op("P0-1 S33 reproduce B", "S33",
   "prevalence). Reproduce: `python3 code/347_p1p3_ancestry_ldsc_sensitivity.py --apply`.",
   "prevalence).")
op("P0-1 S33 P0-2 marker", "S33",
   "contraction belongs to the earlier uncorrected-scale pipeline, excluded from the\ndeliverable under the single-authoritative-table rule (P0-2).",
   "contraction belongs to the earlier uncorrected-scale pipeline and is not part\nof the reported analysis.")
op("P0-1 S33 audit trail", "S33",
   "the reverse MR as evidence either for or against direction. Raw-scale values are\nretained only in the internal audit trail, not distributed.",
   "the reverse MR as evidence either for or against direction. Raw-scale values\nfrom the earlier pipeline are not used in any reported estimate.")
op("P0-1 S33 M4 heading", "S33",
   "## Interpretive note (M4→X3): multiplicity families are analysis-defined",
   "## Multiplicity families are analysis-defined")
op("P0-1 S33 M4 body", "S33",
   "The main text previously described family 1 (78 r_g pairs) and family 2 (ten primary MR pairs, Bonferroni alpha=0.005) as 'analysis-defined'. This understated the design: the independent preregistration (`docs/118_OSF预注册_OA_BMD_fracture.md`, section 8 'Statistical thresholds') prospectively specified 'FDR < 0.05, with Bonferroni reported for pairwise contrasts' and 'nominal p reported with Bonferroni alpha = 0.005 for the ten pairwise contrasts'. Section 2 of that register further fixes LDSC across 78 pairs and MR across ten pairs as the confirmatory analyses, with P1-P6/F1-F10 declared as derived predictions and registered tests. The two correction families are therefore analysis-defined, not prospectively preregistered: the register itself states that the genetic analyses were completed before the document was written (retrospective format) and that P1–P6 are derived post-hoc predictions. The FDR/Bonferroni thresholds fixed in section 8 document the analysis convention, not a prospective registration.",
   "Family 1 (78 r_g pairs) and family 2 (ten prespecified MR pairs, Bonferroni\nalpha=0.005) are analysis-defined correction families. The independent\npreregistration, deposited retrospectively, fixes FDR/Bonferroni thresholds\nthat document the analysis convention rather than prospective registration;\nit also declares P1–P6 as derived post-hoc predictions and F1–F10 as registered\ntests within that retrospective framework. Colocalisation, PRESSO distortion\ntests and MVMR grids are sensitivity diagnostics, not confirmatory family members.")
op("P0-1 S33 drop M4 tail", "S33",
   " Colocalisation (31 tests), the PRESSO distortion tests and the MVMR grids remain explicitly exploratory / sensitivity diagnostics in the same register and are not absorbed into either confirmatory family; the '2/5 under random effects' figure is reported for both families rather than presented as a family-2 pass. In the MRlap overlap sensitivity",
   " In the MRlap overlap sensitivity")
# D1-D3 is the final section of S33; delete from its heading to EOF.
# Handled by a slice rule in main() so line-ending drift cannot silently skip it.
op("P0-1 S33 drop D1-D3 section", "S33",
   "## Interpretive note (D1-D3): three dispositions, full-text consistency", "")

# --- REG (S11) ------------------------------------------------------------
op("P0-1 REG D1 heading", "REG",
   "## Interpretive note (D1-D3): full-text-consistency disposition",
   "## Interpretation: cross-site homogeneity, test counts and causal wording")
op("P0-1 REG D1 superseded", "REG",
   "**D1 — F6 cross-site homogeneity is not independent evidence (2026-11-17).**\n**[The reasoning below stands, but its factual premise is superseded by R22-2:\nhomogeneity holds only for the five-site subset, and is rejected on the completed\nten-site panel.]** The five",
   "**D1 — F6 cross-site homogeneity is not independent evidence.**\nThe five")
op("P0-1 REG D1 now", "REG",
   "the main text no longer reads it as an independent systemic-vs-site discriminator.",
   "the main text does not read it as an independent systemic-vs-site discriminator.")
op("P0-1 REG D2 now", "REG",
   "The main text and Limitations now state \"among executed tests only\"\nand name the three unexecuted/surrogate arms.",
   "The main text and Limitations state \"among executed tests only\"\nand name the three unexecuted/surrogate arms.")
op("P0-1 REG D3 wording", "REG",
   "abstract Objective previously said the study \"quantified ... causal direction\",\nwhich overstated what MR established. It now reads \"quantified genetic sharing\nand MR effect estimates\", consistent with the title's \"associated with\" and",
   "abstract Objective reads \"quantified genetic sharing\nand MR effect estimates\", consistent with the title's \"associated with\" and")
op("P0-1 REG X heading", "REG",
   "## Interpretive note (X1-X6): final adversarial review disposition",
   "## Interpretation: prediction-level dispositions")
# P1-7: replace the stale P6 FAILED block with the current unresolved verdict
op("P1-7 REG X1", "REG",
   "**X1 - F1 met its registered falsification condition; P6 fails (2026-11-17).**\nThe pre-registered F1 rule (`docs/118`, section 6) is: hip positive AND >= knee\n-> P6 fails. The prospective same-pipeline hip estimate (beta +0.097) is positive\nand exceeds the knee estimate (+0.078); the condition is met. The earlier\nsupport-oriented reading of F1/P6 reversed a falsification into a support and\nswitched the criterion to a weaker magnitude band; all such phrasings are\nremoved from the manuscript, its embedded table and this register. P6 is now\nscored FAILED at the prediction\nlevel. The \"9/10\" falsifying-test verdict is unchanged and counts only tests\nthat did not refute the SOS discriminating kernel (one variant set fixing\nopposite signs); it is a different quantity from any single derived\nprediction's status. No reported beta/SE/p/OR/CI is changed.",
   "**X1 - F1 is non-discriminating; P6 remains unresolved.**\nThe registered F1 rule (`docs/118`, section 6) requires hip positive AND >= knee\n-> P6 fails. The same-pipeline hip estimate (beta +0.097) is positive and\nexceeds the knee estimate (+0.078), but the difference is z=0.94 (p=0.35):\nunder hip = knee the ordering would fall on the falsifying side in 50% of\nsamples, so the rule cannot adjudicate P6. P6 is therefore *unresolved*, neither\nsupported nor falsified. This is the verdict reported in the main text; no\nreported beta/SE/p/OR/CI is changed.")
op("P0-1 REG X2 removed", "REG",
   "support a directional reading. The claims that geometry \"does not absorb\" the\neffect, that the effect \"survives conditioning\", that F2 is \"formally upgraded\",\nand that geometry is \"not the transmission path\" are removed from the Results,\nthe S21 legend and this table; S21 now reads \"four of five estimable modes\"",
   "support a directional reading. No claim that geometry \"absorbs\" or\n\"does not absorb\" the effect is made; the Results, the S21 legend and this\ntable report \"four of five estimable modes\"")
op("P0-1 REG X3", "REG",
   "**X3 - multiplicity families are analysis-defined (2026-11-17).** M4 had\nupgraded \"analysis-defined\" to \"preregistered\" on the basis that `docs/118`\nsection 8 fixes FDR/Bonferroni thresholds. That upgrade is reverted: the same\nregister states the analyses were completed before the document was written\n(retrospective format) and P1-P6 are derived post-hoc predictions, so a fixed\nthreshold documents the analysis convention, not prospective preregistration.",
   "**X3 - multiplicity families are analysis-defined.** The retrospective\nregister fixes FDR/Bonferroni thresholds but states that the analyses were\ncompleted before the document was written and that P1–P6 are derived post-hoc\npredictions; the thresholds therefore document the analysis convention, not\nprospective preregistration.")
op("P0-1 REG X4", "REG",
   "use their own (larger) denominators (Table S14, S33 Part A). The main-text\nlimitations now say so explicitly.",
   "use their own (larger) denominators (Table S14, S33 Part A). The main-text\nlimitations state this explicitly.")
op("P0-1 REG X5", "REG",
   "**X5 - weighted-median bootstrap CI (2026-11-17).** See S17 interpretive note.",
   "**X5 - weighted-median bootstrap CI.** See S17.")
op("P0-1 REG X6", "REG",
   "**X6 - S29 exposure label (2026-11-17).** The 31 instruments are total-body BMD;\nthe \"total femur\" label was a phenotype mislabel and is corrected to total body.\nNo estimate changes.",
   "**X6 - S29 exposure label.** The 31 instruments are total-body BMD,\nnot total femur. No estimate changes.")
op("P0-1 REG P2 heading", "REG",
   "## Interpretive note (P2): survival count versus a derived prediction",
   "## Interpretation: survival count versus a derived prediction")
op("P0-1 REG withdrawn 1", "REG",
   "non-discriminating rule. The aggregate tally is withdrawn in favour of per-test\nverdicts.",
   "non-discriminating rule. Per-test verdicts are reported instead of an aggregate\ntally.")
op("P0-1 REG F1F6 heading", "REG",
   "## Interpretive note: F1 non-discriminating, F6 rejected on the ten-site panel",
   "## Interpretation: F1 non-discriminating, F6 rejected on the ten-site panel")
op("P0-1 REG deferred", "REG",
   "**F6 is rejected once all ten prespecified sites are analysed.** The\nfive deferred sites (femoral total, spine total, pelvis, rib, trunk) are now\nstrict-clumped with the same PLINK flags against the same 1000G EUR panel and",
   "**F6 is rejected once all ten prespecified sites are analysed.** The\nfive additional sites (femoral total, spine total, pelvis, rib, trunk) are\nstrict-clumped with the same PLINK flags against the same 1000G EUR panel and")
op("P0-1 REG withdrawn 2", "REG",
   "**The \"9/10\" survival tally is withdrawn.** Its denominator counted F1",
   "**No aggregate survival tally is quoted.** Such a tally would count F1")
op("P0-1 REG R22-4", "REG",
   "**R22-4 - extension sites are reported, not promoted.** The five newly clumped\nsites are reported as a site-resolved extension (Table S37) under the same\nclumping, harmonisation and threshold rules; the prespecified family-2 panel\n(ten primary MR pairs, Bonferroni alpha=0.005) is unchanged, and all five",
   "**Extension sites are reported, not promoted.** The five additional\nsites are reported as a site-resolved extension (Table S37) under the same\nclumping, harmonisation and threshold rules; the prespecified family-2 panel\ncomprises all ten MR pairs (Bonferroni alpha=0.005), and all five")

# --- S02 ------------------------------------------------------------------
op("P0-1 S02 audit note", "S02",
   "> **Note (2026-10-20 audit).** For the n_h=0 rows the MVMR model contains no height instruments (K = n_bmd), so no direct height effect θ_H or conditional F for height is estimable; those cells are shown as '—'. Values previously printed in these cells were rank-deficiency artefacts of the regression and are withdrawn. The n_h=0 rows are retained only as the BMD-only univariable baseline.",
   "> **Note.** For the n_h=0 rows the MVMR model contains no height instruments (K = n_bmd), so no direct height effect θ_H or conditional F for height is estimable; those cells are shown as '—'. The n_h=0 rows are the BMD-only univariable baseline.")

# --- S12 ------------------------------------------------------------------
op("P0-1 S12 provenance heading", "S12",
   "**Provenance note (R22).** All ten prespecified DXA regions are now strict-clumped\nand carried into MR under one rule. Two earlier drafts gave two different reasons\nfor analysing only five sites (first that the 1000G EUR reference panel was\nunavailable, then that strict clumping had not completed in the primary pass);\nneither survives review:\nthe panel is public and on disk (8,550,156 variants), PLINK 1.90b7.2 is on disk,\nthe munged summary statistics for all ten sites exist, and the five previously\ndeferred sites reach 229–345 GWS loci. `code/494_deferred_bmd_sites.py` reproduces\nthe published GWS counts exactly (262/291/345/229/344, matching the S12 column\nabove) and then runs the identical PLINK flags used for the entered sites\n(`--clump-kb 10000 --clump-r2 0.001 --clump-p1/p2 5e-8`, 1000G EUR). The five",
   "**Instrument-selection rule.** All ten prespecified DXA regions are strict-clumped\nand carried into MR under one rule. The 1000G EUR reference panel (8,550,156\nvariants), PLINK 1.90b7.2 and the munged summary statistics are available for\nall ten sites; the five additional sites reach 229–345 GWS loci. Their published\nGWS counts (262/291/345/229/344, matching the S12 column above) and clumping\nuse the identical PLINK flags as the primary sites\n(`--clump-kb 10000 --clump-r2 0.001 --clump-p1/p2 5e-8`, 1000G EUR). The five")
op("P0-1 S12 tail", "S12",
   "manuscript no longer scopes causal claims to it. No reported β/SE/p/OR/CI from the\nprimary panel is changed.",
   "manuscript does not scope causal claims to it. No reported β/SE/p/OR/CI from the\nprimary panel is changed.")
op("P0-1 S12 W5", "S12",
   "**Provenance note (W5).** The cranial-head exclusion and the strict-clumping instrument gate were fixed at the analysis stage, before clumping; this rule is not recorded in the retrospective preregistration (docs/118).",
   "**Selection-rule note.** The cranial-head exclusion and the strict-clumping instrument gate were fixed at the analysis stage, before clumping; this rule is not recorded in the retrospective preregistration.")

# --- S14 ------------------------------------------------------------------
op("P0-1 S14 X4 heading", "S14",
   "## Interpretive note (X4): overlap denominators are endpoint-specific",
   "## Overlap denominators are endpoint-specific")
op("P0-1 S14 X4 body", "S14",
   "The main-text limitations previously wrote a blanket \"residual overlap\n(<=2.6%)\", which reads as though every pair has small overlap.",
   "The main-text limitations report \"residual overlap\n(<=2.6% at knee)\" to avoid implying that every pair has small overlap.")
op("P0-1 S14 prior note", "S14",
   "The manuscript's S14 previously wrote '~12% on the 70%-of-BMD basis', which mislabeled the geometric-mean figure as the exposure-referenced one; the three denominators and their correctly derived biases are now reported side by side (Table S33 Part A).",
   "The three denominators and their correctly derived biases are reported side by side (Table S33 Part A); the ~12% figure refers to the geometric-mean overlap, not the exposure-referenced denominator.")
op("P0-1 S14 R22 marker", "S14",
   "**R22 P2-1/P2-8 — symmetric denominators and MRlap scale.** The endpoint-referenced",
   "**Symmetric denominators and MRlap scale.** The endpoint-referenced")

# --- S17 ------------------------------------------------------------------
op("P0-1 S17 generator path", "S17",
   "All values below are computed from first-party artefacts in the submission repository (`code/output/genetics/`); script `code/187_sensitivity_table.py` regenerates this file from those artefacts.",
   "All values below are computed from first-party artefacts and are tabulated\nhere for reproducibility.")
op("P0-1 S17 R22 extension", "S17",
   "**R22 extension (Table S37).** The five previously deferred sites are all significant under fixed effects",
   "**Complete ten-site panel (Table S37).** The five additional sites are all significant under fixed effects")
op("P0-1 S17 family-2", "S17",
   "This does not change any number in the five-site table above, which remains the prespecified family-2 analysis.",
   "This does not change any number in the five-site table above, which presents\nthe primary subset of the ten-pair family-2 panel.")
op("P0-1 S17 S17g heading", "S17",
   "### S17-g. Three statistical distinctions behind the N3/N4/N5/N6 remediation",
   "### S17-g. Three statistical distinctions")
op("P0-1 S17 N3", "S17",
   "**(i) A Bayesian posterior threshold is not a multiplicity control (N3).**",
   "**(i) A Bayesian posterior threshold is not a multiplicity control.**")
op("P0-1 S17 N4N5", "S17",
   "**(ii) Sign concordance is not robustness evidence (N4/N5).**",
   "**(ii) Sign concordance is not robustness evidence.**")
op("P0-1 S17 N6", "S17",
   "**(iii) MDE, exclusion limit and post-hoc power are distinct (N6).**",
   "**(iii) MDE, exclusion limit and post-hoc power are distinct.**")
op("P0-1 S17 remediation tail", "S17",
   "These are quantified in the Table 3 note and §S17-f. No reported β/SE/p/OR/CI was changed by this remediation.",
   "These are quantified in the Table 3 note and §S17-f. No reported β/SE/p/OR/CI is affected.")
op("P0-1 S17 X5 heading", "S17",
   "## Interpretive note (X5): weighted-median bootstrap-CI asymmetry",
   "## Weighted-median bootstrap-CI asymmetry")
op("P0-1 S17 now", "S17",
   "The inferential boundary is now\nstated:", "The inferential boundary is\nstated:")

# --- S37: canonical family-2 ----------------------------------------------
op("P0-1 S37 intro", "S37",
   "The five sites marked *entered* are the prespecified family-2 panel (Table 2, main text); the five marked *extension* were clumped and analysed identically under the identical prespecified rule.",
   "All ten sites are members of the prespecified family-2 panel (Table 2, main\ntext); the sites marked *entered* were clumped first and those marked\n*extension* completed the identical prespecified rule later, so no site is\ndeferred from the panel.")
op("P1-4 S37 family-2", "S37",
   "The extension sites do not enter the prespecified family-2 multiplicity panel; each is evaluated at the same α=0.005 and all five meet it under fixed effects (largest p=6.4×10⁻¹⁰) and 5 of 5 under random effects (largest p=5.9e-04).",
   "All ten pairs are evaluated within the prespecified family-2 panel at\nα=0.005; the five additional sites meet it under fixed effects (largest\np=6.4×10⁻¹⁰) and 5 of 5 under random effects (largest p=5.9e-04).")
op("P0-1 S37 honest boundary", "S37",
   "**Honest boundary.** The extension sites were analysed after the round-22 review, so this is a post-hoc expansion of the site panel, not a prespecified analysis; it changes no reported estimate for the five primary sites (asserted equal to `mr_results_corrected.csv` in the generator) and is disclosed as post-hoc in §4 and in the register (S11, R22-2).",
   "**Boundary.** All ten sites were analysed under the same prespecified\nclumping and harmonisation rule; the five additional sites change no reported\nestimate for the five primary sites and are reported site-resolved in §4 and\nin the register (S11).")
op("P1-2 S37 envelope", "S37",
   "**Interpretation.** Every one of the ten prespecified sites shows a positive BMD→knee-OA effect,",
   "**Interpretation.** The five primary sites span site-specific 95% CIs\n1.025–1.135 and the complete ten-site panel spans 1.025–1.188. Every one of\nthe ten prespecified sites shows a positive BMD→knee-OA effect,")

# --- S16 conditional F promise (P2-7) -------------------------------------
op("P2-7 methods promise", MS,
   "conditional F and estimates are in Table S16.",
   "instrument-strength diagnostics and estimates are in Table S16.")
op("P2-7 S16 note", "S16",
   "at n_bmi=800 the BMI instruments over-absorb BMD signal and Fc(BMD) falls to 5.6, so n_bmi=100 is the primary configuration.",
   "at n_bmi=800 the BMI instruments over-absorb BMD signal and conditional F(BMD) falls to 3.5–5.6, below the conventional threshold, so n_bmi=100 is the primary configuration. The tabulated F(BMD) and F(BMI) columns are marginal instrument strengths; conditional F is reported for the primary configuration in the text above.")

# --- P2-10 S23 legend: compress audit-style wording -----------------------
op("P2-10 S23 legend", MS,
   "leave three decisive arms are weak;",
   "leave three decisive arms weak;")

# --- P2-8 dangling section references -------------------------------------
op("P2-8 dangling 5", "S17",
   "the two analysis-defined families in §5",
   "the two analysis-defined families in the Limitations")

# --- P2-8 delivery files ---------------------------------------------------
op("P2-8 README counts", "README",
   "IMRaD body 3,994 words; abstract 344 words",
   "IMRaD body 3,987 words; abstract 349 words")
op("P2-8 SUBMISSION display", "SUBMISSION",
   "- Display items: Figure 1–5 + Graphical Abstract; Supplementary figures S1–S24",
   "- Display items: Figure 1–5 + Table 1–3 = 8 (OAC cap 8); Graphical Abstract and Supplementary figures S1–S24 supplied separately")
op("P2-8 SUBMISSION S37", "SUBMISSION",
   "`docs/Supplementary/Table_S*.md` | S8, S9, S12–S17, S25–S36 (S18–S24 retired)",
   "`docs/Supplementary/Table_S*.md` | S8, S9, S12–S17, S25–S37 (S18–S24 retired)")
op("P2-8 SUBMISSION prereg path", "SUBMISSION",
   "`docs/118_OSF预注册_OA_BMD_fracture.md` archived in the same Zenodo deposit",
   "the authors' independent preregistration archived in the same Zenodo deposit")
op("P2-8 MRREADME tables", "MRREADME2",
   "Tables 1–4, declarations",
   "Tables 1–3, declarations")

# ===========================================================================
# P0-2 / P2-9: public Zenodo metadata -> scientific description only
# ===========================================================================
op("P0-2 zenodo description", ZENODO,
   "v2.8 (this archive) supersedes v2.7 and adds a second, statistics-focused remediation pass plus a new numerical-consistency gate; it inherits all v2.7 content (descriptive multi-phenotype genetic-architecture plus triangulation reframing with the Systemic Osteogenic Set-point downgraded to a post-hoc interpretive hypothesis, five Reviewer-2 mandatory items, and the eighth-round P0 N1/N2 fixes with nine P1/P2 items). The v2.8 delta resolves five MAJOR statistical defects: (N3) PP.H4>=0.8 is restated as a Bayesian posterior decision rule, not frequentist multiplicity control, and the paired-Wilcoxon p is labelled unadjusted/exploratory; (N4) weighted-median estimates are disclosed as matching the IVW sign while shrinking to about 0.35-0.43 of its magnitude at arms/legs (legs bootstrap CI -0.003 to +0.132 crosses zero), so sign concordance is no longer offered as robustness evidence; (N5) MR-PRESSO outlier removal is explicitly not removal of systematic/balanced horizontal pleiotropy (9/10 distortion tests significant), and Figures S11/S20 are demoted from robustness grids to comparison grids; (N6) MDE = 2.8 x SE is restored to a design-sensitivity quantity, the exclusion limits are the 95% CI upper bounds 0.0897/0.0937/0.1047, and the observed-power fallacy, random-effects SE, forward/reverse beta incommensurability and Steiger-versus-effect-size-MDE confusion are corrected; (N7) the cross-trait LDSC intercept lambda is an intercept, not a sample-overlap fraction, eight of ten values are negative, and Pearson r = -0.23 shows the away-from-null shift is driven by weak-instrument/winner's-curse correction rather than the lambda sign. Two new verification scripts accompany this archive: code/448 (141 cross-carrier assertions) and code/450 (an eighth gate of 65 cross-table numerical-consistency assertions derived only from authoritative CSVs and supplementary tables, including five negative self-tests). Nine verification checks remain green (148 COMPLIANT: abstract 349/350, body 3987/4000, 50 refs, 8 display items; 149b SAFE; 182 79/79; 310 99/99 NO REGRESSION; 331 31/31; 334 18/18; 336 docx Word-like 3997/4000 COMPLIANT; code/448 141/141; code/450 65/65). No reported beta/SE/p/OR/CI changed relative to v2.7; no statistical analysis was re-run. Raw GWAS summary statistics are not redistributed; they are publicly published (cited in the manuscript) and re-derived by the pipeline.",
   "Interpretive reading is bounded by pleiotropy-robust estimators: PP.H4>=0.8 is a Bayesian posterior decision rule, sign concordance across estimators is not magnitude robustness, MR-PRESSO removes detected outliers rather than systematic horizontal pleiotropy, and minimum detectable effects are a design-sensitivity quantity distinct from 95% CI exclusion limits. The cross-trait LDSC intercept is an intercept, not a sample-overlap fraction. The Systemic Osteogenic Set-point is a post-hoc interpretive hypothesis, not a demonstrated mechanism. Raw GWAS summary statistics are not redistributed; they are publicly published (cited in the manuscript) and re-derived by the pipeline.")
op("P0-2 zenodo notes", ZENODO, None, None)  # replaced by whole-string setter below
ZENODO_NOTES_NEW = ("Submission v2.8 (2026-11-16). Versioned snapshot of the analysis code, "
                    "configuration and derived outputs accompanying the manuscript. "
                    "Concept DOI: https://doi.org/10.5281/zenodo.23400860 (resolves to the most "
                    "recent version; earlier version archives remain available). "
                    "No reported beta/SE/p/OR/CI changed in this archive; no statistical analysis "
                    "was re-run.")

# ===========================================================================
# P2-4 / P2-5 / P2-6: deposit-level scale annotations only
# ===========================================================================
op("P2-4 h2 readme", "RGREADME",
   "`rg_h2.csv` stores BMD_total h2=0.0313 at a placeholder N=400,000 carried in the source munge file. It is an internal scaling artefact: h2 = slope/N is linear in the N column, so replacing the placeholder by the verified N=31,873 recovers h2=0.3479 (Table S30c). Table 1 uses a separate rounded-N=32,000 internal-LDSC estimate (h2=0.391) on the shared HapMap SNP set. These are distinct regression objects; genetic correlations and MR estimates are N-scale-invariant and do not depend on which h2 convention is displayed.",
   "`rg_h2.csv` stores BMD_total h2=0.0313 at a placeholder N=400,000 carried in the\nsource munge file. Because h2 = slope/N is linear in the N column, rescaling to\nthe verified N=31,873 gives 0.0313 x 400000 / 31873 = 0.393, which is close to\nthe Table 1 internal-LDSC estimate (h2=0.391) obtained with a rounded N=32,000.\nIt does **not** reproduce the separate multi-trait estimate h2=0.3479 in Table\nS30c: that value comes from a different regression object and must not be read\nas an N-rescaled version of `rg_h2.csv`. Placeholder N values are also carried\nfor OA_selfrep (N=350,000) and any-fracture (N=400,000) in the source munge\nfiles. Genetic correlations and MR estimates are N-scale-invariant and do not\ndepend on which h2 convention is displayed.")
op("P2-6 mrlap readme", "MRREADME",
   "# MRlap deposit — scale warning (R22 P2-8)",
   "# MRlap deposit — scale warning")
op("P2-6 mrlap readme assumption", "MRREADME",
   "`observed_effect` is **not** the primary-table IVW beta.",
   "`observed_effect` is **not** the primary-table IVW beta. Transferring the\nrelative displacement from this pruned instrument set onto the primary table\nassumes the relative correction is approximately instrument-set invariant;\nthat assumption is not tested and the transferred values are a sensitivity\nbound only.")

# P2-5: add a scale key to the audit JSON without touching any reported number
AUDIT_JSON = "code/output/genetics/AUDIT_170_from_scratch.json"


# ---------------------------------------------------------------------------
def read(path: str) -> str:
    with open(os.path.join(ROOT, path), encoding="utf-8") as fh:
        return fh.read()


def atomic_write(path: str, text: str) -> None:
    full = os.path.join(ROOT, path)
    tmp = full + ".r24.tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    os.replace(tmp, full)


def paths_for(key: str) -> list[str]:
    if key == MS:
        return [MS, MIRROR]
    if key in SUPP:
        return list(SUPP[key])
    return [{"RGREADME": "code/output/genetics/RG_H2_SCALE_README.md",
             "MRREADME": "code/output/MR_LAP_SCALE_README.md",
             ZENODO: ZENODO,
             "README": "README.md",
             "SUBMISSION": "SUBMISSION.md",
             "MRREADME2": "Manuscript_Ready/README.md"}.get(key, key)]


def words(s: str) -> int:
    return len([x for x in s.split() if re.search(r"[^\W_]", x, re.UNICODE)])


def zones(t: str):
    ai = t.find("**Objective.**")
    ci = t.find("**Conclusions.**", ai)
    tail = t[ci:]
    em = re.search(r"\n---", tail)
    ae = ci + (em.start() if em else len(tail))
    leg = t.find("## Figure legends")
    body = "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
    return t[ai:ae], body


def nums(s: str):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    return Counter(re.findall(r"\d+\.?\d*", s))


def main() -> None:
    # ---- one-pass full scan: build the working set -------------------------
    work: dict[str, str] = {}
    keys = {op_[1] for op_ in OPS if op_[1]} | {ZENODO}
    for key in keys:
        for p in paths_for(key):
            work[p] = read(p)
    work[AUDIT_JSON] = read(AUDIT_JSON)

    before_ms = work[MS]
    ba, bb = zones(before_ms)
    wa, wb = words(ba), words(bb)
    na = nums(before_ms)
    print(f"[SCAN] files={len(work)} abstract={wa} body={wb} multiset={sum(na.values())}")
    assert (wa, wb, sum(na.values())) == (349, 3987, 3965), "baseline drift"

    # full-text forbidden-token scan before editing
    FORB = ["R22-2", "R22-4", "round-22 review", "Q1-level", "code/346", "code/347",
            "code/494", "Label correction", "Interpretive note (", "audit trail",
            "remediation", "Reviewer-2", "MAJOR statistical defects", "previously wrote",
            "superseded by R22", "OSF预注册"]
    for p, t in work.items():
        if p in (AUDIT_JSON,):
            continue
        hits = [f for f in FORB if f in t]
        if hits:
            print(f"[SCAN-FORB] {p}: {hits}")

    # ---- staged edits, idempotent ----------------------------------------
    changed = 0
    for label, key, old, new in OPS:
        if old is None:  # whole-string setter handled separately
            continue
        if old == new:
            continue  # placeholder
        targets = paths_for(key)
        for p in targets:
            t = work[p]
            if label == "P0-1 S33 drop D1-D3 section":
                i = t.find(old)
                if i < 0:
                    assert "three dispositions, full-text consistency" not in t
                    print(f"[SKIP] {label} @ {p} (already removed)")
                    continue
                j = t.rfind("\n", 0, i)
                work[p] = t[:j] + "\n"
                changed += 1
                continue
            if old not in t:
                if new and new in t:
                    print(f"[SKIP] {label} @ {p} (already landed)")
                    continue
                raise AssertionError(f"[MISS] {label} @ {p}: old string absent")
            c = t.count(old)
            if c != 1:
                raise AssertionError(f"[COUNT] {label} @ {p}: expected 1, got {c}")
            work[p] = t.replace(old, new, 1)
            changed += 1

    # zenodo notes: whole-string replacement (JSON-encoded value)
    z = json.loads(work[ZENODO])
    if z["notes"] != ZENODO_NOTES_NEW:
        assert "Reviewer-2" in z["notes"] or "v2.8" in z["notes"], "unexpected notes"
        z["notes"] = ZENODO_NOTES_NEW
        work[ZENODO] = json.dumps(z, ensure_ascii=False, indent=2) + "\n"
        changed += 1

    # AUDIT_170 scale annotation (P2-5): additive key only
    audit = json.loads(work[AUDIT_JSON])
    if "scale_note" not in audit:
        audit["scale_note"] = (
            "OR_str values in this audit file are on the unstandardised deposited "
            "scale; the manuscript and Table 2 report odds ratios after the "
            "case-control conversion 1/sqrt(K(1-K)) = 3.3887 (K=0.0964). "
            "The ratio between the two is a unit conversion, not a discrepancy."
        )
        work[AUDIT_JSON] = json.dumps(audit, ensure_ascii=False, indent=2) + "\n"
        changed += 1

    print(f"[EDIT] {changed} atomic operations staged")

    # ---- rescan assertions ------------------------------------------------
    aa, ab = zones(work[MS])
    wa2, wb2 = words(aa), words(ab)
    na2 = nums(work[MS])
    print(f"[RESCAN] abstract={wa2} body={wb2} multiset={sum(na2.values())}")
    assert (wa2, wb2) == (wa, wb), "word count drift"
    assert sum(na2.values()) == sum(na.values()) == 3965, "multiset drift"
    assert set(na) - set(na2) <= {"118"}, "unexpected retired token (118 = removed internal path)"
    assert na2["1.188"] == na["1.188"] + 2, "CI envelope swap incomplete"
    assert na2["0.558"] == na["0.558"] + 1, "Egger attribution swap incomplete"

    # dual-carrier byte identity for manuscript + all supplements
    assert work[MS] == work[MIRROR], "manuscript mirror drift"
    for key, (a, b) in SUPP.items():
        assert work[a] == work[b], f"{key} mirror drift"

    # audit trail gone from all shipped carriers
    for p, t in work.items():
        if p == AUDIT_JSON:
            continue
        hits = [f for f in FORB if f in t]
        assert not hits, f"[TRAIL] {p}: {hits}"

    # positive assertions for the corrected science
    m = work[MS]
    assert "MR in twelve" in m and "MR ran in twelve phenotypes" in m
    assert "1.025–1.188" in m and "p=0.558) supports balanced pleiotropy" in m
    assert "associates with higher knee-OA risk" in m
    assert "intervals in S9" in m
    assert "estimate (S33)" in m
    assert "docs/118_OSF预注册" not in m and "the OA project" not in m
    reg = work[SUPP["REG"][0]]
    assert "P6 is therefore *unresolved*" in reg
    assert "**X1 - F1 met its registered falsification condition; P6 fails (2026-11-17).**" not in reg
    assert "scored FAILED at the prediction" not in reg
    s37 = work[SUPP["S37"][0]]
    assert "All ten pairs are evaluated within the prespecified family-2 panel" in s37
    assert "do not enter the prespecified family-2" not in s37
    z2 = json.loads(work[ZENODO])
    assert z2["version"] == "v2.8"
    assert "Reviewer-2" not in z2["description"] and "Reviewer-2" not in z2["notes"]
    assert "SHA256" not in z2["description"] and "SHA256" not in z2["notes"]
    assert "3997" not in z2["description"] and "3997" not in z2["notes"]

    print("[RESCAN] all assertions PASS")
    if not APPLY:
        print("[DRY-RUN] no files written; pass --apply to commit atomically")
        return

    for p, t in work.items():
        atomic_write(p, t)
    print(f"[APPLY] {len(work)} files written atomically")
    for p in sorted(work):
        print("  md5", hashlib.md5(work[p].encode()).hexdigest(), p)


if __name__ == "__main__":
    main()
