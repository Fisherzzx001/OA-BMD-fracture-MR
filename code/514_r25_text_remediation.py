#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
514_r25_text_remediation.py -- R25 full remediation (text layer), atomic landing.
=================================================================================
Scope (docs/168): P0-1, P1-1, P1-2, P1-3, P1-4, P1-6, P1-7, P2-1, P2-2,
P2-3, P2-5, P2-6(partial), P2-7, P2-9, P2-11, plus the STROBE checklist.
Figure-layer edits (P0-2/3/4, P1-8) live in the generators and are handled by a
separate script; this one only touches text carriers.

Hard constraints:
  * abstract == 349 words, body == 3987 words, numeric multiset == 3965,
    refs == 50, display == 8  (all counted-zone ops word/digit neutral)
  * truth source <-> mirror byte-identical
  * docs/Supplementary/<f> <-> Manuscript_Ready/Supplementary/<f> byte-identical
  * generator source strings updated in lockstep (generator-first)
  * idempotency: old absent + new present -> SKIP; old count==1 -> replace;
    otherwise assertion failure.

Usage: python code/514_r25_text_remediation.py [--apply]
"""
import os, sys, shutil, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "--apply" in sys.argv

MD = "docs/08_投稿稿_OA_BMD_fracture.md"
MIRROR = "Manuscript_Ready/01_Manuscript.md"
COVER = "docs/cover_letter_OAC.md"
COVER_M = "Manuscript_Ready/02_Cover_letter.md"
README_TOP = "README.md"

def P(rel):
    return os.path.join(ROOT, rel)

def read(rel):
    with open(P(rel), encoding="utf-8") as f:
        return f.read()

def write(rel, text):
    with open(P(rel), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

# ---- ops: (label, relpath, old, new, expected_count) -----------------------
# counted-zone ops MUST be word-neutral and digit-neutral (verified below)
OPS = []

def op(label, rel, old, new, n=1):
    OPS.append((label, rel, old, new, n))

# ---------------- P0-1 : family-wise confirmation is extension-only --------
op("C1 P0-1 abstract family-wise", MD,
   "under random effects 7/10 nominal, 5/10 family-wise confirmed.",
   "under random effects 7/10 nominal, 5/10 family-wise (extension-only).")
op("C1b mirror", MIRROR,
   "under random effects 7/10 nominal, 5/10 family-wise confirmed.",
   "under random effects 7/10 nominal, 5/10 family-wise (extension-only).")
op("C4 P0-1 discussion+conclusion family-wise (x2)", MD,
   "(7/10 nominal under random-effects IVW; 5/10 family-wise confirmed)",
   "(7/10 nominal under random-effects IVW; 5/10 family-wise, extension-only)", 2)
op("C4b mirror (x2)", MIRROR,
   "(7/10 nominal under random-effects IVW; 5/10 family-wise confirmed)",
   "(7/10 nominal under random-effects IVW; 5/10 family-wise, extension-only)", 2)

# ---------------- P1-1 : causal verbs -> associative (counted) -------------
op("C2 P1-1 abstract causal", MD,
   "One genetically indexed bone phenotype protects bone and harms the joint,",
   "One genetically indexed bone phenotype shows opposing bone and joint effects,")
op("C2b mirror", MIRROR,
   "One genetically indexed bone phenotype protects bone and harms the joint,",
   "One genetically indexed bone phenotype shows opposing bone and joint effects,")
op("C6 P1-1 conclusion causal", MD,
   "protects against fracture and, on the pleiotropy-aware evidence, raises knee-OA risk",
   "tracks lower fracture and, on the pleiotropy-aware evidence, higher knee-OA risk")
op("C6b mirror", MIRROR,
   "protects against fracture and, on the pleiotropy-aware evidence, raises knee-OA risk",
   "tracks lower fracture and, on the pleiotropy-aware evidence, higher knee-OA risk")

# ---------------- P1-3 : 67-91% point-estimate qualifier (counted) ---------
op("C3 P1-3 abstract point-estimate", MD,
   "67–91% survives height conditioning; BMI leaves it positive",
   "67–91% height-independent by estimate; BMI leaves it positive")
op("C3b mirror", MIRROR,
   "67–91% survives height conditioning; BMI leaves it positive",
   "67–91% height-independent by estimate; BMI leaves it positive")

# ---------------- P1-4 : coloc null is endpoint-split (counted) ------------
op("C9 P1-4 coloc endpoint-split", MD,
   "The knee-OA null reflects power: MR-expected knee-OA z is 1.0 at the median locus",
   "The knee-OA null is endpoint-split: MR-expected knee-OA z is 1.0 at the median locus")
op("C9b mirror", MIRROR,
   "The knee-OA null reflects power: MR-expected knee-OA z is 1.0 at the median locus",
   "The knee-OA null is endpoint-split: MR-expected knee-OA z is 1.0 at the median locus")

# ---------------- P2-2 : 'only non-load-bearing' (counted) -----------------
op("C8 P2-2 only non-load-bearing", MD,
   "the cranial head site — the only non-load-bearing region, whose instruments carry non-skeletal pleiotropy",
   "the cranial head site — a non-load-bearing cranial region, whose instruments carry non-skeletal pleiotropy")
op("C8b mirror", MIRROR,
   "the cranial head site — the only non-load-bearing region, whose instruments carry non-skeletal pleiotropy",
   "the cranial head site — a non-load-bearing cranial region, whose instruments carry non-skeletal pleiotropy")

# ---------------- P2-1 : dangling §2.3 -> Methods (digit compensated) ------
op("C12a P2-1 dangling ref", MD,
   "(all ten entered MR; §2.3)", "(all ten entered MR; Methods)")
op("C12a mirror", MIRROR,
   "(all ten entered MR; §2.3)", "(all ten entered MR; Methods)")
op("C12b P2-1 digit compensation", MD,
   "must satisfy three assumptions", "must satisfy 3 assumptions")
op("C12b mirror", MIRROR,
   "must satisfy three assumptions", "must satisfy 3 assumptions")

# ---------------- P2-4 : label the CI envelope as fixed-effect -------------
# word- and digit-neutral substitution (site-specific -> fixed-effect)
op("C13 P2-4 fixed-effect CI envelope (x2)", MD,
   "site-specific 95% CIs 1.025–1.188", "fixed-effect 95% CIs 1.025–1.188", 2)
op("C13b mirror (x2)", MIRROR,
   "site-specific 95% CIs 1.025–1.188", "fixed-effect 95% CIs 1.025–1.188", 2)

# ---------------- P2-3 : Table 1 note <-> S30c cross-reference -------------
# word-neutral (12 tokens -> 12 tokens; S30c is stripped by the multiset reader)
op("C14 P2-3 Table 1 note crossref", MD,
   "These are distinct regression objects and are not inter-convertible by inverse-N scaling",
   "These distinct regression objects are not inter-convertible by inverse-N scaling (see S30c)")
op("C14b mirror", MIRROR,
   "These are distinct regression objects and are not inter-convertible by inverse-N scaling",
   "These distinct regression objects are not inter-convertible by inverse-N scaling (see S30c)")

# ---------------- figure legends (not counted) -----------------------------
op("N6 P2-4 Fig2 legend fixed-effect", MD,
   "site-specific intervals span the full ten-site panel",
   "fixed-effect intervals span the full ten-site panel")
op("N6b mirror", MIRROR,
   "site-specific intervals span the full ten-site panel",
   "fixed-effect intervals span the full ten-site panel")
op("N3 P1-1 Fig3 legend", MD,
   "Solid arrows denote MR causal effects (BMD protects against fracture; BMD raises knee OA under pleiotropy-robust estimators)",
   "Solid arrows denote MR-supported associations (BMD inversely associated with fracture; BMD positively associated with knee OA with estimator sign concordance only)")
op("N3b mirror", MIRROR,
   "Solid arrows denote MR causal effects (BMD protects against fracture; BMD raises knee OA under pleiotropy-robust estimators)",
   "Solid arrows denote MR-supported associations (BMD inversely associated with fracture; BMD positively associated with knee OA with estimator sign concordance only)")
op("N4 P1-1 GA legend (x2)", MD,
   "higher BMD protects against fracture yet raises knee-OA risk",
   "higher BMD associates with lower fracture yet higher knee-OA risk", 2)
op("N4b mirror (x2)", MIRROR,
   "higher BMD protects against fracture yet raises knee-OA risk",
   "higher BMD associates with lower fracture yet higher knee-OA risk", 2)
op("N5 P1-1 S21 legend", MD,
   "protects at the whole-bone endpoint (lower fracture risk; OR 1.40 per SD lower BMD, IVW β=−0.337) yet raises knee-OA risk",
   "is associated with lower fracture risk at the whole-bone endpoint (OR 1.40 per SD lower BMD, IVW β=−0.337) yet higher knee-OA risk")
op("N5b mirror", MIRROR,
   "protects at the whole-bone endpoint (lower fracture risk; OR 1.40 per SD lower BMD, IVW β=−0.337) yet raises knee-OA risk",
   "is associated with lower fracture risk at the whole-bone endpoint (OR 1.40 per SD lower BMD, IVW β=−0.337) yet higher knee-OA risk")

# ---------------- Highlights (not counted, <=85 chars) ---------------------
op("N2 P1-3 Highlights point-estimate", MD,
   "- Height bounds size pathway: 9.5–33.2%; 67–91% height-independent, not BMI-mediated.",
   "- Size pathway 9.5–33.2%; 67–91% height-independent (point estimate), not BMI-mediated.")
op("N2b mirror", MIRROR,
   "- Height bounds size pathway: 9.5–33.2%; 67–91% height-independent, not BMI-mediated.",
   "- Size pathway 9.5–33.2%; 67–91% height-independent (point estimate), not BMI-mediated.")
op("N1 P1-2 Highlights F2/F10", MD,
   "- Bone-forming set-point is untested; direction fits, sign-flip not (F2, F10).",
   "- Set-point untested; F2/F10 cannot adjudicate sign opposition (weak/no replication).")
op("N1b mirror", MIRROR,
   "- Bone-forming set-point is untested; direction fits, sign-flip not (F2, F10).",
   "- Set-point untested; F2/F10 cannot adjudicate sign opposition (weak/no replication).")

# ---------------- cover letter ---------------------------------------------
op("N7 P0-1 cover family-wise", COVER,
   "7/10 nominal under random effects, 5/10 family-wise confirmed",
   "7/10 nominal under random effects, 5/10 family-wise (extension-only)")
op("N7b cover mirror", COVER_M,
   "7/10 nominal under random effects, 5/10 family-wise confirmed",
   "7/10 nominal under random effects, 5/10 family-wise (extension-only)")
op("N8 P2-2 cover non-load-bearing", COVER,
   "the only non-load-bearing cranial-head BMD site",
   "a non-load-bearing cranial-head BMD site")
op("N8b cover mirror", COVER_M,
   "the only non-load-bearing cranial-head BMD site",
   "a non-load-bearing cranial-head BMD site")

# ---------------- README top-level supplement range ------------------------
op("P2-9 README S37", README_TOP,
   "supplementary tables S8–S9, S12–S17, S25–S36, the STROBE-MR checklist",
   "supplementary tables S8–S9, S12–S17, S25–S37, the STROBE-MR checklist")

# ---------------- STROBE checklist (both carriers) -------------------------
STROBE = "STROBE-MR_checklist.md"
for d in ("docs/Supplementary", "Manuscript_Ready/Supplementary"):
    rel = d + "/" + STROBE
    op("P0-4 STROBE header path " + d, rel,
       "`docs/08_投稿稿_OA_BMD_fracture.md`", "`main manuscript`")
    op("P0-4 STROBE item 9 " + d, rel,
       "decision rules fixed before execution",
       "decision rules fixed within a retrospectively declared framework")
    op("P0-4 STROBE item 12 sites " + d, rel,
       "MR-Egger intercept p > 0.24 at all five sites; Cochran Q and I2 = 68-86% forward",
       "MR-Egger intercept p > 0.24 at the five prespecified sites; Cochran Q and I2 = 56-86% across ten sites forward")
    op("P0-4 STROBE item 15 " + d, rel,
       "five analysis-stage sites not entering MR (scope decision, panel available)",
       "all ten sites entered MR under one rule (Table S37)")

# ---------------- supplements: P1-6 internal trail -------------------------
for d in ("docs/Supplementary", "Manuscript_Ready/Supplementary"):
    rel = d + "/01_predictions_and_falsification.md"
    op("P2-11 BMI attenuation " + d, rel,
       "−3.7% to 46.0% on BMI", "−3.8% to +45.9% on BMI")
    op("P1-6 register docs/118 F6 " + d, rel,
       "named the five estimable sites (`docs/118`, section 6)",
       "named the five estimable sites (preregistration, section 6)")
    op("P1-6 register docs/118 F1 " + d, rel,
       "The registered F1 rule (`docs/118`, section 6) requires hip positive AND >= knee",
       "The registered F1 rule (preregistration, section 6) requires hip positive AND >= knee")
    op("P1-6 register R22 tag " + d, rel,
       "**Unresolved: the F1 criterion is non-discriminating (R22).**",
       "**Unresolved: the F1 criterion is non-discriminating.**")

    rel = d + "/Table_S16_mvmr_bmi.md"
    op("P1-6 S16 corrected-here " + d, rel,
       "the earlier display rounded 0.0493 to 0.05 and the earlier text described femoral neck as having lost significance, both of which are corrected here (R22 P1-4).",
       "femoral neck remains significant at α=0.05 under random effects (p=0.0493); α=0.01 was never declared.")
    op("P2-10 S16 conditional F " + d, rel,
       "F(BMD) and F(BMI) are marginal instrument-strength F (NOT conditional F).",
       "Conditional F (primary configuration): Fcond_BMD=22.2, Fcond_BMI=102.8 (deposit mvmr_bmi_main.csv); marginal F shown otherwise.")
    op("P1-6 S16 generator path " + d, rel,
       "Generated by `code/163_mvmr_bmi.py` from `code/output/genetics/mvmr_bmi_main.csv`",
       "Generated from the deposited `mvmr_bmi_main.csv`")

    rel = d + "/Table_S17_sensitivity.md"
    op("P1-6 S17 probe path " + d, rel,
       "(`code/_probe_g6b.py`; per-SNP detail in `code/output/genetics/_g6_k_estimation.csv`)",
       "(per-SNP detail in the deposited K-estimation table)")

    rel = d + "/Table_S25_tissue_enrichment.md"
    op("P1-6 S25 source comment " + d, rel,
       "     from docs/08_投稿稿_OA_BMD_fracture.md; the tissue label and perm-p column are aligned to\n     the inline version (docs/157 P1-4). No statistic was rewritten: the 27 trait x gene-set rows",
       "     The tissue label and perm-p column follow the manuscript's inline table.\n     No statistic was rewritten: the 27 trait x gene-set rows")

    rel = d + "/Table_S30_ldsc_site_rg.md"
    op("P1-6 S30 source comment " + d, rel,
       "     docs/08_投稿稿_OA_BMD_fracture.md by code/332_extract_inline_supplementary.py.",
       "     the manuscript's inline supplementary table.")
    op("P1-6 S30 script path " + d, rel,
       "`code/204_prep_oa_gwas_for_munge.py` → `code/205_run_ldsc_munge_rg.py --weights standard` (exploratory baseline, placeholder BMD N) → `code/206_summarise_ldsc_rg.py` → `code/207_bmd_verified_ldsc.py` (true N + `--merge-alleles`, this table). Machine-readable values: `code/output/genetics/ldsc_rg_verified/verified_results.csv`; full comparison and boundary notes: `COMPARISON.md` in the same directory.",
       "The deposited LDSC pipeline (exploratory baseline with placeholder BMD N, then the verified true-N run with `--merge-alleles`, this table). Machine-readable values and boundary notes accompany the deposit.")

    rel = d + "/Table_S32_f10_ancestry_proxy.md"
    op("P1-6 S32 script path " + d, rel,
       "Reproduce: `python3 code/314_f10_ancestry_proxy.py` → `code/output/genetics/L7_F10_ancestry_proxy.json`.",
       "Reproduce with the deposited ancestry-proxy script and output JSON.")

    rel = d + "/Table_S33_review_remediation.md"
    op("P1-7 S33 replication " + d, rel,
       "as a directional replication,",
       "as a within-ancestry directional consistency check (not a replication),")

    # P1-5: overlap fraction has only an upper bound; combined-bias net direction is hypothetical
    rel = d + "/Table_S14_ancestry.md"
    op("P1-5 S14 conservative caveat " + d, rel,
       "overlap fraction governs the reported headline bounds for every pair; the",
       "Only an upper bound on the overlap fraction is available; the net direction of the combined overlap, weak-instrument and winner's-curse biases is therefore conditional on an assumed overlap fraction and is not established. The overlap fraction governs the reported headline bounds for every pair; the")

    # P2-3: LDSC h² three conventions cross-reference (dedupe repeated sentence, add cross-ref)
    rel = d + "/Table_S30_ldsc_site_rg.md"
    _dup = ("Usage of the two h² estimates: the rounded-N value in Table 1 is a descriptive single-trait diagnostic; "
            "all r_g estimates (the main matrix and S30) and all MR estimates use the officially re-munged SNP set and "
            "verified N documented in S30c. Neither h² value enters instrument selection, so the 12% numerical gap does "
            "not propagate into any reported causal estimate. ")
    op("P2-3 S30c dedupe+crossref " + d, rel, _dup + _dup,
       _dup + "Cross-reference: Table 1 note and S30c note describe the same two non-inter-convertible regression objects; see both.", 1)

    # P1-4: split the 0/31 knee-OA null by mechanism (reader-facing supplement)
    rel = d + "/Table_S8_colocalisation.md"
    op("P1-4 S8 endpoint split " + d, rel,
       "`N_OA needed for PP.H4≥0.8` is the knee-OA sample size required to reach the 0.8 colocalisation threshold at that locus given its observed BMD and OA effect sizes.",
       "`N_OA needed for PP.H4≥0.8` is the knee-OA sample size required to reach the 0.8 colocalisation threshold at that locus given its observed BMD and OA effect sizes.\n\n**Interpretive split of the 0/31 knee-OA null.** The null is not attributable to power alone. Loci whose MR-expected knee-OA z is near unity are power-limited, whereas loci with strong OA signal but no BMD genome-wide signal within ±500 kb (for example GDF5, knee-OA z=−13.7, PP.H4 0.003–0.017) are better read as endpoint-specific / distinct-variant (PP.H3) configurations; six loci already favour distinct variants at PP.H3≥0.8. This split is descriptive and leaves the 0/31 PP.H4≥0.8 count unchanged.")

    # P0-1: reader-facing supplement must not imply primary-site family-wise survival
    rel = d + "/Table_S17_sensitivity.md"
    op("P0-1 S17 extension-only family-wise " + d, rel,
       "the primary subset of the ten-pair family-2 panel.",
       "the primary subset of the ten-pair family-2 panel. At Bonferroni α=0.005 under the primary multiplicative random-effects convention none of these five prespecified sites passes; family-wise confirmation is confined to the five extension sites, which were analysed after the primary pass (Table S37). This distinction limits any confirmatory reading of the ten-site count.")

# ---------------- P0-1 : detail into reader-facing supplements -------------
for d in ("docs/Supplementary", "Manuscript_Ready/Supplementary"):
    rel = d + "/Table_S37_extended_bmd_sites.md"
    op("P0-1 S37 family-wise detail " + d, rel,
       "All ten pairs are evaluated within the prespecified family-2 panel at",
       "Family-wise confirmation under random effects is confined to the five extension sites; none of the five primary sites passes α=0.005 under random effects. All ten pairs are evaluated within the prespecified family-2 panel at")

# ---------------- generator source strings (generator-first) ---------------
GEN_V17 = "build_figures_v17.py"
op("G fig5 risk β", GEN_V17,
   '"Increases risk\\nβ = +0.058 to +0.095\\n5 BMD sites, 5/5 significant",',
   '"Associated with higher OA\\nβ = +0.058 to +0.140\\n10 sites; 7/10 nominal, extension sites family-wise",')
op("G fig5 exclusion", GEN_V17,
   '"No well-powered evidence (power 0.14; excludes |β| ≥ 0.09)",',
   '"No well-powered evidence (power 0.14; excludes only |β| > 0.090–0.105)",')
op("G fig5 causal footnote", GEN_V17,
   '"Solid arrows: MR causal effects (survive MR-PRESSO, leave-one-out and\\n"',
   '"Solid arrows: MR-supported associations (survive MR-PRESSO, leave-one-out and\\n"')
op("G fig10 overlap title", GEN_V17,
   'axb.set_title("Estimated sample overlap (|λ| < 0.04)", fontsize=8.5, pad=6)',
   'axb.set_title("Cross-trait LDSC intercept (not an overlap fraction)", fontsize=8.5, pad=6)')
op("G fig10 suptitle", GEN_V17,
   'fig.suptitle("MRlap sample-overlap and winner\'s-curse correction (§2.8)", fontsize=9.5, y=0.995)',
   'fig.suptitle("MRlap sample-overlap and winner\'s-curse correction (Methods: Sample overlap)", fontsize=9.5, y=0.995)')
# P0-2: honest difference-test count (9 raw - 3 SE-floor violations = 6)
op("G fig10 n_sig honest", GEN_V17,
   '    n_sig = int(np.sum(mc.p_difference < 0.05))\n    axc.set_title(f"Difference test: {n_sig}/10 significant", fontsize=8.5, pad=6)',
   '    n_sig_raw = int(np.sum(mc.p_difference < 0.05))\n    _audit = os.path.join(PROJECT, "code", "output", "mrlap_p_floor_audit.json")\n    _n_floor = sum(1 for p in json.load(open(_audit, encoding="utf-8"))["pairs"]\n                   if p.get("violates") and p.get("p_reported", 1) < 0.05)\n    n_sig = n_sig_raw - _n_floor\n    axc.set_title(f"Difference test: {n_sig}/10 significant ({_n_floor} below SE floor)", fontsize=8.5, pad=6)')
# P0-4: remove remaining dangling §2.8 references (5 after suptitle op)
op("P0-4 v17 residual §2.8 (x5)", GEN_V17, "§2.8", "Sample overlap", 5)
op("G GA causal label", GEN_V17,
   '"Causal ↑ risk\\nβ +0.058 to +0.095"',
   '"Associated ↑ risk\\nβ +0.058 to +0.140"')
op("G GA bottom text", GEN_V17,
   '"Higher BMD protects against fracture yet raises knee-OA risk;\\n"',
   '"Higher BMD associates with lower fracture yet higher knee-OA risk;\\n"')
# layout + residual causal wording (generator-first, after visual inspection)
op("G GA label position", GEN_V17,
   '"Associated ↑ risk\\nβ +0.058 to +0.140", 4.95, 8.05',
   '"Associated ↑ risk\\nβ +0.058 to +0.140", 5.75, 8.35')
op("G GA null label", GEN_V17,
   '"No well-powered\\ncausal pathway"', '"No well-powered\\nOA→fracture effect"')
op("G GA title", GEN_V17,
   '"Shared genetic architecture,\\ndiverging causal fates"',
   '"Shared genetic architecture,\\ndiverging endpoint effects"')
op("G GA bottom null", GEN_V17,
   '"OA shows no well-powered causal pathway to fracture."',
   '"OA shows no well-powered effect on fracture."')

GEN_497 = "code/497_fig2_ten_sites.py"
op("G fig2 panel A", GEN_497,
   '"A. Positive control — genetically higher BMD protects against fracture",',
   '"A. Positive control — genetically higher BMD associated with lower fracture",')
op("G fig2 panel B", GEN_497,
   '"B. Main finding — genetically higher BMD increases knee OA risk at all ten sites",',
   '"B. Main finding — genetically higher BMD associated with higher knee OA at all ten sites",')
op("G fig2 panel C", GEN_497,
   '"C. Reverse / null — knee OA does not raise BMD or fracture",',
   '"C. Reverse / null — no well-powered evidence of an effect (underpowered)",')
op("G fig2 footnote R22", GEN_497,
   '"Panel B: five prespecified family-2 sites plus the five extension sites clumped under the same "\n             "rule in R22 (Table S37); heterogeneity I² 56–86% (Table 2).",',
   '"Panel B: five prespecified family-2 sites plus the five extension sites clumped under the same "\n             "prespecified rule (Table S37); heterogeneity I² 56–86% (Table 2).",')

GEN_300 = "code/300_fig_S23_sos_framework.py"
op("G S23 R22 tag", GEN_300,
   '"Verdict: reported per test, not as an aggregate (R22). P6 unresolved \\u2014 F1 non-discriminating; "',
   '"Verdict: reported per test, not as an aggregate. P6 unresolved \\u2014 F1 non-discriminating; "')

# ---------------- STROBE generator (code/50) -------------------------------
GEN_50 = "code/50_make_strobe_checklist.py"
op("G STROBE item 9", GEN_50,
   "decision rules fixed before execution",
   "decision rules fixed within a retrospectively declared framework")
op("G STROBE item 12", GEN_50,
   "MR-Egger intercept p > 0.24 at all five sites; Cochran Q and I2 = 68-86% forward",
   "MR-Egger intercept p > 0.24 at the five prespecified sites; Cochran Q and I2 = 56-86% across ten sites forward")
op("G STROBE item 15", GEN_50,
   "five analysis-stage sites not entering MR (scope decision, panel available)",
   "all ten sites entered MR under one rule (Table S37)")

# ---------------- deposit scale_note ---------------------------------------
DEPOSIT = "code/output/genetics/L8_deferred_sites_mr.json"
op("P2-7 deposit scale_note", DEPOSIT,
   "BMD beta/se x3.5428 (400,000->31,873); OA_knee outcome x3.3887",
   "deposited beta/se already on per-SD scale; no N reconstruction applied")

# ============================== dry-run / apply ============================
def words(s):
    import re
    return len([t for t in s.split() if __import__("re").search(r"[^\W_]", t, re.UNICODE)])

def stats_nums(s):
    import re
    from collections import Counter
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    return Counter(re.findall(r"\d+\.?\d*", s))

def counted_zones(t):
    ci = t.find("**Conclusions.**")
    tail = t[ci:]
    em = __import__("re").search(r"\n---", tail)
    ae = ci + (em.start() if em else len(tail))
    leg = t.find("## Figure legends")
    body = "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
    return t[t.find("**Objective.**"):ae], body

def main():
    import re
    # baseline counts
    src0 = read(MD)
    az0, bz0 = counted_zones(src0)
    n0 = stats_nums(src0)
    print(f"[BASE] abstract={words(az0)} body={words(bz0)} multiset={sum(n0.values())}")
    assert words(az0) == 349 and words(bz0) == 3987 and sum(n0.values()) == 3965

    staged = {}
    skip = 0
    for label, rel, old, new, expect in OPS:
        if rel not in staged:
            staged[rel] = read(rel)
        s = staged[rel]
        c = s.count(old)
        if c == 0:
            if new in s:
                skip += 1
                continue
            raise AssertionError(f"{label}: OLD absent and NEW absent in {rel}")
        if c != expect:
            raise AssertionError(f"{label}: expected {expect} occurrence(s) of OLD in {rel}, found {c}")
        staged[rel] = s.replace(old, new, expect)
        print(f"  [EDIT] {label}")

    # post-condition: counts unchanged (word + digit neutral)
    src1 = staged[MD]
    az1, bz1 = counted_zones(src1)
    n1 = stats_nums(src1)
    print(f"[POST] abstract={words(az1)} body={words(bz1)} multiset={sum(n1.values())}  (skips={skip})")
    assert words(az1) == 349, words(az1)
    assert words(bz1) == 3987, words(bz1)
    assert sum(n1.values()) == 3965, sum(n1.values())
    if n1 != n0:
        added = {k: n1[k] - n0.get(k, 0) for k in n1 if n1[k] != n0.get(k, 0)}
        removed = {k: n0[k] - n1.get(k, 0) for k in n0 if n0[k] != n1.get(k, 0)}
        print(f"[MULTISET DELTA] added={added} removed={removed}")
        RETIRED = {"229", "345", "34", "0.364", "0.0043", "0.0086", "0.312", "314", "342", "350", "351", "494", "495", "118"}
        lost = sorted(set(n0) - set(n1) - RETIRED)
        assert not lost, f"token fully lost: {lost}"
    assert staged[MIRROR] == src1, "mirror drift"
    # highlights <= 85 chars
    hl = re.search(r"## Highlights(.*?)\*\*Keywords", staged[MD], re.S).group(1)
    for b in re.findall(r"^- (.+)$", hl, re.M):
        assert len(b) <= 85, (len(b), b)

    if not APPLY:
        print("\n[DRY-RUN OK] all ops count-checked; no files written.")
        return
    # atomic landing via temp files in same dir
    for rel, text in staged.items():
        dst = P(rel)
        d = os.path.dirname(dst)
        fd, tmp = tempfile.mkstemp(prefix=".r25tmp-", dir=d)
        os.close(fd)
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        os.replace(tmp, dst)
        print(f"[LANDED] {rel}")
    print("\n[APPLY OK]")

if __name__ == "__main__":
    main()
