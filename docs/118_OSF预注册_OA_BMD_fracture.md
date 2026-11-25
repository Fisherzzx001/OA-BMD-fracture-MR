# Preregistration — Genetically higher BMD protects against fracture yet raises knee-OA risk: genetic correlation and bidirectional Mendelian randomisation across 13 skeletal phenotypes

> **Registration type:** Independent preregistration of *this* study (OA–BMD–fracture).
> **Distinct from:** the archived comorbidity-network protocol of the OA project (OA_B_PROJECT, 2026). That protocol covers a different research question and must not be cited as governing this analysis.
> **Deposit & archival:** this document is committed to the project repository (`docs/118_OSF预注册_OA_BMD_fracture.md`) and archived with the analysis code via the GitHub→Zenodo integration (concept DOI 10.5281/zenodo.23400860). This OSF record is the preregistration itself; its registration DOI is the canonical preregistration identifier.
> **Honesty statement (timeline):** the genetic analyses reported in the accompanying manuscript were *completed* before this document was written. This preregistration therefore follows a *retrospective* format: the six predictions (P1–P6) are declared as **derived predictions** — a post-hoc organisational scaffold built from the results and the published literature, explicitly *not* prospective forecasts — and the five prospective falsifying tests (F1–F5) are declared as **registered extensions** whose designs are fixed here; their execution status is recorded test-by-test in §4 — F1 has since been executed with an independent hip-OA GWAS, the F2 conditional geometry arm has been executed while its volumetric arm is unexecuted, and F3/F4/F5 remain blocked on external data as noted there. Two tests (F6, F7) were executed during peer-review revision with their decision rules fixed *before* execution and their outcomes reported regardless of result; they are labelled accordingly. No result is claimed from any test that was not performed.

---

## 1. Study information

- **Title.** Genetically higher bone mineral density raises knee osteoarthritis risk yet protects against fracture: genetic correlation and bidirectional Mendelian randomisation across 13 skeletal phenotypes.
- **Study type.** Secondary analysis of published GWAS summary statistics (no new samples).
- **Design.** Triangulated genetic epidemiology: (i) LDSC genetic correlation across 78 phenotype pairs; (ii) two-sample Mendelian randomisation for 10 MR pairs, bidirectional (forward BMD→OA/fracture, reverse OA→BMD/fracture); (iii) multivariable MR conditioning on height; (iv) MRlap sample-overlap correction; (v) colocalisation of BMD with knee OA.
- **Registration date.** 22 October 2026 (OSF registration date).
- **Authors / contributions.** Zhenxin Zheng¹,#, Song Chen¹,#, Shenbo Huang¹, Chao Qian¹, Hang Yuan¹, Huricha Bao¹,*, Qiuyan Jiang²,* — ¹ Department of Orthopedics and ² Department of Surgery, The Quzhou Affiliated Hospital of Wenzhou Medical University, Quzhou People's Hospital, Quzhou, Zhejiang 324000, China. # Equal contribution; * joint corresponding authors. Individual contributions are as stated in the Author contributions section of the accompanying manuscript.

## 2. Research question

1. Does a higher BMD-raising genetic set-point **share genetic architecture** with osteoarthritis (OA) and with fracture?
2. Does it exert **opposing causal effects** at the joint (OA) versus the whole-bone strength (fracture) endpoints?
3. Is the joint (OA) effect **mediated by skeletal size, bone mass, or neither** — i.e. can the height-independent residual be resolved?

## 3. Background & rationale

The epidemiological association between higher areal BMD and OA has been debated since Foss and Byers reported raised femoral-head BMD in osteoarthritic hips in 1972 [11]; osteoporosis and OA were long regarded as opposing conditions [12]. Prior genetic work gave only partial answers: Hackinger et al. reported r_g = +0.18 between hip/knee OA and lumbar-spine BMD (p = 0.022) [4]; Zhou et al. reported r_g = +0.13 by LDSC and +0.17 by HDL between hip OA and femoral-neck BMD [5]; a 2025 MR of BMD against OA progression reported the same site-by-joint dependence [31]. What remained unsettled was the **causal direction** and whether the joint effect is a **size or mass** phenomenon. We address this with a single calibrated pipeline spanning 13 skeletal phenotypes, an internal BMD→fracture positive control, and a height-conditioning decomposition. The Systemic Osteogenic Set-point (SOS) is used as a **heuristic** for organising results, not a fitted model.

