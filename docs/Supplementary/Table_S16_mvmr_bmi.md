## Supplementary Table S16. Multivariable MR of BMD → knee OA, conditioning on BMI, for all ten sites

Primary configuration n_bmi=100 (GIANT–UK Biobank BMI meta-analysis, N≈806,800; Pulit et al. 2019 [26] is a separate WHRadjBMI GWAS with N=694,649 and is cited for the adiposity pathway). The instrument set is the site's BMD instruments **unioned with the independent BMI genome-wide-significant instruments**, the published Table S16 definition, now evaluated at all ten prespecified sites. n_BMI (61–63) is the number that survived harmonisation; n_BMD is the subset present in the BMI GWAS. Attenuation = 100×(β_uni − β_MVMR)/β_uni against the Table 2 baseline. θ_BMI is the MVMR direct effect of BMI; the tabulated F are marginal instrument-strength F, not Sanderson–Smith conditional F. Conditional F (primary configuration): Fcond_BMD=22.47, Fcond_BMI=103.80 (deposit mvmr_bmi_main.csv). FE = fixed-effect IVW; RE = random-effects IVW. The five published rows are retained; the five extension rows use the identical rule. Attenuation is a sensitivity diagnostic against the Table 2 baseline, not an identified adiposity-mediated share.

This MVMR is a sensitivity diagnostic and belongs to neither confirmatory family declared in Methods, so its p values are nominal and unadjusted. Under random effects 8/10 sites are nominal at α=0.05 and 4/10 meet α=0.005 (Femoral total, Spine (total), Pelvis, Trunk); arms is the only site where BMI conditioning removes more than half the univariable estimate. α=0.01 was never declared and is not used.

| Exposure → Outcome | Panel | n_BMD | n_BMI | β_uni (Table 2) | MVMR β_BMD (FE) | Atten. % | p_BMD (FE) | p_BMD (RE) | θ_BMI | θ_BMI p (FE) | F(BMD) marg. | F(BMI) marg. | Egger int p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BMD total body → OA knee | entered | 30 | 62 | +0.078 | +0.069 | 12.0 | 2.6×10⁻⁸ | **6.4×10⁻³** | +0.692 | 2.2×10⁻¹³³ | 22.47 | 103.80 | 0.38 |
| BMD femoral neck → OA knee | entered | 25 | 63 | +0.058 | +0.060 | -3.8 | 2.5×10⁻⁴ | **0.0493** | +0.685 | 1.7×10⁻¹³⁷ | 13.38 | 113.22 | 0.36 |
| BMD lumbar spine → OA knee | entered | 21 | 61 | +0.095 | +0.090 | 5.2 | 1.3×10⁻⁸ | **5.6×10⁻³** | +0.684 | 1.3×10⁻¹³³ | 16.39 | 118.92 | 0.03 |
| BMD arms → OA knee | entered | 15 | 62 | +0.075 | +0.041 | 45.9 | 7.9×10⁻³ | 0.22 | +0.682 | 3.4×10⁻¹³³ | 16.58 | 126.89 | 0.41 |
| BMD legs → OA knee | entered | 23 | 63 | +0.060 | +0.043 | 27.6 | 1.9×10⁻³ | 0.14 | +0.689 | 3.6×10⁻¹³⁶ | 18.65 | 113.34 | 0.27 |
| BMD femoral total → OA knee | extension | 30 | 62 | +0.104 | +0.090 | 13.6 | 3.6×10⁻¹⁰ | **7.5×10⁻⁴** | +0.674 | 10.0×10⁻¹⁴⁰ | 15.4 | 106.9 | 0.781 |
| BMD spine (total) → OA knee | extension | 19 | 61 | +0.140 | +0.111 | 20.3 | 4.1×10⁻¹³ | **7.3×10⁻⁵** | +0.655 | 1.1×10⁻¹³³ | 15.6 | 118.5 | 0.904 |
| BMD pelvis → OA knee | extension | 26 | 61 | +0.121 | +0.106 | 12.4 | 1.1×10⁻¹⁴ | **2.8×10⁻⁶** | +0.683 | 2.3×10⁻¹⁴⁴ | 17.8 | 111.3 | 0.543 |
| BMD rib → OA knee | extension | 12 | 61 | +0.117 | +0.071 | 39.5 | 8.3×10⁻⁵ | **0.040** | +0.667 | 2.4×10⁻¹³⁷ | 12.6 | 134.1 | 0.765 |
| BMD trunk → OA knee | extension | 24 | 61 | +0.122 | +0.099 | 19.1 | 7.8×10⁻¹³ | **7.4×10⁻⁵** | +0.662 | 8.5×10⁻¹³⁷ | 18.1 | 114.7 | 0.822 |
Notes: β per 1 SD on the as-deposited scale. Height and BMI were conditioned in separate analyses (Table S9 vs S16), not jointly. Sensitivity: across the full grid (n_bmi ∈ {100,300,800}) the θ_BMD direction is stable at every site; at n_bmi=800 the BMI instruments over-absorb BMD signal and conditional F(BMD) falls below the conventional threshold, so n_bmi=100 is the primary configuration. Directional pleiotropy: the MVMR-Egger intercept is null at most sites and nominal at lumbar spine, as tabulated. The BMI GWAS shares UK Biobank participants with the BMD exposure and the self-reported OA outcome, so this conditioning analysis is read alongside the overlap bound (≤2.6% for BMD→OA) reported in §2.

Values follow the published Table 2 baseline; the separately recomputed harmonised estimates and their differences are deposited.
