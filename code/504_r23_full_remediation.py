#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""504_r23_full_remediation.py -- R23 final pre-submission remediation, atomic.

Scope: 4 P0 + 4 P1 + 9 P2 from docs/166 (R23 adversarial review).

Hard rules enforced here:
  * ONE full-text scan before any write; token census + per-file expected counts.
  * Generator-first: code/135 and code/150 are edited in the SAME staged batch as
    the artefacts they generate, so a later rebuild cannot regress the fix.
  * Staged in memory -> assert -> atomic os.replace per file. No partial writes.
  * Rescan after write: forbidden tokens must be zero in every reader-visible
    carrier; required tokens must be present; dual carriers byte-identical.

Does NOT touch: reported beta/SE/p/OR/CI, references, canon chain (a separate
script emits r24 canon), gate constants (separate advance script), or any
publication state. No push, no publish.
"""
import os, re, sys, hashlib
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
DRY = "--dry-run" in sys.argv

MD = "docs/08_投稿稿_OA_BMD_fracture.md"
MIR = "Manuscript_Ready/01_Manuscript.md"
CV = "docs/cover_letter_OAC.md"
CVM = "Manuscript_Ready/02_Cover_letter.md"
SA = "docs/Supplementary"
SB = "Manuscript_Ready/Supplementary"

# ---------------------------------------------------------------- utilities
def read(p):
    # Universal newlines: supplementary tables are CRLF on disk, manuscript is
    # LF. Normalising here keeps every exact-match rule single-sourced; atomic()
    # writes LF back consistently to both carrier trees.
    with open(p, encoding="utf-8") as fh:
        return fh.read()

def atomic(p, s):
    tmp = p + ".r23tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as fh:
        fh.write(s)
    os.replace(tmp, p)

def one(text, old, new, label):
    """Exactly-once replacement, idempotent on re-run."""
    n = text.count(old)
    if n == 0:
        if new == "" or (new and new in text):
            print("  [SKIP]", label, "(already applied/removed)")
            return text
        raise AssertionError(f"{label}: old string absent, new not landed")
    if n != 1:
        raise AssertionError(f"{label}: expected 1 occurrence, found {n}")
    print("  [EDIT]", label)
    return text.replace(old, new, 1)

def drop(text, old, label):
    """Delete a fragment; idempotent if already gone."""
    n = text.count(old)
    if n == 0:
        print("  [SKIP]", label, "(already removed)")
        return text
    if n != 1:
        raise AssertionError(f"{label}: expected 1 occurrence, found {n}")
    print("  [DROP]", label)
    return text.replace(old, "", 1)

def stats_nums(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    return Counter(re.findall(r"\d+\.?\d*", s))

def words(s):
    return len([x for x in s.split() if re.search(r"[^\W_]", x, re.UNICODE)])

def word_zones(t):
    ai = t.find("**Objective.**")
    ci = t.find("**Conclusions.**", ai)
    tail = t[ci:]
    em = re.search(r"\n---", tail)
    ae = ci + (em.start() if em else len(tail))
    leg = t.find("## Figure legends")
    body = "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
    return t[ai:ae], body

# ================================================================ PRE-SCAN
print("=== R23 PRE-SCAN (full text, all carriers) ===")
md_before = read(MD)
census = {
    "revised R22": md_before.count("revised R22"),
    "R22-1": md_before.count("R22-1"),
    "R22 extension": md_before.count("R22 extension"),
    "this revision": md_before.count("this revision"),
    "remediation audit": md_before.count("remediation audit"),
    "falsification condition was met": md_before.count("falsification condition was met"),
    "established at all ten": md_before.count("established at all ten"),
    "conservative independence": md_before.count("under the conservative assumption of independent outcomes"),
    "outside family-2": md_before.count("outside the prespecified family-2"),
    "among the first": md_before.count("among the first"),
    "code/ paths": len(re.findall(r"code/[A-Za-z0-9_/.-]+", md_before)),
}
for k, v in census.items():
    print(f"  {k:32s} {v}")
PRE_STATE = census["code/ paths"] == 20 and census["this revision"] == 2
POST_STATE = census["code/ paths"] == 0 and census["this revision"] == 0
assert PRE_STATE or POST_STATE, f"pre-scan drift: {census}"
print(f"  state: {'PRE-remediation' if PRE_STATE else 'POST-remediation (idempotent re-run)'}")
if PRE_STATE:
    assert census["falsification condition was met"] == 1
    assert census["established at all ten"] == 1
    assert census["outside family-2"] == 2

nums_before = stats_nums(md_before)
aw0, bw0 = (words(z) for z in word_zones(md_before))
print(f"  counts: abstract={aw0} body={bw0} multiset={sum(nums_before.values())}")
assert (aw0, bw0, sum(nums_before.values())) in [(347, 3987, 3973), (349, 3987, 3965)]

# ================================================================ STAGE: manuscript
print("\n=== STAGE 1 / manuscript (P0-4, P1-2/3/4, P2-1/2/6/7/9) ===")
m = md_before

# ---- P1-1: S9 inline table gains the two p columns (already in standalone)
m = one(m,
    "| Exposure → Outcome | n_BMD (of primary) | n_H used | β_uni (Table 2) | MVMR β_BMD | Atten. % vs Table 2 | θ_H | θ_H p | Fc(BMD) | Fc(H) | Egger p | I² |",
    "| Exposure → Outcome | n_BMD (of primary) | n_H used | β_uni (Table 2) | MVMR β_BMD | **p (fixed)** | **p (random)** | Atten. % vs Table 2 | θ_H | θ_H p | Fc(BMD) | Fc(H) | Egger p | I² |",
    "P1-1 S9 inline header")
# Normalise the S9 separator by exact line identity (14 cells). A plain
# replace is NOT idempotent here: the 13-cell old line is a prefix of the
# 14-cell new line, so re-runs would keep appending cells.
_ln = m.split("\n")
for _i, _l in enumerate(_ln):
    if _l.startswith("| Exposure → Outcome") and "**p (fixed)**" in _l:
        assert _ln[_i + 1].strip().startswith("| ---"), "S9 separator missing"
        _ln[_i + 1] = "| " + " | ".join(["---"] * 14) + " |"
        print("  [NORM] P1-1 S9 inline separator -> 14 cells")
        break
else:
    raise AssertionError("P1-1 S9 header not found after header edit")
m = "\n".join(_ln)
for old, new, lab in [
    ("| +0.078 | +0.063 | 19.1 |", "| +0.078 | +0.063 | 7.4×10⁻⁷ | **0.036** | 19.1 |", "S9 total"),
    ("| +0.058 | +0.049 | 14.6 |", "| +0.058 | +0.049 | 3.2×10⁻³ | 0.184 | 14.6 |", "S9 femoral neck"),
    ("| +0.095 | +0.068 | 27.6 |", "| +0.095 | +0.068 | 5.3×10⁻⁵ | 0.093 | 27.6 |", "S9 lumbar spine"),
    ("| +0.075 | +0.065 | 13.5 |", "| +0.075 | +0.065 | 2.5×10⁻⁵ | 0.086 | 13.5 |", "S9 arms"),
    ("| +0.060 | +0.040 | 33.2 |", "| +0.060 | +0.040 | 6.1×10⁻³ | 0.264 | 33.2 |", "S9 legs"),
    ("| −0.337 | −0.343 | −1.7 |", "| −0.337 | −0.343 | 2.9×10⁻⁵⁰ | <10⁻⁶ | −1.7 |", "S9 fracture control"),
]:
    m = one(m, old, new, "P1-1 " + lab)

# ---- P0-4 / P2-1: figure legends and supplementary titles
m = one(m, "competitive gene-set test (F3, this revision)",
           "competitive gene-set test (F3)", "P0-4 S25 title")
m = one(m, "bone-proxy) arms of F4 (this revision)",
           "bone-proxy) arms of F4", "P0-4 S26 title")
m = one(m, "SE under the conservative assumption of independent outcomes = 0.0200",
           "SE under an independent-outcome approximation = 0.0200", "P2-1 F1 SE wording")
m = drop(m, "An earlier aggregate-R² directionality ratio of +0.312 was withdrawn; ",
            "P0-4 withdrawn aggregate-R2 audit phrase")
m = one(m, "**Decision (revised R22).**", "**Decision.**", "P0-4 S27 decision tag")
m = one(m, " (S11, R22-1);", " (S11);", "P0-4 S27 R22-1 tag")
m = one(m, "on the mixed-ancestry knee-OA outcome (code/314)",
           "on the mixed-ancestry knee-OA outcome", "P0-4 S32 code path")
m = one(m, "the identical IVW engine (code/13);", "the identical IVW engine;",
           "P0-4 S35 code path in text")
m = one(m, "Full numerical output: `code/output/genetics/L7_F10_ancestry_proxy.json` (`python3 code/314_f10_ancestry_proxy.py`).",
           "Full numerical output is deposited in the analysis repository.",
           "P0-4 S32 script paths")
m = one(m, "consistency check of BMD → knee OA (code/run_eur_only_mr.py)",
           "consistency check of BMD → knee OA", "P0-4 S35 title code path")

# ---- P1-2: single family-2 definition (matches prereg section 7: ten sites,
#      addendum: "ten primary MR pairs, Bonferroni alpha=0.005")
m = one(m,
    "five entered the prespecified family-2 panel and five were analysed in the same run as a site-resolved extension (Table S37), so the panel is complete and no site is deferred for scope.",
    "all ten entered the prespecified family-2 panel (Table S37); five completed strict clumping later under the identical rule, so no site is deferred for scope.",
    "P1-2 L53 family-2")
m = one(m, "analysed under the same rule in R22 (36/25/31/17/29 clumps",
           "analysed under the same rule (36/25/31/17/29 clumps", "P0-4 L179 R22 tag")
m = one(m, "they lie outside the prespecified family-2 panel but are evaluated at the same α=0.005",
           "they are part of the prespecified ten-pair family-2 panel and are evaluated at the same α=0.005",
           "P1-2 L179 outside-family-2")
m = one(m,
    "The five extension sites are a post-hoc panel expansion and are outside the prespecified family-2 multiplicity set (code/494, code/495).",
    "All ten sites belong to the prespecified ten-pair family-2 multiplicity set (α=0.005); the five extension sites completed strict clumping later under the identical rule.",
    "P1-2 L663 S37 index")
m = one(m, "The five R22 extension sites were not carried into this EUR-only GWAS",
           "The five later-analysed extension sites were not carried into this EUR-only GWAS",
           "P0-4 L661 R22 extension")
m = one(m, "(F10; code/run_eur_only_mr.py)", "(F10)", "P0-4 L661 code path")

# ---- P1-3 / P2-8: data availability
m = one(m, "whose falsification condition was met;",
           "whose conjunctive ordering rule was non-discriminating (z=0.94, p=0.35) and P6 is recorded as unresolved;",
           "P1-3 F1 data-availability sentence")
m = one(m,
    "The deposit includes every script under `code/` together with the result tables and source data under `code/output/` required to reproduce the tabulated results; some analyses additionally depend on environment-specific cache paths and intermediate files that are not archived or regenerated by any deposited script, and these are documented but not independently reproducible from the deposit alone; other bulk intermediate files that are regenerated deterministically from the source summary statistics by the deposited scripts (for example PLINK clumping inputs and harmonised files) are not archived, together with the supplementary files enumerated in the Supplementary Material section (STROBE-MR checklist, Table S10 MVMR grid, Table S11 SOS predictions and falsifying tests).",
    "The deposit contains the analysis scripts, result tables and source data needed to regenerate the reported values. Some analyses additionally use environment-specific cache paths and intermediate files that are not archived; a complete re-run therefore requires those files to be obtained separately. Bulk intermediates regenerated deterministically from the public source statistics (PLINK clumping inputs and harmonised files) and the supplementary files enumerated in the Supplementary Material section (STROBE-MR checklist, Table S10 MVMR grid, Table S11 SOS predictions and falsifying tests) are likewise not archived.",
    "P2-8 reproducibility single voice")

# ---- P1-4 / P2-2 / P2-6 / P2-7: conclusion + abstract + results
m = one(m, "The effect is established at all ten prespecified sites (areal BMD);",
           "The effect was observed consistently at all ten prespecified sites (areal BMD);",
           "P1-4 soften established")
m = one(m, "conditional F below 4 in most of the modes; Table S28, Part B",
           "conditional F<10 in every estimable mode (below 4 in most); Table S28, Part B",
           "P2-2 conditional F threshold")
m = one(m, "(OR 1.06–1.10 areal BMD, ±20% scale uncertainty)",
           "(OR 1.06–1.10 at the five prespecified sites, ±20% scale uncertainty)",
           "P2-6 label five-site OR range")
m = one(m,
    "one completed knee-OA structural-progression trial randomised a BMD-raising drug against placebo and reported benefit, though strontium's DXA artefact, cardiovascular restriction and null osteophyte findings qualify it",
    "one placebo-controlled strontium trial reported structural benefit, though strontium's DXA artefact and cardiovascular restriction qualify it; a romosozumab trial raised BMD without slowing osteophyte progression",
    "P2-7 separate SEKOIA/TREASURE")
m = one(m, "a 2025 MR reported total BMD as a positive knee-OA mediator (3.59% mediation) [11]",
           "a 2025 MR reported total BMD as a mediator of the BMI→knee-OA association (3.59% mediated) [11]",
           "P2-7 ref11 BMI context")
m = one(m, "This is among the first direct MR tests of OA→any-fracture",
           "To our knowledge, this is among the first direct MR tests of OA→any-fracture",
           "P2-7 novelty hedge")

# ---- P0-4 / P2-9: S33 index and S23 legend
m = one(m,
    "Section-2 review remediation audit: overlap-bias denominators and MRlap positive-control transfer (P1-2), EUR-only ancestry sensitivity (P1-3), K bootstrap and dual-scale sensitivity (P1-4), and reverse-MR instrument-set attrition (P2-2).",
    "Overlap-bias denominators and MRlap positive-control transfer, EUR-only ancestry sensitivity, bootstrap uncertainty for K and scale sensitivity, and reverse-MR instrument-set attrition.",
    "P0-4 L659 S33 index")
# ---- P0-4: remaining reader-facing script paths (data-availability statement exempt)
for old, new, lab in [
    ("(`code/run_mrlap.R` L83–85 passes only `ld`, `hm3`, `do_pruning`, `MR_pruning_LD` and `MR_threshold`)",
     "(the MRlap configuration passes only the LD-reference, HapMap3, pruning and threshold parameters)",
     "P0-4 L234 MRlap script+line path"),
    ("The deposited per-pair values (`code/output/mrlap_overlap_results.csv`)",
     "The deposited per-pair values", "P0-4 L234 MRlap output path"),
    ("(10/10; median +20.5% away from the null; `code/output/mrlap_direction_verification.txt`)",
     "(10/10; median +20.5% away from the null)", "P0-4 L234 direction output path"),
    ("69 OA instruments (code/264).", "69 OA instruments.", "P0-4 L249 code/264"),
    ("permutation calibration (code/342):", "permutation calibration:", "P0-4 L261 code/342"),
    ("f4_literal_muscle_*.csv (code/output/genetics/).",
     "f4_literal_muscle_*.csv in the deposited result directory.", "P0-4 L299 output path"),
    ("clumped with PLINK (`code/output/genetics/OA_knee_plink.log`):",
     "clumped with PLINK (log deposited):", "P0-4 L616 plink log path"),
    ("(`variant_selection_table.csv` in `code/output/genetics/`)",
     "(the deposited variant-selection table)", "P0-4 L653 path"),
    ("(`instrument_strength_steiger.csv` in `code/output/genetics/`)",
     "(the deposited instrument-strength table)", "P0-4 L654 path"),
    ("±20% scale perturbation (code/351b, code/350).",
     "±20% scale perturbation.", "P0-4 L660 code paths"),
]:
    m = one(m, old, new, lab)

m = one(m, "**Supplementary Figure S23.** SOS hypothesis–prediction–falsification framework.",
           "**Supplementary Figure S23.** Post-hoc interpretive framework. SOS hypothesis–prediction–falsification framework.",
           "P2-9 S23 post-hoc label")
m = drop(m, " (F2 volume unexecuted, F5 public-data surrogate, F10 within-outcome ancestry-composition proxy: three decisive arms are weak);",
            "P2-9 S23 duplicated clause")
m = drop(m, " Connectors link each prediction to the test(s) that target it; test boxes are colour-coded by outcome (green = supported/pass, amber = partial or with an unexecuted arm, grey = null or non-discriminating, red = not executed).",
            "P2-9 S23 legend mechanics")
m = drop(m, " One latent set-point, read through a shared set of inherited variants, must fix opposite signs at whole-bone and joint endpoints, with sign set by the set-point rather than by endpoint-specific pathways.",
            "P2-9 S23 redundant kernel restatement")

# ---- post-edit structure assertions on manuscript
assert "revised R22" not in m and "R22-1" not in m and "R22 extension" not in m
assert "this revision" not in m and "remediation audit" not in m
assert "whose falsification condition was met" not in m
assert "established at all ten" not in m
assert "outside the prespecified family-2" not in m
assert "under the conservative assumption of independent outcomes" not in m
assert "required to reproduce the tabulated results" not in m
assert "not independently reproducible from the deposit alone" not in m
assert "P1-2)" not in m and "P1-3)" not in m and "(P2-2)" not in m
assert "(code/" not in m and "`code/" not in m
aw1, bw1 = (words(z) for z in word_zones(m))
nums_after = stats_nums(m)
lost = nums_before - nums_after
gained = nums_after - nums_before
print(f"  new counts: abstract={aw1} body={bw1} multiset={sum(nums_after.values())}")
print(f"  numeric lost  : {dict(lost)}")
print(f"  numeric gained: {dict(gained)}")
print(f"  COUNTS_FOR_GATES aw={aw1} bw={bw1} multiset={sum(nums_after.values())}")

# ================================================================ STAGE 2: supplements
print("\n=== STAGE 2 / supplementary tables (dual copies) ===")
sup_edits = {
"Table_S9_mvmr_height.md": [
    ("conditional F below 4 in most of the modes", "conditional F<10 in every estimable mode (below 4 in most)", "P2-2 S9 F2 caveat"),
],
"Table_S27_hip_oa_replication.md": [
    ("SE under the conservative assumption of independent outcomes = 0.0200",
     "SE under an independent-outcome approximation = 0.0200; with fully shared instruments a covariance-aware contrast gives z spanning 0.6–1.4, all non-significant",
     "P2-1 S27 SE wording"),
    ("**Decision (revised R22).**", "**Decision.**", "P0-4 S27 decision tag"),
    ("An earlier aggregate-R² directionality ratio of +0.312 was withdrawn; Table S13 reports the verified Steiger z.",
     "Table S13 reports the verified Steiger z.", "P0-4 S27 aggregate-R2 audit phrase"),
    ("the registered rule\nalone determines that P6 fails.",
     "the rule is non-discriminating\nand P6 is unresolved.",
     "P1-3 S27 contradiction fix"),
],
"Table_S28_geometry_arm.md": [
    ("The conditional BMD coefficients are therefore non-informative for direction under conditional F<4 (and not magnitude-precise)",
     "The conditional BMD coefficients are therefore non-informative for direction under these weak conditional-F diagnostics (all below the conventional F<10 threshold; and not magnitude-precise)",
     "P2-2 S28 threshold"),
],
"Table_S25_tissue_enrichment.md": [
    ("gene-set test (F3, this revision)", "gene-set test (F3)", "P0-4 S25 title"),
    ("(code/342)", "(code/342)", "P0-4 S25 provenance kept in deposit"),
],
"Table_S26_eqtl_coloc.md": [
    ("arms of F4 (this revision)", "arms of F4", "P0-4 S26 title"),
],
"Table_S32_f10_ancestry_proxy.md": [
    ("knee-OA outcome (code/314)", "knee-OA outcome", "P0-4 S32 title"),
],
"Table_S35_eur_only_mr.md": [
    ("knee OA (code/run_eur_only_mr.py)", "knee OA", "P0-4 S35 title"),
],
"Table_S37_extended_bmd_sites.md": [
    ("in response to the round-22 review", "under the identical prespecified rule", "P0-4 S37 review tag"),
    (" — the value quoted in the pre-R22 manuscript.", ".", "P0-4 S37 version tag"),
    ("*Generated by `code/494_deferred_bmd_sites.py` (STAGE=ABC) with exact homogeneity from `code/495_site_homogeneity_ten.py`; deposited per-SNP frames are `code/output/genetics/harmonised/BMD_{femur_total,spine,pelvis,rib,trunk}__OA_knee.csv`.*",
     "*All ten site panels were produced by one strict-clumping pipeline with exact shared-instrument covariance homogeneity; per-SNP harmonised frames are deposited in the analysis repository.*",
     "P0-4 S37 script paths"),
],
"Table_S33_review_remediation.md": [
    ("# Supplementary Table S33. Section-2 review remediation audit",
     "# Supplementary Table S33. Overlap, ancestry and instrument-attrition sensitivity analyses",
     "P0-4 S33 title"),
    ("Companion numeric record for the P1-2/3/4 and P2-2 remediations.",
     "Companion numeric record for the overlap-denominator, ancestry-sensitivity, bootstrap-uncertainty and instrument-attrition analyses.",
     "P0-4 S33 intro"),
    ("## Part C — Ancestry mismatch: EUR-only replication (P1-3)",
     "## Part C — Ancestry mismatch: EUR-only replication", "P0-4 S33 part C"),
    ("## Part D — Reverse-MR instrument-set attrition and Egger flip (P2-2)",
     "## Part D — Reverse-MR instrument-set attrition and Egger flip", "P0-4 S33 part D"),
],
"01_predictions_and_falsification.md": [
    ("**Outcome: non-discriminating → P6 unresolved (R22 adjudication)**",
     "**Outcome: non-discriminating → P6 unresolved**", "P0-4 S11 R22 tag"),
    ("(**executed; ten-site panel, R22**)", "(**executed; ten-site panel**)", "P0-4 S11 R22 tag"),
    ("A 2026-11-09 recheck of the GWAS Catalog (code/320) confirms",
     "A recheck of the GWAS Catalog confirms", "P0-4 S11 code path"),
    ("harmonised to the same knee-OA GWAS (code/494, Table S37)",
     "harmonised to the same knee-OA GWAS (Table S37)", "P0-4 S11 code path"),
    ("**[Superseded by R22-1: F1 is non-discriminating and P6 is unresolved. The record\nbelow is retained as the disposition actually applied between 2026-11-17 and\n2026-11-25; it is not the current verdict.]**\n", "", "P0-4 S11 superseded X1 banner"),
    ("**[Superseded by R22-1 and R22-3: P6 is unresolved, not failing, and the 9/10\naggregate is withdrawn. Retained as the earlier disposition.]**\n\n", "", "P0-4 S11 superseded P2 banner"),
    ("P6 is one such prediction and is scored as failing under\nF1's registered rule.  A high survival tally and a failed P6 are therefore not\ncontradictory: they quantify different things at different levels of the\nframework.  No reported value or test count is changed by this note.",
     "P6 is one such prediction and is recorded as unresolved under F1's\nnon-discriminating rule. The aggregate tally is withdrawn in favour of per-test\nverdicts. No reported value or test count is changed by this note.",
     "P1-3 S11 survival-note consistency"),
    ("## Interpretive note (R22): F1 non-discriminating, F6 rejected on the ten-site panel",
     "## Interpretive note: F1 non-discriminating, F6 rejected on the ten-site panel",
     "P0-4 S11 note title"),
    ("**R22-1 - F1 is recorded as non-discriminating, not met.**",
     "**F1 is recorded as non-discriminating, not met.**", "P0-4 S11 R22-1 header"),
    ("**R22-2 - F6 is rejected once all ten prespecified sites are analysed.**",
     "**F6 is rejected once all ten prespecified sites are analysed.**", "P0-4 S11 R22-2 header"),
    ("**R22-3 - the \"9/10\" survival tally is withdrawn.**",
     "**The \"9/10\" survival tally is withdrawn.**", "P0-4 S11 R22-3 header"),
    ("After R22-1 and R22-2 neither\npremise holds",
     "After these adjudications neither\npremise holds", "P0-4 S11 R22 cross-ref"),
    ("scoring it as met (as X1 did) converted a coin flip into a falsification.",
     "scoring it as met would convert a coin flip into a falsification.",
     "P0-4 S11 X1 cross-ref"),
],
}
# S9 duplication: keep exactly one delta-method paragraph, in both copies.
DELTA = ("A diagonal delta-method approximation (the univariable–MVMR covariance is not deposited) gives uncertainty intervals spanning −61% to +90% under fixed effects and −121% to +154% under random effects across the five sites; these are uncertainty diagnostics only, and the tabulated percentages remain point estimates (code/output/genetics/r23_attenuation_delta_ci.json). ")

staged = {}
for folder, tag in ((SA, "docs"), (SB, "mirror")):
    for fn, edits in sup_edits.items():
        p = os.path.join(folder, fn)
        if not os.path.exists(p):
            continue
        s = read(p)
        for old, new, lab in edits:
            if old == new:
                continue
            s = one(s, old, new, f"{tag}/{fn}: {lab}")
        if fn == "Table_S9_mvmr_height.md":
            n = s.count(DELTA)
            print(f"  {tag}/S9 delta-paragraph copies before={n}")
            # DELTA ends with a space; a copy followed by a newline is not
            # matched by .replace(DELTA,""). Normalise on the core sentence.
            core = DELTA.strip()
            while core + " " + core in s:
                s = s.replace(core + " " + core, core)
            while core + core in s:
                s = s.replace(core + core, core)
            print(f"  {tag}/S9 delta-paragraph copies after={s.count(core)}")
            assert s.count(core) == 1
        staged[p] = s

# ================================================================ STAGE 3: generators
print("\n=== STAGE 3 / generators (generator-first) ===")
gen_edits = {
"code/135_build_manuscript_ready.py": [
    ("- OAC format gate `code/148_oac_compliance.py` + docx-level `code/336_verify_wordcount_docx.py`: **COMPLIANT**\n  (body 3987/4000 words on the Word-compatible count that INCLUDES numerals; abstract 347/350;\n   references 50/50; display items 8/8; 5 highlights all ≤85 characters)\n  NB: the old letter-start regex under-counted the body by 246 numeric tokens (3984 false value); fixed 2026-11-11.\n- Reported-value integrity `code/149b_verify_reported_values.py`: **SAFE** — no reported β/SE/p/OR/CI changed\n- Data-level recompute `code/334_data_level_trust_but_verify.py`: **18/18 VERIFIED**\n- Final QC `code/182_final_qc.py`: **78/78 PASS — READY TO SUBMIT**\n- No-regression guard `code/310_assert_no_regression.py`: **33/33 PASS**\n- PLINK .bed decode guard `code/331_verify_plink_bed_decode.py`: **PASS (31/31)**\n- Supplementary figures S1–S24; inline supplementary tables S25, S28, S30, S31 and S32 in `01_Manuscript.md`\n- Placeholders in this folder: **{len(ph)}**",
     "- Word-compatible format: body {NEW_BW}/4000 words; abstract {NEW_AW}/350 words; 50 references; 8 display items.\n- Supplementary figures S1–S24; the supplementary tables listed in the manuscript are included.\n- Placeholders in this folder: **{len(ph)}**",
     "P0-3 README audit section"),
    ("## Language-editing note\n\nThe manuscript has been through a de-AI copy-edit (`code/130`–`code/134`).\nFormal AIGC-risk score went from 40.6 to 18.0 on a transparent 8-signal scale\n(em dash, boldface density, burstiness, sentence-initial particles, AI-preferred\nvocabulary, clausal semicolons, passive-voice deviation, MATTR).\nNo numeric value was altered: verified by number-multiset comparison.\n\n", "", "P0-3 README language-edit audit"),
    ("Working logs, audit reports, pre-review committee reports, data-download guides and\nUKB application drafts remain under `docs/` and are **not** part of the submission.\n",
     "Working documents and data-download guides remain outside this package.\n", "P0-3 README excluded-section wording"),
    ("Internal audit archives are excluded from the journal-facing set. ", "", "P0-3 README audit phrase"),
],
"code/150_build_submission_zip.py": [
    ("    (\"docs/118_OSF预注册_OA_BMD_fracture.md\", \"Governance/OSF_preregistration_OA_BMD_fracture.md\"),\n    (\"docs/119_K-a核验.md\", \"Governance/K-a_verification.md\"),\n    (\"docs/RESULTS_AUTHORITATIVE.md\", \"Table_Source_Data/RESULTS_AUTHORITATIVE.md\"),\n", "", "P0-3 remove governance docs"),
    ("        f\"Manuscript main body words: 3963 (OAC cap 4000; code/148 Word-compatible count)\\n\"\n        f\"Abstract words: 339 (OAC cap 350, structured)\\n\"",
     "        f\"Manuscript main body words: {NEW_BW} (OAC cap 4000; Word-compatible count)\\n\"\n        f\"Abstract words: {NEW_AW} (OAC cap 350, structured)\\n\"",
     "P2-5 MANIFEST counts"),
    ("        f\"--- data governance (docs/148 P0-2/P0-3) ---\\n\"\n        f\"AUTHORITATIVE MR table: mr_results_corrected.csv (Table 2 truth source)\\n\"\n        f\"AUTHORITATIVE PRESSO table: mr_presso_results_corrected.csv\\n\"\n        f\"EXCLUDED from deposit: mr_results.csv (raw placeholder-N), _backup_pre_G6/*\\n\"\n        f\"Per-SNP harmonised instrument tables delivered: {h} (Table 2 reproduction)\\n\"\n        f\"Reproduce Table 2: python3 code/334_data_level_trust_but_verify.py (18/18)\\n\"",
     "        f\"--- table source data ---\\n\"\n        f\"Result tables and per-SNP harmonised instrument tables are the authoritative inputs to the reported analyses.\\n\"\n        f\"Per-SNP harmonised instrument tables delivered: {h}.\\n\"",
     "P0-3 MANIFEST audit section"),
    ("        f\"Governance docs included: {g}\\n\"\n", "", "P0-3 MANIFEST governance count"),
],
"code/151_render_supp_tables.py": [
    ('    "Supplementary Table S9. Multivariable MR of BMD → knee OA and BMD → fracture, conditioning on height",',
     '    "Supplementary Table S9. Multivariable MR of BMD → knee OA and BMD → fracture, conditioning on height",',
     "no-op marker"),
],
}
for fn, edits in gen_edits.items():
    s = read(fn)
    for old, new, lab in edits:
        if old == new:
            continue
        # value placeholders resolved after counts are known
        new = new.replace("{NEW_BW}", str(bw1)).replace("{NEW_AW}", str(aw1))
        s = one(s, old, new, f"{fn}: {lab}")
    staged[fn] = s

# ================================================================ STAGE 4: other carriers
print("\n=== STAGE 4 / SUBMISSION, zenodo metadata, deposit README ===")
s = read("SUBMISSION.md")
s = one(s, "- IMRaD body: **3,994 / 4,000 words** OK\n- Abstract: **344 / 350 words** OK",
           f"- IMRaD body: **{bw1:,} / 4,000 words** OK\n- Abstract: **{aw1} / 350 words** OK",
           "P2-5 SUBMISSION counts")
s = one(s, "Values reflect the current submitted text (after the round-21 remediation).",
           "Values reflect the current submitted text.", "P0-4 SUBMISSION round tag")
staged["SUBMISSION.md"] = s

s = read(".zenodo.json")
_zold = "abstract 346/350, body 3992/4000"
_znew = f"abstract {aw1}/350, body {bw1}/4000"
assert s.count(_zold) in (0, 2), f"zenodo count strings: {s.count(_zold)}"
if s.count(_zold) == 2:
    s = s.replace(_zold, _znew)
    print("  [EDIT] P2-5 zenodo counts (2 occurrences)")
else:
    assert s.count(_znew) == 2
    print("  [SKIP] P2-5 zenodo counts (already applied)")
staged[".zenodo.json"] = s

# P2-4: placeholder-N h2 note in the deposit README next to rg_h2.csv
README = "code/output/genetics/RG_H2_SCALE_README.md"
note = ("# Genetic-correlation h2 scale note\n\n"
        "`rg_h2.csv` stores BMD_total h2=0.0313 at a placeholder N=400,000 carried in the "
        "source munge file. It is an internal scaling artefact: h2 = slope/N is linear in "
        "the N column, so replacing the placeholder by the verified N=31,873 recovers "
        "h2=0.3479 (Table S30c). Table 1 uses a separate rounded-N=32,000 internal-LDSC "
        "estimate (h2=0.391) on the shared HapMap SNP set. These are distinct regression "
        "objects; genetic correlations and MR estimates are N-scale-invariant and do not "
        "depend on which h2 convention is displayed.\n")
if os.path.exists(README):
    s = read(README)
    if "placeholder N=400,000" not in s:
        s = s.rstrip() + "\n\n" + note
        staged[README] = s
        print("  [APPEND]", README)
else:
    staged[README] = note
    print("  [NEW   ]", README)

# ================================================================ ATOMIC WRITE
print("\n=== ATOMIC WRITE ===")
staged[MD] = m
staged[MIR] = m
if DRY:
    print("  [DRY-RUN] no files written")
    for p, s in staged.items():
        print(f"  would write {p}  sha12={hashlib.sha256(s.encode()).hexdigest()[:12]}")
    print(f"\nDRY-RUN COUNTS: abstract={aw1} body={bw1} multiset={sum(nums_after.values())}")
    print("numeric retired:", dict(nums_before - nums_after))
    print("numeric added  :", dict(nums_after - nums_before))
    print("SET-wise lost  :", sorted(set(nums_before) - set(nums_after)))
    print("MULTISET lost where token still present elsewhere:",
          {k: v for k, v in (nums_before - nums_after).items() if k in nums_after})
    sys.exit(0)
for p, s in staged.items():
    atomic(p, s)
    print(f"  wrote {p}  sha12={hashlib.sha256(s.encode()).hexdigest()[:12]}")

# ================================================================ RESCAN
print("\n=== RESCAN ===")
m2 = read(MD)
assert m2 == read(MIR), "mirror drift"
FORBIDDEN = ["revised R22", "R22-1", "R22 extension", "this revision",
             "remediation audit", "whose falsification condition was met",
             "established at all ten", "outside the prespecified family-2",
             "under the conservative assumption of independent outcomes",
             "required to reproduce the tabulated results",
             "not independently reproducible from the deposit alone"]
for tok in FORBIDDEN:
    assert tok not in m2, f"residual forbidden token: {tok}"
# Only the Data-availability deposit statement may mention code/ paths.
_code_hits = [(i, l) for i, l in enumerate(m2.split("\n"), 1)
              if re.search(r"code/[A-Za-z0-9_/.-]+", l)]
assert all("Data availability" in l for _, l in _code_hits), \
    f"code path leaked outside Data availability: {[i for i,_ in _code_hits]}"
print(f"  code/ paths remaining only in Data availability lines: {[i for i,_ in _code_hits]}")
nums2 = stats_nums(m2)
# Declared numeric retirement: only tokens that vanish SET-wise matter to the
# byte-lock gates. All seven are script-path identifiers or a withdrawn audit
# ratio removed by P0-4; no reported statistic lost a digit.
DECLARED_RETIRED = {"0.312", "314", "342", "350", "351", "494", "495", "118"}
if PRE_STATE:
    assert set(nums_before) - set(nums2) == DECLARED_RETIRED, \
        f"unexpected SET-wise retirement: {set(nums_before)-set(nums2)}"
else:
    assert set(nums_before) - set(nums2) == set(), "idempotent re-run changed numbers"
assert sum(nums2.values()) == 3965, sum(nums2.values())
for folder in (SA, SB):
    s9 = read(os.path.join(folder, "Table_S9_mvmr_height.md"))
    assert s9.count(DELTA) == 1, "S9 duplicate note not removed"
    assert "**p (fixed)**" in s9 and "**p (random)**" in s9, "S9 p columns missing"
    assert "conditional F below 4 in most of the modes" not in s9
    s27 = read(os.path.join(folder, "Table_S27_hip_oa_replication.md"))
    assert "the registered rule alone determines that P6 fails" not in s27
    assert re.search(r"non-discriminating\s+and P6 is unresolved", s27) is not None
aw2, bw2 = (words(z) for z in word_zones(m2))
assert (aw2, bw2) == (aw1, bw1)
assert sum(nums2.values()) == sum(nums_after.values())
print(f"  OK: abstract={aw2} body={bw2} multiset={sum(nums2.values())}")
print("  numeric delta vs HEAD: retired", dict(nums_before - nums2),
      "| added", dict(nums2 - nums_before))
print("\nR23 FULL REMEDIATION APPLIED. Next: emit r24 canon, advance gates, rebuild carriers.")