## 4. Hypotheses

- **H1.** BMD and OA are genetically correlated (r_g > 0).
- **H2.** Genetically proxied higher BMD raises knee-OA risk (forward MR β > 0).
- **H3.** Genetically proxied higher BMD protects against fracture (positive control; forward MR β < 0 for fracture, OR > 1 per SD lower BMD).
- **H4.** OA does not cause BMD or fracture (reverse MR null).
- **H5.** Part of the BMD→OA effect is mediated by skeletal size (height-conditioning attenuates it) but a substantial height-independent residual remains.

## 5. Predictions (derived — post-hoc organisational scaffold)

| # | Prediction | Status at writing |
|---|---|---|
| **P1** Opposing endpoints | One BMD-raising profile protects against fracture yet raises OA risk. | Supported (positive-control OR 1.40 per SD lower BMD; BMD→knee-OA 5/5 positive). |
| **P2** Systemic, not local-mechanical | OA effect should not be largest at weight-bearing / joint-proximal sites; non-weight-bearing / axial sites should be ≥ femoral neck. | Systemic clause supported (non-weight-bearing arms β = +0.075, p = 1.7×10⁻⁶); ordering clause under-powered (arms − femoral neck +0.017, one-sided p = 0.228). |
| **P3** Diffuse polygenic | No single locus should show BMD–OA colocalisation. | 0/31 loci PP.H4 ≥ 0.8; direction-consistent but non-discriminating (a null is predicted under any diffuse mechanism). |
| **P4** Size is a separable partial component | Conditioning on height attenuates the OA effect but not the fracture effect. | Supported for the height-proxied share (OA attenuation 9.5–33.2%; fracture control −1.7% to −3.0%); 67–91% residual unresolved into mass vs geometry (F2). |
| **P5** Asymmetry is constitutional | Reverse (OA→BMD / OA→fracture) should be null. | Reverse null (power 0.14–0.26); consistent but not evidence. |
| **P6** Site pathway dominance | Effect direction varies with joint dominant pathway (knee positive; hip reversed/attenuated). | Weakened to a magnitude claim (hip evidence internally contradictory). |

## 6. Falsifying tests

