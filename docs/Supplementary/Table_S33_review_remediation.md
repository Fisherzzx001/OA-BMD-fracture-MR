# Supplementary Table S33. Overlap, ancestry and instrument-attrition sensitivity analyses

Companion numeric record for the overlap-denominator, ancestry-sensitivity, bootstrap-uncertainty and instrument-attrition analyses. All values are
derived from first-party artefacts; no reported beta, SE, p-value or odds
ratio is altered.

## Part A — Burgess overlap-bias denominators (BMD↔fracture)

22,330 UKB participants are shared (GEFOS fracture; 1,832 cases + 20,498 controls).
BMD=31,873 (100% UKB); fracture=264,973; r_g(BMD_total,fracture)=−0.4868,
r_g(BMD_femur_neck,fracture)=−0.5086. Bias ≈ overlap fraction × |r_g|.

| Overlap denominator | Fraction | Bias, total-body | Bias, femoral-neck |
| --- | ---: | ---: | ---: |
| 8.4% of fracture sample | 0.084 | 4.10% | 4.29% |
| Geometric mean √(0.701×0.084) | 0.243 | 11.83% | 12.36% |
| 70% of BMD sample (exposure-referenced) | 0.701 | 34.10% | 35.64% |

**Denominator convention.** The "~12%" figure is the geometric-mean-overlap
figure (24.3% × |r_g|). Literal
70%-of-BMD × |r_g| is ~34–36%. Burgess's exact formula (olsbias × overlap.prop ×
1/F) carries a 1/F attenuation that the overlap × r_g shortcut omits, so all
three entries are conservative ceilings and even 34–36% is a worst-case bound.

## Part A2 — SE floor criterion for the MRlap difference test

The observed-versus-corrected difference test uses the variance-ratio floor p_floor = 2[1 − Φ(|Δ| / |SE_c − SE_o|)], from Var(Δ)=SE_c²+SE_o²−2ρ·SE_c·SE_o with ρ≤1 (deposit `code/output/mrlap_p_floor_audit.json`). Three pairs fall below this floor (p_reported < p_floor) and are excluded, leaving 6/10 nominal rather than 9/10 raw. The floor is a mathematical bound on the reported p-value, not a power calculation.

## Part B — MRlap-corrected positive control vs GEFOS

MRlap re-clumps to 48 (total-body) / 34 (femoral-neck) instruments on its own
exposure scale, so its raw corrected β is NOT the Table-2 OR. We transfer its
scale-free relative displacement corrected/observed onto the Table-2 IVW β
(assumes the relative overlap/weak-instrument displacement is approximately
instrument-set invariant) — a sensitivity, not a substitute point estimate.

| Control | MRlap observed→corrected | Relative shift | Table-2 IVW OR | Transferred OR | Gap to GEFOS 1.55, log-odds |
| --- | --- | ---: | ---: | ---: | ---: |
| BMD total→fracture | −0.1222→−0.1409 | +15.3% | 1.401 | 1.475 | 23.1% → 11.4% |
| BMD femoral neck→fracture | −0.1032→−0.1232 | +19.4% | 1.420 | 1.521 | 19.9% → 4.4% |

Under ~70% sharing of the BMD sample the BMD→fracture control is not a strictly
two-sample comparison. MRlap moves the control toward GEFOS, so residual
shortfall is not inflated by overlap; the reported primary OR remains 1.40/1.42.

## Part C — Ancestry mismatch: EUR-only replication

A EUR-only subset of the *same* multi-ancestry knee-OA GWAS (GCST90566800) is not
publicly reconstructible: the file has per-SNP NCASES/NCONTROLS heterogeneity and
no per-SNP ancestry label. We therefore use an independent EUR-only knee-OA GWAS
(FinnGen; same 1000G Phase-3 EUR LD reference) as a within-ancestry directional consistency check (not a replication), and
report the GO↔FinnGen knee-OA r_g to show definition/ancestry heterogeneity.

| BMD site | GO multi-ancestry r_g | FinnGen EUR-only r_g | Sign agrees |
| --- | ---: | ---: | :---: |
| Arms | +0.163 | +0.073 | yes |
| Femoral neck | +0.173 | +0.051 | yes |
| Femur total | +0.153 | +0.069 | yes |
| Lumbar spine | +0.143 | +0.027 | yes |
| Legs | +0.188 | +0.069 | yes |
| Total body | +0.154 | +0.054 | yes |

GO vs FinnGen knee-OA r_g=+0.137 (SE 0.016; intercept 0.258), far below 1, so
the two knee-OA definitions are genetically heterogeneous and magnitude gaps
cannot be attributed to ancestry alone. All five MR-entered BMD sites retain a
positive r_g in the EUR-only data, so ancestry mismatch is unlikely to have
created the *sign* of the BMD–OA correlation; it may still affect magnitude, so
the stratification limitation stands. Liability h² sensitivity: OA_knee
h²_liab=0.106 at K=0.096 (GWAS case-fraction) vs 0.094 at K=0.12 (population
prevalence).

## Part D — Reverse-MR instrument-set attrition and Egger flip

OA_knee→BMD_total: the pre-reconstruction fit (placeholder N=400,000 scale,
before the knee-OA log-odds rescaling) used 79 harmonised instruments with a
nominally significant MR-Egger intercept (p=0.0392); after reconstruction
(×1/√[K(1−K)]=3.389) and re-harmonisation the delivered authoritative table
(`mr_results_corrected.csv`) uses 69 instruments with a null intercept (p=0.376).
The 116→69 knee-OA attrition is reported in Fig. S9; the additional 79→69
contraction belongs to the earlier uncorrected-scale pipeline and is not part
of the reported analysis. The 69-instrument
corrected set is therefore the reported analysis, and the intercept flip shows
the directional-pleiotropy diagnosis is instrument-set sensitive: we do not read
the reverse MR as evidence either for or against direction. Raw-scale values
from the earlier pipeline are not used in any reported estimate.

## Multiplicity families are analysis-defined
Family 1 (78 r_g pairs) and family 2 (ten prespecified MR pairs, Bonferroni
alpha=0.005) are analysis-defined correction families. The independent
preregistration, deposited retrospectively, fixes FDR/Bonferroni thresholds
that document the analysis convention rather than prospective registration;
it also declares P1–P6 as derived post-hoc predictions and F1–F10 as registered
tests within that retrospective framework. Colocalisation, PRESSO distortion
tests and MVMR grids are sensitivity diagnostics, not confirmatory family members. In the MRlap overlap sensitivity (a different, pruned instrument set) two reverse MR pairs are nominally significant (observed-effect p≈0.013 and p≈0.010; bias-corrected p≈0.011 and p≈0.009); both are above the prespecified pairwise Bonferroni threshold and are reported as nominal, not confirmed, reverse signals. No reported beta/SE/p/OR/CI is changed.

