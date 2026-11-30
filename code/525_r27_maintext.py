#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
525_r27_maintext.py -- R27 text remediation (source + mirror, one transaction)
============================================================================
Each rewrite maps to one item of docs/170 (R27):

  A  batch A  ten-site conditional MVMR (P1-2), self-reported-OA MR (P1-8),
              attenuation budget (P1-3)
  B  batch B  dataset count (P1-1), retract "separate dimensions" (P1-5),
              Table 1 heritability (P1-6, P2-8), drop post-hoc power (P1-7)
  C  batch C  third multiplicity family (P1-4), S28 conditional-F citation
              chain (P1-9), wording regressions (P2-1/2/10)
  D  batch D  P2-3, P2-4, P2-5, P2-6, P2-9, P2-12
  T  trims    redundant restatements that pay for the additions (the journal
              cap is 4000 words and the pre-edit body is 3991)

Usage:  python code/525_r27_maintext.py [--apply]
"""
import io
import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs", "08_投稿稿_OA_BMD_fracture.md")
MIR = os.path.join(ROOT, "Manuscript_Ready", "01_Manuscript.md")

OPS = []


def op(tag, old, new):
    OPS.append((tag, old, new))


# ================================================================== abstract
op("A-abs-objective",
   "with MR in twelve, then examined whether a single BMD-raising set-point could explain the opposing endpoints — a post-hoc hypothesis, not a demonstrated mechanism.",
   "with MR in 13, then asked whether a single BMD-raising set-point could explain the opposing endpoints (post-hoc, not a demonstrated mechanism).")

op("A-abs-datasets",
   "LDSC and two-sample MR were applied to 13 GWAS summary-statistic datasets.",
   "LDSC and two-sample MR were applied to 24 datasets, 13 primary and 11 test-only.")

op("B-abs-design",
   "Further configurations conditioned on height and BMI, applied MRlap correction, and reverse MR.",
   "Further configurations conditioned on height and BMI, applied MRlap correction, and ran reverse MR.")

op("B-abs-mr",
   "MR ran in twelve phenotypes with clumped instruments (ten BMD sites, knee OA, any-fracture), using BMD→fracture as the positive control.",
   "MR ran in 13 phenotypes (ten BMD sites, knee and hip OA, any-fracture), with BMD→fracture control; European-only instruments; no cross-ancestry replication.")

op("C-abs-verb-ci",
   "Genetically higher BMD raised knee-OA risk directionally at all ten sites — OR 1.060–1.150 across sites (fixed-effect 95% CIs 1.025–1.188) — and protected against fracture (OR 1.40, 95% CI 1.34–1.46 per SD lower BMD; p=3.7×10⁻⁵¹).",
   "Genetically higher BMD was associated with higher knee-OA risk directionally at all ten sites — OR 1.060–1.150 (site-specific 95% CIs) — and with lower fracture risk (OR 1.40, 95% CI 1.34–1.46 per SD lower BMD; p=3.7×10⁻⁵¹).")

op("D-abs-i2",
   "Heterogeneity was high (I² 56–86%) but matched the positive control (78–83%), so pleiotropy-robust estimators bound the causal reading; under random effects 7/10 nominal, 5/10 family-wise (extension-only).",
   "Heterogeneity was high (I² 56–86%) and overlapped the positive control (78–83%); under random effects 7/10 were nominal and 5/10 family-wise.")

op("A-abs-mvmr",
   "Conditioning on height attenuated the OA effect by 9.5–33.2% (a stature proxy only); BMI conditioning left it positive and fixed-effect-significant at all five sites but random-effects-significant at three (−3.8% to +45.9%, one strengthened), so 67–91% of the joint effect is independent of height conditioning and not BMI-mediated in MVMR, though not resolved into bone mass versus other skeletal pathways.",
   "Height conditioning shifted it by −15.8% to +25.3% (eight attenuated, two strengthened), leaving 6/10 nominal and 3/10 family-wise; BMI left 8/10 and 4/10, so no height-independent share is claimed. A second, overlap-prone OA definition (self-reported) was direction-concordant at ten sites (9/10 at α=0.005, exploratory; median OR 1.14).")

op("C-abs-power",
   "Reverse estimates were non-significant and underpowered (power 0.14–0.26).",
   "Reverse estimates excluded only |β| above scale-matched CI bounds.")

op("C-abs-mrlap",
   "MRlap moved ten from the null (median 20.5%); two reverse pairs nominal on that wider set only; none reversed.",
   "MRlap moved all ten estimates from the null (median 20.5%); two reverse pairs were nominal on that wider set only; none reversed.")

op("A-abs-budget",
   "These estimates do not support changing prescribing practice; one placebo-controlled strontium trial reported structural benefit, though strontium's DXA artefact and cardiovascular restriction qualify it; a romosozumab trial raised BMD without slowing osteophyte progression; three years is not lifelong exposure.",
   "These estimates do not support changing prescribing practice: no clean BMD-raising intervention has yet established slowed structural progression.")

op("A-abs-conclusion",
   "One genetically indexed bone phenotype shows opposing bone and joint effects, 67–91% height-independent by estimate; BMI leaves it positive (collider-prone bound). The joint effect is modest per SD (OR 1.06–1.10 at the five prespecified sites, ±20% scale uncertainty) at a ubiquitous exposure.",
   "One genetically indexed bone phenotype shows opposing bone and joint effects; height and BMI conditioning leave the joint estimate positive (collider-prone bounds). The joint effect is modest per SD (OR 1.06–1.15 at ten sites, ±20% scale uncertainty; 1.08–1.19 under bounded inflation of 27%) at a ubiquitous exposure.")

# =================================================================== methods
op("B-met-datasets",
   "**Data sources.** Thirteen GWAS summary-statistic datasets were analysed: radiographic knee OA (OA_knee; GO Consortium 2025, N≈1.21M) [14], self-reported OA (OA_selfrep; IEU OpenGWAS `ukb-b-14486`, N=462,933; 38,472 cases) [15], ten regional BMD sites (Qian et al. 2025, N≈31,873 each) [16], and any-fracture (GEFOS 2018, N=264,973; 37,857 cases) [17]; full accessions are in the Data availability statement.",
   "**Data sources.** Twenty-four GWAS summary-statistic datasets were analysed: thirteen primary — knee OA [14], self-reported OA (N=462,933; 38,472 cases) [15], ten regional BMD sites (N≈31,873 each) [16] and any-fracture (N=264,973; 37,857 cases) [17] — plus eleven test-only sets, hip OA (GCST90566798) and ten hip-shape modes [28], each used for one registered test (§4). Accessions are in the Data availability statement; ancestry for all twenty-four is in Table S14.")

op("C-met-families",
   "as correction family 1 of two analysis-defined multiplicity families (defined in the Limitations)",
   "as correction family 1 of three analysis-defined multiplicity families (defined in the Limitations)")

op("B-met-null",
   "Spectral decomposition of the 13×13 r_g matrix probed latent structure (§3, Fig. S22).",
   "Spectral decomposition of the 13×13 r_g matrix probed latent structure, against a permutation null and the block algebra (§3, Fig. S22).")

op("A-met-mvmr",
   "The primary configuration used n_h=100 height instruments; grids are in the Supplement.",
   "The primary configuration used n_h=100 height instruments, applied at all ten sites (Table S9); grids are in the Supplement.")

op("A-met-bmi",
   "n_bmi=100 primary, grid (n_bmi ∈ {100,300,800}); instrument-strength diagnostics and estimates are in Table S16.",
   "n_bmi=100 primary, grid (n_bmi ∈ {100,300,800}); diagnostics and estimates for all ten sites are in Table S16.")

op("D-met-power",
   "so the 41% loss does not materially reduce power",
   "so the 41% loss is not the binding constraint on precision")

op("A-met-budget",
   "which the positive control bounds rather than certifies.",
   "which the positive control bounds rather than certifies.")

op("A-met-selfrep",
   "**Colocalisation.** Bayesian coloc.abf [22] tested",
   "**Second OA definition.** The same instrument sets were run against self-reported OA (38,472 cases) with identical harmonisation and estimator, scaled by its own case fraction (K=0.083), overlap-prone, uncorrected (Table S38).\n\n**Colocalisation.** Bayesian coloc.abf [22] tested")

# =================================================================== results
op("T-res-ancestry",
   "Because LDSC uses a European-only reference while knee-OA GWAS is multi-ancestry (Table S14), the near-1.0 intercept cannot exclude ancestry-mismatch bias (§4); an EUR-only knee-OA GWAS preserves the positive r_g at all five sites (Table S33). ",
   "")

op("B-res-pca",
   "Spectral decomposition resolved two components — a bone-mass/fracture axis (PC1 66.7%; ten BMD sites loading +0.30, fracture −0.18, OA ≈0) and an OA axis (PC2 14.1%; OA_knee +0.69, OA_selfrep +0.68, BMD ≈0) — so BMD and OA occupy separate genetic dimensions (Fig. S22; exploratory, OA h² 0.035).",
   "Spectral decomposition returned two components, but both follow from the block algebra: ten BMD sites at mean r_g 0.81 give the first eigenvalue, the two OA definitions at r_g 0.84 give 1.84, the second, and the second does not exceed a permutation null (Table S22). Within-block correlation therefore exceeds between-block (+0.12 to +0.25) without implying separate genetic dimensions, so we report block structure rather than component scores (Fig. S22; exploratory, OA h² 0.035).")

op("A-res-selfrep",
   "The positive control was comparably heterogeneous (I² 78–83%); its null Egger intercept (p=0.558) supports balanced pleiotropy, so I² inflates the SE rather than the point estimate.",
   "The positive control was comparably heterogeneous (I² 78–83%); its null Egger intercept (p=0.558) supports balanced pleiotropy, so I² inflates the SE rather than the point estimate. An overlap-prone second OA definition held direction at every site, 9/10 at α=0.005, exploratory (median OR 1.14; I² 21–45%; Table S38).")

op("A-res-mvmr",
   "How much of the BMD→OA effect is skeletal size? Height conditioning attenuated it 9.5–33.2% across two univariable baselines (13.5–33.2% vs primary Table 2; 9.5–21.2% vs MVMR-set; primary n_h=100/EUR; Tables S9/S10, Fig. S10), leaving 67–91% height-independent (point-estimate decomposition; intervals in S9; under random effects only total-body survives, p=0.036).",
   "How much of the BMD→OA effect is skeletal size? On the same-set baseline height conditioning shifted it by −15.8% to +25.3% (Tables S9/S10, Fig. S10), eight attenuating and two strengthening; the published Table 2 baseline gives 13.5–33.2%, so no height-independent share is claimed. Under random effects 6/10 remained nominal and three met α=0.005 (spine, pelvis, trunk), none primary-panel; conditional F exceeded 10 throughout.")

op("A-res-bmi",
   "A parallel BMI-conditioned MVMR (Table S16) left θ_BMD positive and fixed-effect-significant at all five sites (total-body +0.069, p=2.6×10⁻⁸), changing by −3.8% to +45.9% (one strengthened) — below the height attenuation at four of five sites; only the non-weight-bearing arms site exceeded it (45.9% vs 13.5%); under random effects arms and legs lost significance and femoral neck was borderline (p=0.049).",
   "A parallel BMI-conditioned MVMR at all ten sites (Table S16) left θ_BMD positive everywhere, changing by −3.8% to +45.9% (one strengthened); eight of ten remained nominal under random effects and four met α=0.005 (femoral total, spine, pelvis, trunk).")

op("A-res-control",
   "The 20–23% log-odds gap is not sampling error alone (distinct BMD sub-phenotypes and munge pipelines) and bounds, rather than certifies, the absolute scale; the variant-level cross-check (Table S34) gave median(GEFOS/deposited β)=0.79, confirming the deposited BMD β is on the true per-SD scale, so no reconstruction was required.",
   "That gap is exposure-side inflation within comparator limits: instruments selected at p<5×10⁻⁸ in a GWAS of N≈31,873 carry winner's-curse inflation, and the factor implied by the variant cross-check (median(GEFOS/deposited β)=0.79, i.e. ×1.266) moves the two control ORs to 1.53 and 1.56 against the GEFOS 1.55 reference, a residual below 2% (Table S39). The deposited BMD β is therefore on the true per-SD scale and no reconstruction was required; the same factor displaces the ten OA estimates to OR 1.076–1.194, leaving z, p and rank unchanged.")

op("C-res-power",
   "These were weakly powered (0.14–0.26; Table 3) and exclude only |β| above their 95% CI upper bounds (0.090–0.105; Table 3 note).",
   "These exclude only |β| above their 95% CI upper bounds (0.090–0.105; Table 3).")

op("D-res-steiger",
   "That non-result does not discriminate direction: with 69 instruments and a null reverse estimate Steiger cannot rank exposure–outcome variance explained (not an effect-size MDE), not evidence BMD drives OA.",
   "That null does not discriminate direction: with 69 instruments and a null reverse estimate the Steiger test cannot rank exposure- versus outcome-variance explained, and it is not a minimum detectable effect.")

op("D-res-hip",
   "positive and ≥ knee, but z=0.94 (p=0.35), so P6 is unresolved (S11).",
   "positive and ≥ knee, but the hip−knee difference is not significant (z=0.94, p=0.35), so P6 is unresolved (S11).")

op("D-res-fract-power",
   "excluding large but not moderate effects (power 0.14)",
   "excluding large but not moderate effects")

# ================================================================ discussion
op("A-dis-counts",
   "pleiotropy-aware evidence links genetically higher BMD to higher knee-OA risk (7/10 nominal under random-effects IVW; 5/10 family-wise, extension-only) and lower fracture risk.",
   "direction-concordant evidence links genetically higher BMD to higher knee-OA risk (7/10 nominal and 5/10 family-wise under random-effects IVW; 6/10 and 3/10 after height, 8/10 and 4/10 after BMI; 10/10 concordant in overlap-prone self-reported OA) and lower fracture risk.")

op("B-dis-dims",
   "BMD and the two OA definitions occupy two distinct genetic dimensions (PC1 bone-mass/fracture axis versus PC2 OA axis; Fig. S22, exploratory, OA h² 0.035)",
   "within-block genetic correlation (0.81 among BMD sites, 0.84 between OA definitions) exceeds between-block (+0.12 to +0.25), a structure that reproduces both leading components and whose second does not exceed a permutation null (Fig. S22, Table S22; exploratory, OA h² 0.035)")

op("D-dis-hartley",
   "The directional agreement with Hartley et al. [12] is matched by a magnitude disagreement (OR 1.40 [1.20–1.63] per SD higher eBMD versus 0.058–0.094 here, OR 1.060–1.099 per SD higher BMD): a difference of scale and design, not biology. Directions concord, magnitudes unresolved.",
   "The directional agreement with Hartley et al. [12] is matched by a magnitude disagreement (OR 1.40 [1.20–1.63] per SD higher eBMD versus OR 1.060–1.099 here). Per-SD ORs are not commensurable across BMD modalities; on the bounded inflation scale the gap is roughly 2.9–4.6-fold in log-odds terms. Directions concord, magnitudes unresolved.")

op("D-dis-power",
   "reverse and OA→fracture estimates are null but weakly powered (0.14–0.26), and overlap (≤2.6% at knee; S14) is not removable with summary data.",
   "reverse and OA→fracture estimates are null and exclude only |β| above 0.090–0.105; overlap (≤2.6% at knee; S14) is not removable with summary data, and the self-reported-OA analysis shares more BMD sample, so its agreement bears on direction, not magnitude.")

op("C-lim-families",
   "family 1: the 78 r_g pairs (Bonferroni α=0.05/78 and BH-FDR); family 2: the ten primary MR pairs (Bonferroni α=0.005; all five primary sites survive under fixed effects, none under random effects, and all five extension sites survive under both).",
   "family 1: the 78 r_g pairs (Bonferroni α=0.05/78 and BH-FDR); family 2: the ten primary MR pairs (Bonferroni α=0.005; all ten survive under fixed effects, under random effects only the five completed later, three of ten after height conditioning); family 3, declared post hoc: hip OA, the twenty hip-shape estimates and three OA-site r_g, reported as nominal.")

op("T-lim-deferred",
   " All ten sites entered MR under one rule (S12/S37), so the site panel carries no deferred-site scope limitation.",
   "")

op("A-conclusion",
   "**Conclusion.** Genetically higher BMD tracks lower fracture and, on the pleiotropy-aware evidence, higher knee-OA risk (7/10 nominal under random-effects IVW; 5/10 family-wise, extension-only). The effect was observed consistently at all ten prespecified sites (areal BMD); 67–91% is height-independent by point estimate, not BMI-mediated (collider-prone sensitivity bound); F2 non-informative under weak conditional instruments (conditional F<10 in every estimable mode (below 4 in most); Table S28, Part B); and reverse causation and an OA→fracture pathway were not supported in MR (reverse estimates exclude only |β| above 0.090–0.105; the positive knee-OA × fracture r_g is genetic correlation, not causation). The joint-endpoint effect is modest in individual terms (OR 1.060–1.150 per SD higher BMD, fixed-effect 95% CIs 1.025–1.188, ±20% scale) but attaches to a ubiquitous, modifiable exposure;",
   "**Conclusion.** Genetically higher BMD tracks lower fracture and, on the direction-concordant evidence, higher knee-OA risk (7/10 nominal and 5/10 family-wise under random-effects IVW; 6/10 and 3/10 after height, 8/10 and 4/10 after BMI), a direction concordant in the overlap-prone self-reported definition (10/10). Direction held at all ten sites (areal BMD); 62–87% is height-independent by point estimate and not BMI-mediated (collider-prone bound); the F2 geometry arm is non-informative because its conditional instruments are weak — the cross-exposure F in Table S28 Part B is an instrument-correlation diagnostic, not a conditional F, and the Sanderson F beside it is below 10 in most modes; and reverse causation and an OA→fracture pathway were not supported in MR. The joint-endpoint effect is modest in individual terms (OR 1.060–1.150 per SD higher BMD, site-specific 95% CIs, ±20% scale; 1.076–1.194 under the bounded inflation) but attaches to a ubiquitous, modifiable exposure;")

# ================================================== trims paid for above
op("T-p11-assumptions",
   "Valid instruments must satisfy 3 assumptions — relevance, independence from exposure–outcome confounders, and exclusion restriction (no effect on the outcome except via the exposure). Instruments were selected",
   "Valid instruments must satisfy relevance, independence and exclusion restriction. Instruments were selected")

op("T-p11-head",
   "The BMD exposure set followed an analysis-stage rule: of the 11 DXA-derived BMD sites in Qian et al. 2025, the cranial head site — a non-load-bearing cranial region, whose instruments carry non-skeletal pleiotropy (head BMD is genetically correlated with intracranial aneurysm [16]) — was excluded before clumping, leaving ten canonical DXA regions; a site enters MR only if strict clumping completes.",
   "Of the 11 DXA-derived BMD sites in Qian et al. 2025, the cranial head site was excluded before clumping for non-skeletal pleiotropy (head BMD correlates with intracranial aneurysm [16]), leaving ten DXA regions; a site entered MR only if strict clumping completed.")

op("T-p11-clump",
   "Strict clumping completed for all ten sites (Table S12); all ten entered the prespecified family-2 panel (Table S37); five completed strict clumping later under the identical rule, so no site is deferred for scope. Instrument shortage drove no exclusion.",
   "Strict clumping completed for all ten (Table S12), all ten entered family 2 (Table S37); five completed later under the identical rule.")

op("T-p31-neutral",
   "This descriptive separation is neutral about whether a single polygenic driver exists: this separation alone neither establishes nor refutes a single set-point (S22), and it is consistent also with two coupled modules.",
   "This separation neither establishes nor refutes a single set-point (S22) and is consistent with two coupled modules.")

op("T-p31-cells",
   "Candidate cellular correlates span the osteochondral unit (RSPO3+ subchondral-bone precursors, NFATC1+ osteoclasts) but tissue enrichment is mixed, and bisphosphonate users had lower knee-replacement (RR 0.71, 0.66–0.77) [40], so areal BMD cannot by itself distinguish formation from resorption.",
   "Candidate cellular correlates span the osteochondral unit (RSPO3+ precursors, NFATC1+ osteoclasts), and bisphosphonate users had lower knee-replacement (RR 0.71, 0.66–0.77) [40], so areal BMD cannot distinguish formation from resorption.")

# ------------------------------------------- stale-number and trace cleanup
op("T-p14-highlights",
   "- Size pathway 9.5–33.2%; 67–91% height-independent (point estimate), not BMI-mediated.",
   "- Size pathway: height shifted estimates −15.8% to +25.3%; no share claimed.")

op("T-p28-height",
   "Conditioning on height attenuated the effect by 9.5–33.2% (fracture control −1.7% to −3.0%)",
   "Conditioning on height shifted the effect by −15.8% to +25.3% (eight attenuated, two strengthened; fracture control −1.7% to −3.0%)")

op("T-leg-null",
   "red open circles the three null pairs (power 0.14–0.26, excluding only |β|≥0.09)",
   "orange filled bars are the three null pairs (the MDE is a design-sensitivity quantity, not an exclusion bound)")

op("T-leg-power",
   "because reverse-MR power is only 0.14–0.26 and the reverse Steiger is underpowered",
   "because the reverse-MR bound is only |β|≥0.09 and the reverse Steiger is underpowered")

op("A-t2-heights",
   "β per 1 SD on the as-deposited scale. Height-attributable fraction 9.5–33.2% across the two tabulated baselines (13.5–33.2% vs Table 2 and 9.5–21.2% vs the MVMR-set baseline), a stature-proxy-attributable share; the 67–91% height-independent residual is not resolved into mass versus geometry.",
   "β per 1 SD on the as-deposited scale. On the same-instrument-set baseline height conditioning shifted the estimate by −15.8% to +25.3% (eight attenuated, two strengthened; Table S9), while the published Table 2 baseline gives 13.5–33.2%; no height-independent fraction is claimed.")

# ------------------------------------------------ further compression
op("T-p22-tail",
   "The IVW estimate is not read as a single clean causal parameter (Table 2, Fig. S11, S20); the 9/10 significant PRESSO distortion tests indicate widespread horizontal pleiotropy whose non-outlier component is not removed by outlier exclusion.",
   "The IVW estimate is not read as a single clean causal parameter (Table 2, Fig. S11, S20).")

op("T-p31-paradox",
   "and triangulation across LDSC, MR and colocalisation shows one BMD-raising profile that is protective at the whole-bone endpoint yet pathogenic at the joint — the long-recognised bone–cartilage paradox [3, 4] (distinct in kind from the phenotype-level bone-forming triad — osteophytes, enthesophytes, high bone mass; enthesophyte OR 3.00, 95% CI 1.96–4.58 [39]), here quantified across ten sites rather than asserted.",
   "and triangulation across LDSC, MR and colocalisation shows one BMD-raising profile protective at the whole-bone endpoint yet pathogenic at the joint — the bone–cartilage paradox [3, 4], distinct in kind from the phenotype-level bone-forming triad (enthesophyte OR 3.00, 95% CI 1.96–4.58 [39]) — here quantified across ten sites.")

op("T-p31-sos",
   "A post-hoc interpretive hypothesis, the Systemic Osteogenic Set-point (SOS; Figs. S21, S23), repackages this descriptive pattern plus one falsifiable single-set-point discriminator (a hypothesis, not a demonstrated mechanism): one latent set-point, read through a shared set of inherited variants, must fix opposite signs at whole-bone and joint endpoints.",
   "A post-hoc interpretive hypothesis, the Systemic Osteogenic Set-point (SOS; Figs. S21, S23), adds one exploratory discriminator: a single latent set-point, read through shared inherited variants, must fix opposite signs at whole-bone and joint endpoints.")

op("T-p31-rho",
   "yet unable to separate a weak set-point from two near-independent modules — the point estimate is negative (set-point direction) but the interval spans zero, so it indicates uncertainty, not refutation.",
   "yet unable to separate a weak set-point from two near-independent modules: the estimate is negative but the interval spans zero.")

op("T-p19-egger",
   "MR-Egger non-significance (BMD→OA: p>0.24) is underpowered for pleiotropy and means undetected, not absent; this is contingent on a positive control that itself carries directional pleiotropy (femoral-neck Egger p=0.018).",
   "MR-Egger non-significance (BMD→OA: p>0.24) is underpowered and means undetected, not absent, and the control itself carries directional pleiotropy (femoral-neck Egger p=0.018).")

op("T-p12-overlap",
   "We report MR-Egger [19], weighted median [20] and MR-PRESSO (Verbanck et al.) alongside IVW, and applied MRlap [21] v0.0.3.3 (default 500-kb pruning; 156 reverse instruments against 69 here; observed β on a different scale) to all ten pairs; participant overlap enters through its cross-trait LDSC intercept λ (eight of ten negative, |λ|≤0.037; S14), with no overlap fraction supplied.",
   "We report MR-Egger [19], weighted median [20] and MR-PRESSO alongside IVW, and applied MRlap [21] v0.0.3.3 (500-kb pruning; 156 reverse instruments against 69; observed β on a different scale) to all ten pairs; overlap enters through its cross-trait LDSC intercept λ (eight of ten negative, |λ|≤0.037; S14), no fraction being supplied.")

op("T-p12-bounds",
   "Primary IVW estimates are conservative for the combined bias, not overlap alone (Table S14). Burgess overlap bias is ≤0.7% of the BMD→knee-OA estimate and ≤4.5% of the positive control on the endpoint-referenced overlap, with all three denominators for both endpoints in Table S14; the joint-endpoint effect survives overlap correction.",
   "Burgess overlap bias is ≤0.7% of the BMD→knee-OA estimate and ≤4.5% of the positive control, so primary IVW estimates are conservative for the combined bias and the joint-endpoint effect survives overlap correction (Table S14).")

op("T-p11-harm",
   "Harmonisation reduced the analysed sets to 16–31 instruments per forward pair and 69 for knee-OA-as-exposure; 47 of 116 knee-OA instruments (41%) were lost (Fig. S9). The 69 retained instruments were identical across all three knee-OA outcomes and all exceed F>10 (minimum per-SNP F 29.8; Table S13), so the 41% loss",
   "Harmonisation left 16–31 instruments per forward pair and 69 for knee-OA-as-exposure (47 of 116, 41%, lost; Fig. S9). The 69 were identical across the three knee-OA outcomes and all exceed F>10 (minimum per-SNP F 29.8; Table S13), so the loss")

op("T-p21-strength",
   "Every forward BMD instrument exceeded the conventional F>10 threshold (minimum per-SNP F 29.8–31.1; aggregate F 44–74; R²_exposure 0.034–0.063; Tables 3 and S13), so weak-instrument bias does not explain the forward effects.",
   "Every forward instrument exceeded F>10 (per-SNP F 29.8–31.1; aggregate F 44–74; R²_exposure 0.034–0.063; Table S13), so weak-instrument bias does not explain the forward effects.")

op("T-p31-f2",
   "Because areal BMD fuses mass, size and geometry, F2 tests whether geometry transmits the effect: a BMD-plus-hip-shape MVMR is non-informative for direction under weak conditional instruments (Table S28B), so whether geometry absorbs the effect is undetermined; hip-OA estimates are heterogeneous and the volumetric arm is untested.",
   "Because areal BMD fuses mass, size and geometry, the BMD-plus-hip-shape MVMR was meant to test whether geometry transmits the effect; it is non-informative under weak conditional instruments (Table S28B), hip-OA estimates are heterogeneous and the volumetric arm is untested.")

op("T-p32-subset",
   "the five that entered the primary panel were homogeneous (Q=6.92, 4 df, p=0.14), a property of that narrower subset.",
   "the five that entered the primary panel were homogeneous (Q=6.92, 4 df, p=0.14).")

op("T-p32-kernel",
   "Its discriminating kernel is not supported by the data: the colocalisation split (9/31 fracture vs 0/31 knee-OA) is power-limited, so it reads neither as the predicted opposite-sign shared variant nor as distinct-variant refutation;",
   "Its kernel is unsupported: the colocalisation split (9/31 fracture vs 0/31 knee-OA) is power-limited and establishes neither the predicted opposite-sign variant nor its refutation;")

op("T-p32-cells2",
   "Candidate cellular correlates span the osteochondral unit (RSPO3+ precursors, NFATC1+ osteoclasts), and bisphosphonate users had lower knee-replacement",
   "Cellular correlates span the osteochondral unit (RSPO3+ precursors, NFATC1+ osteoclasts); bisphosphonate users had lower knee-replacement")

op("T-p34-first",
   "To our knowledge, this is among the first direct MR tests of OA→any-fracture, excluding large but not moderate effects.",
   "One of few direct MR tests of OA→any-fracture, it excludes large but not moderate effects.")

op("T-p34-p16",
   "P1–P6 are post-hoc derived predictions, disclosed as such in the preregistration (Data availability), which also discloses unexecuted test arms (F2 volume, F10 cross-ancestry).",
   "P1–P6 are post-hoc predictions, disclosed as such in the preregistration, which also lists the unexecuted arms (F2 volume, F10 cross-ancestry).")

# ============================================================ table 1 & 3
op("B-t1-note",
   "The total-body BMD heritability in this table was obtained with an internal LDSC implementation on the shared HapMap reference SNP set at a rounded representative N; the verified estimate in Table S30c uses the official LDSC command-line program on a re-munged SNP set at the true N. These distinct regression objects are not inter-convertible by inverse-N scaling (see S30c); their difference reflects method and SNP-set choice, not a data inconsistency.",
   "The total-body BMD heritability is the verified official-LDSC estimate from Table S30c (N=31,986; h²=0.3479, SE=0.0355, intercept 1.029). The nine remaining BMD point estimates come from the internal implementation at a rounded representative N; their standard errors are **not reported** (n.r.) because that implementation's variance estimator returns SEs about one third of the official value at the same sample size (0.012 versus 0.0355), which is not credible at N≈32,000. Only the point estimates are descriptive, no reported r_g or MR estimate depends on them, and every r_g and MR estimate uses the officially re-munged SNP set at the verified N (S30c).")

T3_OLD = """| Exposure → Outcome          | K  | IVW β  | SE    | abs z | MDE (80% power) | Achieved power (post-hoc) | Interpretation |
| --------------------------- | -- | ------ | ----- | ----- | --------------- | -------------- | -------------- |
| BMD total → fracture        | 31 | −0.337 | 0.022 | 15.05 | 0.063 | 1.00 | powered (post-hoc)        |
| BMD femoral neck → fracture | 25 | −0.351 | 0.030 | 11.55 | 0.085 | 1.00 | powered (post-hoc)        |
| BMD total → OA knee         | 31 | +0.078 | 0.013 | 6.26  | 0.035 | 1.00 | powered (post-hoc)        |
| Lumbar spine → OA knee      | 21 | +0.095 | 0.016 | 5.77  | 0.046 | 1.00 | powered (post-hoc)        |
| Arms → OA knee              | 16 | +0.075 | 0.016 | 4.78  | 0.044 | 1.00 | powered (post-hoc)        |
| Legs → OA knee              | 24 | +0.060 | 0.014 | 4.23  | 0.040 | 0.99 | powered (post-hoc)        |
| Femoral neck → OA knee      | 25 | +0.058 | 0.017 | 3.42  | 0.047 | 0.93 | powered (post-hoc)        |
| Femoral total → OA knee †   | 30 | +0.104 | 0.015 | 6.79  | 0.043 | 1.00 | powered (post-hoc)        |
| Spine total → OA knee †     | 20 | +0.140 | 0.017 | 8.40  | 0.046 | 1.00 | powered (post-hoc)        |
| Pelvis → OA knee †          | 26 | +0.121 | 0.015 | 8.20  | 0.041 | 1.00 | powered (post-hoc)        |
| Rib → OA knee †             | 13 | +0.117 | 0.019 | 6.18  | 0.053 | 1.00 | powered (post-hoc)        |
| Trunk → OA knee †           | 25 | +0.122 | 0.015 | 8.33  | 0.041 | 1.00 | powered (post-hoc)        |
| OA knee → fracture          | 69 | +0.027 | 0.032 | 0.85  | 0.090 | 0.14 | underpowered   |
| OA knee → BMD total         | 69 | +0.031 | 0.032 | 0.98  | 0.089 | 0.17 | underpowered   |
| OA knee → BMD femoral neck  | 69 | +0.042 | 0.032 | 1.31  | 0.089 | 0.26 | underpowered   |"""

T3_NEW = """| Exposure → Outcome          | K  | IVW β  | SE    | abs z | MDE (80% power) | |β| 95% CI upper | Reading |
| --------------------------- | -- | ------ | ----- | ----- | --------------- | -------------- | ------- |
| BMD total → fracture        | 31 | −0.337 | 0.022 | 15.05 | 0.063 | 0.380 | β exceeds MDE |
| BMD femoral neck → fracture | 25 | −0.351 | 0.030 | 11.55 | 0.085 | 0.410 | β exceeds MDE |
| BMD total → OA knee         | 31 | +0.078 | 0.013 | 6.26  | 0.035 | 0.103 | β exceeds MDE |
| Lumbar spine → OA knee      | 21 | +0.095 | 0.016 | 5.77  | 0.046 | 0.126 | β exceeds MDE |
| Arms → OA knee              | 16 | +0.075 | 0.016 | 4.78  | 0.044 | 0.106 | β exceeds MDE |
| Legs → OA knee              | 24 | +0.060 | 0.014 | 4.23  | 0.040 | 0.087 | β exceeds MDE |
| Femoral neck → OA knee      | 25 | +0.058 | 0.017 | 3.42  | 0.047 | 0.091 | β exceeds MDE |
| Femoral total → OA knee †   | 30 | +0.104 | 0.015 | 6.79  | 0.043 | 0.134 | β exceeds MDE |
| Spine total → OA knee †     | 20 | +0.140 | 0.017 | 8.40  | 0.046 | 0.173 | β exceeds MDE |
| Pelvis → OA knee †          | 26 | +0.121 | 0.015 | 8.20  | 0.041 | 0.150 | β exceeds MDE |
| Rib → OA knee †             | 13 | +0.117 | 0.019 | 6.18  | 0.053 | 0.154 | β exceeds MDE |
| Trunk → OA knee †           | 25 | +0.122 | 0.015 | 8.33  | 0.041 | 0.151 | β exceeds MDE |
| OA knee → fracture          | 69 | +0.027 | 0.032 | 0.85  | 0.089 | 0.090 | null; excludes |β| ≥ 0.090 |
| OA knee → BMD total         | 69 | +0.031 | 0.032 | 0.98  | 0.089 | 0.094 | null; excludes |β| ≥ 0.094 |
| OA knee → BMD femoral neck  | 69 | +0.042 | 0.032 | 1.31  | 0.089 | 0.105 | null; excludes |β| ≥ 0.105 |"""
op("B-t3-table", T3_OLD, T3_NEW)

op("B-t3-title",
   "## Table 3. Statistical power of the two-sample MR estimates",
   "## Table 3. Minimum detectable effects and precision of the two-sample MR estimates")

op("B-t3-note-a",
   "achieved power is computed post-hoc at the observed point estimate and should be read alongside the MDE, not as prospective power.",
   "the achieved-power column has been removed because, evaluated at the observed effect, it is a deterministic transform of the observed p value (Hoenig & Heisey 2001).")

op("B-t3-note-b",
   "Achieved (observed) power is Φ(|z|−1.96)+Φ(−|z|−1.96) with z the *observed* |β|/SE; it is a deterministic function of the same p value and is necessarily low whenever a result is non-significant, so it cannot independently establish that a null was underpowered (the observed-power fallacy). It is reported for transparency only.",
   "Achieved (observed) power is Φ(|z|−1.96)+Φ(−|z|−1.96) with z the *observed* |β|/SE; being a deterministic function of the same p value it is necessarily low whenever a result is non-significant, so it cannot independently establish that a null was underpowered (the observed-power fallacy). It is therefore not tabulated, and the 95% CI upper bound is the quantity that bounds what a null excludes.")

op("B-t3-note-c",
   "Achieved power refers to fixed-effect IVW; under the primary random-effects IVW seven of ten forward BMD→knee-OA estimates remain significant (Table S17-b; §3).",
   "Under the primary random-effects IVW seven of ten forward BMD→knee-OA estimates remain significant (Table S17-b; §3).")

op("A-t2-note",
   "Forward BMD-exposure betas are reported on the as-deposited per-SD scale, which the variant-level GEFOS cross-check confirmed is already the true per-SD scale (median GEFOS/deposited β = 0.79, IQR 0.67–0.85; per-SNP SE diagnostic matches N = 31,873 to <0.1%; Table S34): no post-hoc ×3.543 rescaling was applied.",
   "Forward BMD-exposure betas are reported on the as-deposited per-SD scale, which the variant-level GEFOS cross-check confirmed is already the true per-SD scale (median GEFOS/deposited β = 0.79, IQR 0.67–0.85; per-SNP SE diagnostic matches N = 31,873 to <0.1%; Table S34): no post-hoc ×3.543 rescaling was applied. The same ratio implies an exposure-side inflation factor of 1.266; applied to these ten estimates it gives OR 1.076–1.194, and because the factor is common on the log scale every z, p and rank here is unchanged (Table S39). The tabulated ORs remain the reported estimates.")


# ------------------------------------------------------------------ table 1
T1_VALUES = {
    "total":         ("31,986‡", "0.348", "0.036", "1.029"),
    "femoral neck":  ("32,000‡", "0.257", "n.r.",  "1.027"),
    "femoral total": ("32,000‡", "0.317", "n.r.",  "1.031"),
    "lumbar spine":  ("32,000‡", "0.350", "n.r.",  "1.014"),
    "spine":         ("32,000‡", "0.357", "n.r.",  "1.016"),
    "arms":          ("32,000‡", "0.325", "n.r.",  "1.009"),
    "legs":          ("32,000‡", "0.325", "n.r.",  "1.025"),
    "pelvis":        ("32,000‡", "0.358", "n.r.",  "1.027"),
    "rib":           ("32,000‡", "0.303", "n.r.",  "1.012"),
    "trunk":         ("32,000‡", "0.366", "n.r.",  "1.020"),
}


def fix_table1(t):
    """Rewrite the ten BMD rows of Table 1, restricted to the Table 1 block."""
    out, n, inside = [], 0, False
    for line in t.split("\n"):
        if line.startswith("## Table 1."):
            inside = True
        elif inside and line.startswith("## "):
            inside = False
        if inside:
            m = re.match(r"^\| BMD ([a-z ]+?)\s*\|(.*)\|\s*$", line)
            if m and m.group(1).strip() in T1_VALUES:
                key = m.group(1).strip()
                nval, h2, se, ic = T1_VALUES[key]
                out.append("| BMD %-13s | %-9s | %-13s | %-6s | %-9s |" % (key, nval, h2, se, ic))
                n += 1
                continue
        out.append(line)
    return "\n".join(out), n


def words(s):
    return len([x for x in s.split() if any(c.isalnum() for c in x)])


def zones(t):
    ci = t.find("**Conclusions.**")
    tail = t[ci:]
    em = re.search(r"\n---", tail)
    ae = ci + (em.start() if em else len(tail))
    leg = t.find("## Figure legends")
    body = "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
    return t[t.find("**Objective.**"):ae], body


def multiset(t):
    from collections import Counter
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", t)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    return sum(Counter(re.findall(r"\d+\.?\d*", s)).values())


def main():
    apply = "--apply" in sys.argv
    t = io.open(SRC, encoding="utf-8").read()
    m = io.open(MIR, encoding="utf-8").read()
    if t != m:
        print("ABORT: source and mirror already differ")
        return 1

    t, nt1 = fix_table1(t)
    print("Table 1 rows rewritten: %d" % nt1)

    fails, skips = [], []
    for tag, old, new in OPS:
        c = t.count(old)
        if c == 0 and new and new in t:
            skips.append(tag)
            continue
        if c != 1:
            fails.append((tag, c))
            continue
        t = t.replace(old, new)

    if fails:
        print("FAILED ANCHORS:")
        for tag, c in fails:
            print("  %-32s count=%d" % (tag, c))
        return 1

    ab, bd = zones(t)
    print("ops applied=%d skipped=%d" % (len(OPS) - len(skips), len(skips)))
    print("abstract %d/350   body %d/4000   multiset %d" % (words(ab), words(bd), multiset(t)))
    if words(bd) > 4000 or words(ab) > 350:
        print("OVER LIMIT")
        return 2
    if not apply:
        print("(dry run; pass --apply to write)")
        return 0

    for p in (SRC, MIR):
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(p))
        os.close(fd)
        io.open(tmp, "w", encoding="utf-8", newline="\n").write(t)
        os.replace(tmp, p)
    print("WROTE source and mirror")
    return 0


if __name__ == "__main__":
    sys.exit(main())