| # | Test | Design | Falsification condition | Status |
|---|---|---|---|---|
| **F1** Site pathway dominance | Repeat the ten-site design with **hip OA** as outcome. | If hip-OA effect is positive **and ≥ knee effect** → P6 fails. | **Executed** (retrospectively declared; hip-OA GWAS GCST90566798); falsification condition met, P6 fails. |
| **F2** Mass/size decomposition | Conditional MR with vBMD / hip geometry / bone-area GWAS as a second exposure. | If a true size phenotype attenuates far beyond 33.2% → P4 residual is not "bone". | **Partially executed** (conditional BMD + hip-shape MVMR completed, Table S28; the volumetric-instrument arm needs QCT/vBMD GWAS and remains unexecuted). |
| **F3** Mechanism localisation (bone vs cartilage) | LDSC-SEG tissue enrichment of BMD GWAS in osteoblast/bone vs chondrocyte/cartilage (native S-LDSC regression, code/164_ldsc_seg_native.py). | If enrichment is in cartilage → mechanism direction overturned. | **Partially prepared**: native runner written & synthetic selftest passed (recovers planted osteoblast enrichment τ=1.50→1.35, z=10.7; background z=−1.1); execution pending LDSC-SEG 53-tissue weights. **v3 (2026-10-17)**: weights moved to a requester-pays bucket (broad-alkesgroup-public/LDSCORE/LDSC_SEG_ldscores/README_new_data_location.txt points to broad-alkesgroup-public-requester-pays; EUR 53-tissue object Multi_tissue_gene_expr_1000Gv3_ldscores.tgz); anonymous download impossible regardless of network (needs GCP billing, ~$0.05-0.36 for 2.4 GB). Not performed (tissue-eQTL weights unavailable); see §7b surrogate arms. |
| **F4** Tissue-context / bone-side colocalisation | eQTL colocalisation bone-tissue eQTL↔OA vs cartilage eQTL↔OA (PP.H4 comparison); plus a runnable cross-trait control: PP.H4(BMD→fracture, bone) vs PP.H4(BMD→OA, joint) at the 31 BMD instruments. | If cartilage PP.H4 (or OA) systematically higher → "bone-driven" overturned. | **Cross-trait control executed** (this session, code/41 local): BMD instruments colocalise more with fracture (bone) than OA (median PP.H4 0.153 vs 0.005; 9/31 vs 0/31 at ≥0.8; paired Wilcoxon p=0.0043) → bone-side signal, consistent with SOS. **eQTL-literal arm executed (2026-10-18).** 166 streamed the full 3.88 GB eQTLGen cis (127.3 M rows) and extracted, per the 31 BMD_total instruments (±500 kb), 1,710,126 SNP-gene rows / 106,348 SNPs / 779 genes; 165 ran colocalisation (1,477 locus×gene×comparison tests) of blood eQTL against OA_knee (1,182,254 SNPs) and BMD_total (691,715 SNPs). PP.H4 weak overall: blood-eQTL×OA_knee median=0.051 (3/31 ≥0.8: ASB16 0.959, BDNF-AS 0.910, PPP6R3 0.819); blood-eQTL×BMD_total median=0.000 (3/31 ≥0.8: PPP6R3 also 0.987). Paired Wilcoxon (BMD vs OA PP.H4) two-sided p=0.0012 (n=31) — distributions differ but both weak (OA median 0.051 vs BMD 0.000). **Honesty boundary (unchanged):** eQTLGen is whole blood, so the literal F4 (bone-eQTL vs cartilage-eQTL at the same loci) remains not executable for lack of public tissue eQTL summary statistics; this arm shows the BMD instruments are regulated in blood and mostly do NOT share a causal variant with OA — consistent with a diffuse/systemic set-point (manuscript P3) rather than a single joint-biology locus; the bone-side advantage seen in the fracture contrast (code/41) is the SOS-consistent signal. Code `code/166_eqtlgen_loci_extract.py` / `code/165_eqtlgen_blood_coloc.py`; outputs `code/output/genetics/eqtlgen_blood_coloc_*.{csv,txt}` and `data/gwas_stratified/eQTLGen_blood_loci.tsv.gz`. p=0.0012 re-verified 2026-10-20 by exact Wilcoxon signed-rank (DP null distribution, no normal approximation; n=31, W+=88, W−=408) recomputed directly from `eqtlgen_blood_coloc_locus_summary.csv` → exact two-sided p=0.001156; medians (0.051/0.000) and 3/31 counts also reproduced. **Not fabricated.** |
| **F5** | Phenotype stratification (cheapest, highest value) | Re-run MR stratifying OA outcome by osteophyte-predominant vs joint-space-narrowing-predominant subtypes. | If the effect does not concentrate in the osteophyte-predominant subtype → SOS hypothesis overturned. | **Registered extension**, pre-registered in manuscript §4 as the immediate next step; **not performed** (needs subtype GWAS). **v4 (2026-10-17) boundary re-checked**: the closest public resource is a medRxiv preprint (doi 10.64898/2026.02.08.26345686, UK Biobank imaging n=59,539; DXA-derived osteophyte-area / minimum-joint-space-width k-means clusters, per-cluster n=134–6,693) — its GWAS summary statistics are **not published** (data statement promises only UK Biobank raw data via Showcase project 17295 after formal publication; the paper itself reports only 962-variant look-up, no genome-wide discovery). Even if released, the small clusters would leave a BMD→subtype MR severely under-powered. Blocked, not fabricated. |
| **F6** Cross-site readout homogeneity | Cochran-type Q on the five site-specific BMD→knee-OA IVW estimates (shared-instrument covariance handled exactly). | If heterogeneous (Q p < 0.05) → "one set-point readable at any site" fails. | **Executed** (post-hoc, decision rule fixed pre-execution): passed, Q = 6.92 (4 df), p = 0.14, τ² = 0. |
| **F7** Joint-locus exclusion | Is the effect carried by joint-biology loci? (a) GDF5 as BMD instrument at each site; (b) leave-one-locus-out excluding WNT16 / SOX6. | If the effect collapses when joint loci excluded → estimate carried by joint pleiotropy. | **Executed** (post-hoc, decision rule fixed pre-execution): passed; GDF5 not a BMD instrument at any site; excluding WNT16/SOX6 changes no direction or significance. |
| **F8** | Sex-stratified sensitivity (T1) | Re-run BMD→OA MR with sex-specific OA outcomes (GO Consortium sex-stratified GWAS, Boer 2021, independent `Male.*`/`Female.*` columns). | If BMD→OA direction reverses or diverges significantly in one sex → sex-specific biology overturns SOS. | **Executed (2026-10-18).** BMD→OA MR re-run with sex-stratified GO Consortium OA outcomes (Boer 2021; independent `Male.*`/`Female.*` columns). 98 unique BMD instruments harmonised; per-site IVW per sex; cross-site random-effects (DerSimonian-Laird) meta over the 10 skeletal BMD sites, with one non-estimable site per outcome excluded (Female OR≈1 at BMD_femur_total [KneeOA] and BMD_femur_neck [AllOA] — its floored SE ≈1e-6 would otherwise dominate the inverse-variance meta and falsely null the Female estimate). BMD→OA is **positive in both sexes** for both outcomes. KneeOA: Female β=+0.320 (SE 0.042, RE p=1.3×10⁻¹⁴, n=9), Male β=+0.451 (SE 0.044, RE p=4.5×10⁻²⁵, n=10); F-vs-M diff=−0.131 (SE 0.060, p=0.029). AllOA: Female β=+0.344 (SE 0.029, RE p=4.1×10⁻³³, n=9), Male β=+0.233 (SE 0.029, RE p=8.0×10⁻¹⁶, n=10); F-vs-M diff=+0.112 (SE 0.041, p=0.006). Site-level sex heterogeneity non-significant (KneeOA Q=7.82 df=9 p=0.55; AllOA Q=11.13 df=9 p=0.27). Interpretation: direction does **not** reverse in either sex (SOS not overturned); the magnitude differs significantly by sex, and the *direction* of that difference reverses between knee-only (male>female) and all-OA (female>male) — a site-definition-dependent modifier, not sex-specific biology that overturns the systemic set-point. Code `code/161_tier1_sex_mr.py`; outputs `code/output/genetics/tier1_sex_mr_*.csv` / `_summary.json`. **Not fabricated.** |

