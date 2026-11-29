# Supplementary Table S39. Attenuation budget: a computable exposure-side inflation

Three descriptive diagnostics are numerically concordant in magnitude but measure overlapping, not independent, mechanisms related to winner's curse and weak-instrument bias:

| Estimator | Value | Implied inflation |
| --- | --- | --- |
| Variant-level cross-check against GEFOS total-body BMD, median(GEFOS/deposited β) | 0.79 (IQR 0.67–0.85) | 1/0.79 = 1.266 (×1.27) |
| Positive control vs GEFOS fracture, log-odds scale (1.40 and 1.42 vs 1.55) | 1.302 and 1.367 | +30% / +37% |
| MRlap observed-to-corrected median displacement | +20.5% | ×1.21 |

They span +21% to +37%; applying the middle estimate (1.266) to the positive control reproduces GEFOS almost exactly: log(1.40)×1.266 = 0.426 → OR 1.532, and log(1.42)×1.266 = 0.444 → OR 1.559, against the GEFOS 1.55 reference. **The 8–23% shortfall is quantitatively consistent with exposure-side inflation, with a residual below 2%, within the limits of a site-/cohort-mismatched comparator and a non-null Egger intercept at femoral neck (p=0.018).** This does not exclude a sub-phenotype or pipeline contribution.

| Site | OR per SD, as reported (95% CI) | OR per SD after ×1.266 on the log scale (95% CI) |
| --- | --- | --- |
| Total body | 1.081 (1.055–1.108) | 1.104 (1.070–1.139) |
| Femoral neck | 1.060 (1.025–1.095) | 1.076 (1.032–1.122) |
| Lumbar spine | 1.099 (1.064–1.135) | 1.127 (1.082–1.174) |
| Arms | 1.078 (1.045–1.112) | 1.100 (1.058–1.143) |
| Legs | 1.062 (1.033–1.092) | 1.079 (1.042–1.118) |
| Femoral total | 1.110 (1.077–1.144) | 1.141 (1.098–1.185) |
| Spine (total) | 1.150 (1.113–1.188) | 1.194 (1.145–1.244) |
| Pelvis | 1.129 (1.096–1.162) | 1.165 (1.124–1.209) |
| Rib | 1.124 (1.083–1.167) | 1.160 (1.107–1.216) |
| Trunk | 1.130 (1.098–1.163) | 1.167 (1.125–1.210) |
**How to read this table.** The rescaled column is a **bounded, computable displacement in one direction**, not a corrected truth: (i) the 0.79 ratio is itself estimated across 31 variants with an IQR of 0.67–0.85, so the factor ranges 1.18–1.49; (ii) winner's curse and weak-instrument (NOME) attenuation act in opposite directions, and MRlap's +20.5% is the joint displacement, so the three estimators do not isolate a single mechanism; (iii) the rescaling assumes the inflation is common to all instruments, which is approximately true only if the instruments are drawn from one GWAS of homogeneous sample size, as here. The column is provided so that the manuscript's "modest effect" language can be located on both scales, not to replace the reported estimates, which remain the primary results.

**Consequence for the text.** The reported envelope is OR 1.060–1.150; the rescaled envelope is 1.076–1.194. Direction, ranking of sites and every p value are unchanged — the rescaling is a common factor on the log scale, so z, p and heterogeneity are invariant. What changes is the calibration against the one-sample literature: on the rescaled scale the gap to the largest one-sample estimate (OR 1.40 per SD) narrows from 3.6–5.8-fold to roughly 2.9–4.6-fold in log-odds terms.

Inputs are Table 2, the GEFOS cross-check (S34) and the MRlap sensitivity analysis (S33).