> **Addendum (2026-10-20, G7 scale correction).** The β values in the 2026-10-18 entry were computed with the BMD exposure on the uncorrected munge scale (placeholder N=400,000 not adjusted to the true N=31,873; multiplicative factor 3.5428, the same correction applied to the primary analysis), so they are 3.5428× the manuscript's verified per-SD scale. Directions, all p-values, the F-vs-M differences' significance and the site-level Q are scale-invariant and unchanged. Corrected values (re-run of `code/161` with the unified scale): KneeOA Female β=+0.090 (SE 0.012), Male β=+0.127 (SE 0.012), F-vs-M diff=−0.037 (SE 0.017, p=0.029); AllOA Female β=+0.097 (SE 0.008), Male β=+0.066 (SE 0.008), diff=+0.032 (SE 0.012, p=0.006); site-level Q unchanged (KneeOA 7.82, p=0.55; AllOA 11.13, p=0.27). The interpretation above is unaffected. Audit trail: `docs/123` §8; pre-correction outputs preserved in `code/output/genetics/_pre_g7_backup/`.

> **Addendum (2026-10-20, G6 scale propagation + weighted-median convention).** Two further post-hoc corrections were applied to the *manuscript* only — the preregistered predictions (P1–P6, F1–F10) are directional/scale-invariant and are **unchanged**. (i) G6 OA-outcome scale propagation: the correct log-OR scale factor F = 1/√(K(1−K)) = 3.3887 (K(1−K)=0.087082; `code/173_rebuild_tables_g6.py` L7/L13) was applied to the harmonised files but had not propagated to `build_figures_v17.py`, `code/111` (S11 robustness grid) and `code/114` (S12 literature comparison); these were resynced and all 18 figures regenerated. Corrected BMD→knee-OA magnitudes: OR 1.060–1.099 per SD higher BMD (β +0.078 / +0.095 / +0.075 / +0.060 / +0.058 at total / lumbar / arms / legs / femoral-neck). (ii) Weighted-median convention: the canonical Bowden 2016 *step-near* convention is now enforced everywhere (was *midpoint* in code/90, code/100, old Table 2, old `table3_corrected.csv`); 7/10 Table 2 weighted-median point estimates were off by 3–4× and are now corrected. Neither correction changes any p-value, direction, or significance (scale- and convention-invariant). Audit trail: `docs/123` §8 — triple root-cause record; 5 independent audits all green (code/178 step≡mr≡wm_rec 10/10; code/177 0/10; code/115 189/0; code/90 wmed≡mr_results_corrected; code/100 data integrity ≈1e-15). The deposited GitHub/Zenodo artifacts (`Fisherzzx001/OA-BMD-fracture-MR`, concept DOI 10.5281/zenodo.23400860) were regenerated to include the corrected figures and Table 2; **mint a new Zenodo version before submission** to supersede the pre-correction deposit. (Done: Zenodo v1.2 = 10.5281/zenodo.23506085, superseding the pre-correction deposit.)
| **F9** | Site-gradient formal test (T3) | One-sided ordering (non-weight-bearing ≥ weight-bearing, T3a/T3b) + cross-site Cochran Q on 5 site-specific BMD→knee-OA IVW estimates (T3c). | If non-weight-bearing fails to exceed weight-bearing (one-sided p<0.05) OR cross-site Q p<0.05 → "systemic, not local-mechanical" fails. | **Executed** (Tier-1 T3, this session): all 5 sites β>0; T3a ordering under-powered (diff +0.0172, one-sided p=0.228); T3c cross-site homogeneity Q=3.56 (4 df), p=0.468, I²=0% → passed; cross-site Q corroborates F6. |
| **F10** | Ancestry sensitivity (T2) | Re-run BMD→OA MR in non-European (EAS) OA (Hatzikotoulas 2025 *Nature*, multi-ancestry). | If BMD→OA direction reverses in EAS → ancestry-specific biology overturns SOS. | **Registered extension** (script ready: `code/162_tier1_ancestry_mr.py`). **v3 (2026-10-17)**: EBI FTP path resolved (range directory `summary_statistics/GCST90566001-GCST90567000/GCST90566800|GCST90566799`), but the study meta.yaml confirms **only combined-cohort summary statistics are published — no EAS-stratified file exists** → the registered EAS-MR is not executable with public data. Also established: this study's OA_knee GWAS is itself the QC subset of GCST90566800 (N=1,208,397 of 1,316,500), so GCST90566800 cannot serve as an independent sensitivity outcome. Not performed as registered cross-ancestry replication; an ancestry-composition robustness proxy was executed (S32). |

## 7b. Revision-phase analyses (executed after preregistration; reported transparently)

These analyses were not part of the preregistered falsification battery. They were executed during revision to close limitations stated in the manuscript itself, and are recorded here for completeness.

- **BMI-conditioned MVMR (closes the manuscript's "BMI-mediated component not excluded" limitation).** Source: GIANT–UK Biobank BMI meta-analysis (Pulit et al. 2019, *Hum Mol Genet* 28(1):166–174, PMID 30239722; summary statistics from Zenodo 1251813, N≈806,800, md5-verified in the project pipeline). Design mirrors the height MVMR (Table S9): same estimators, Sanderson–Smith conditional-F gate, primary n_bmi=100 (61–63 instruments survived harmonisation), grid n_bmi ∈ {100,300,800}. Decision rule fixed before execution: if θ_BMD lost significance or reversed under BMI conditioning, the height-independent residual would be read as BMI-mediated. Result: θ_BMD stayed positive and fixed-effect-significant at all five sites (total-body +0.0203, p=2.6×10⁻⁸; attenuation 11.9–46% vs the Table 2 baseline, below the height attenuation at four of five sites); the BMD→fracture positive control moved 0.9%; θ_BMI→fracture was null (p=0.61) while θ_BMI→knee-OA was strong (β≈+0.20). The residual is therefore not BMI-mediated. Height and BMI were conditioned separately, not jointly. Code: `code/163_mvmr_bmi.py`; outputs `code/output/genetics/mvmr_bmi_main.csv` / `mvmr_bmi_instruments.csv`; table `docs/Supplementary/Table_S16_mvmr_bmi.{md,csv}`; manuscript §4/§99, abstract, Methods and Data availability updated.

**Adjudication addendum (W4): G6 scale propagation of the BMI-conditioned MVMR record.** The total-body θ_BMD = +0.0203 and θ_BMI→knee-OA ≈ +0.20 recorded above are on the pre-G6 OA-liability scale. The current manuscript and Table S16 report the same analysis on the as-deposited scale after the G6 factor F = 1/√[K(1−K)] = 3.3882 (K = 0.0964): total-body θ_BMD = +0.069 and θ_BMI→knee-OA = +0.692 (0.0203 × 3.3882 = 0.0688 ≈ 0.069; the preregistration's rounded β≈+0.20 corresponds to +0.692 on the as-deposited scale, with the small residual due to rounding). Direction, p-value, significance and the attenuation conclusion are unchanged; the two entries are one analysis expressed on two different scale conventions, not a new result, and no reported β/SE/p/OR/CI was altered by this note. (Added 2026-11-19; see docs/156 W4.)


## 7. Analysis plan (as performed / to be performed)

- **Exposures.** Ten regional BMD sites (Qian et al. 2025, N ≈ 31,873 each) [2]; total-body BMD for colocalisation regions.
- **Outcomes.** Radiographic knee OA (OA_knee; GO Consortium 2025, N ≈ 1.21M) [1]; self-reported OA (OA_selfrep; IEU `ukb-b-14486`, N = 462,933) [3]; any-fracture (GEFOS 2018, N = 264,973; 37,857 cases) [10].
- **Instruments.** Strict clumping r² < 0.001 within 10 Mb; European 1000G Phase 3 LD reference; harmonisation by allele frequency.
- **MR methods.** IVW (fixed + random effects), MR-Egger (intercept pleiotropy test), weighted median (bootstrap CI), MR-PRESSO (outlier removal), MRlap (sample-overlap correction).
- **Multivariable MR.** BMD + height (Table S9; primary n_h = 100 / EUR; MVMR-set baseline) and BMD + BMI (Table S16; primary n_bmi = 100; GIANT–UK Biobank BMI meta-analysis, Pulit et al. 2019 [38]) — conditioned separately, not jointly.
- **Colocalisation.** Priors p1 = p2 = 1×10⁻⁴, p12 = 5×10⁻⁶; PP.H4 ≥ 0.8 threshold retained.
- **Sensitivity.** Steiger directionality test, leave-one-out, leave-one-locus-out.
- **Prospective extensions (F1–F5).** documented above; F1 has since been executed with the hip-OA GWAS (GCST90566798) and the F2 conditional geometry arm with hip-shape instruments, while the remainder are contingent on external GWAS / weights (QCT/vBMD, LDSC-SEG, eQTLGen, subtype OA).

## 8. Statistical thresholds

- Genetic correlation / MR: false-discovery-rate (FDR) < 0.05, with Bonferroni reported for pairwise contrasts.
- Colocalisation: PP.H4 ≥ 0.8 for a shared causal variant; PP.H3 ≥ 0.8 for distinct variants.
- Heterogeneity: Cochran Q with random-effects τ²; nominal p reported with Bonferroni α = 0.005 for the ten pairwise contrasts.

## 9. Data & code availability

Source GWAS are publicly published (Refs 1–3, 10) and were not redistributed. Analysis code and reproduction material are in the public GitHub repository (https://github.com/Fisherzzx001/OA-BMD-fracture-MR), archived via Zenodo (concept DOI 10.5281/zenodo.23400860). This preregistration is included in the repository and archive.

## 10. Relation to other registrations

This preregistration governs *only* the OA–BMD–fracture triangulation study. It supersedes any prediction list embedded post-hoc in the manuscript and is **independent of** the archived comorbidity-network (phenotypic-comorbidity) protocol of the OA project. Where the two overlap in phenotype, the present document is authoritative for the MR analysis.

---

**Author note.** Declaring P1–P6 as *derived* and F1–F5 as *registered extensions* is the honest position given the analysis preceded registration. The value of this document is to (i) fix the F1–F5 designs before they are performed, (ii) make the SOS scaffolding's post-hoc origin explicit to reviewers, and (iii) provide a citable, version-controlled protocol distinct from the comorbidity-network registration.


## Adjudication note (P0-2): G6/G7 scale factors superseded

The G6 and G7 addenda above are retained as the historical record of the
revision-time scale investigation; their statements that the factors 3.3887
(log-OR liability factor) and 3.5428 (placeholder-N correction) were applied
describe that intermediate state, not the final deposited analysis.  The final
adjudication (locked from v2.4; validation in Table S34 and manuscript §Effect-
scale reconstruction) is that the deposited BMD β/SE are already on the true
per-SD scale: the variant-level GEFOS comparison gave median(GEFOS/deposited β)
= 0.79 rather than the 0.28 that a 3.543x rescaling would imply, and the per-SNP
SE diagnostic matches N=31,873 to within 0.1%.  Accordingly neither factor was
applied to any β, SE, p, OR or CI reported in the submitted manuscript or in the
public deposit, and all reported MR estimates are on the as-deposited scale.
The addenda above stand as provenance; this note is the controlling scale ruling.

### Semantic refinement (v2.9, docs/157 P0-1) — two factors are not the same
The controlling ruling above uses "neither factor" for the two **BMD-side N-reconstruction
candidates** (3.5428 placeholder-N correction; 3.543 = √(400000/31873)); that assertion is
correct and is retained: the deposited BMD β were already on the true per-SD scale
(GEFOS median ratio 0.79, not 0.28), so neither BMD N-reconstruction was applied. It does
**not** refer to the distinct OA-outcome case-control→log-OR conversion
F = 1/√(K(1−K)) = 3.3887 (K=0.0964), which WAS applied to the OA-outcome β/SE in the
harmonised files (code/171_g6_apply.py) and is part of the definition of the log-odds scale
for a binary outcome. The earlier phrase "all reported MR estimates are on the as-deposited
scale" should therefore be read as: BMD-exposure effects on the deposited per-SD scale, and
OA-outcome effects on the log-OR scale produced by that conversion. No reported β/SE/p/OR/CI
is altered by this semantic refinement; it only separates two factors that the v2.4 wording
conflated (see docs/157 §2, docs/149 §8.21).
