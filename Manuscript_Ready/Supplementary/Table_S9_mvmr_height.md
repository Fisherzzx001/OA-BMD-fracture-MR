# Supplementary Table S9. Multivariable MR of BMD → knee OA, conditioning on height, for all ten sites

Primary configuration n_h=100 (EUR height; Yengo et al. 2022). The instrument set is the site's own BMD instruments **unioned with the independent height genome-wide-significant instruments** (1-Mb clumped, excluding any height IV within 1 Mb of a BMD IV), i.e. the published Table S9 definition, now evaluated at every one of the ten prespecified sites rather than at the five that entered the panel first. n_H (49–50) is the number that survived harmonisation, not the requested cap; n_BMD is the subset of that site's harmonised instruments present in the height GWAS. One attenuation convention is tabulated (published Table 2 baseline); the same-instrument-set recomputation is deposited and summarised below. Only the tabulated column is used for the reported attenuation; the recomputation is a sensitivity diagnostic because the instrument sets differ. θ_H is the MVMR direct effect of height; Fc(BMD) and Fc(H) are Sanderson–Smith conditional F (≥10). β per 1 SD on the as-deposited scale.

The p columns give the conditional BMD coefficient under fixed- and random-effects IVW; the random-effects column is the manuscript's governing convention. Under random effects 6/10 sites are nominal at α=0.05 and 3/10 meet the family-wise α=0.005 (Spine (total), Pelvis, Trunk); the five sites that entered the panel first are null at α=0.005 under height conditioning (all five). The positive control (BMD total → fracture) was conditioned in the same configuration and moved −1.7% to −3.0% (Table 2, S34); it is not part of the ten-site panel and is therefore not repeated here.

| Exposure → Outcome | Panel | n_BMD | n_H | β_uni (Table 2) | MVMR β_BMD | p (fixed) | p (random) | Atten. % (T2) | θ_H | θ_H p | Fc(BMD) | Fc(H) | I² % |

| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BMD total body → OA knee | entered | 27 | 50 | +0.078 | +0.063 | 7.4×10⁻⁷ | **0.036** | 19.1 | +0.145 | 7.0×10⁻¹⁶ | 25.1 | 661.7 | 82.0 |
| BMD femoral neck → OA knee | entered | 23 | 49 | +0.058 | +0.049 | 3.2×10⁻³ | 0.184 | 14.6 | +0.165 | 1.4×10⁻¹⁹ | 15.8 | 561.8 | 79.7 |
| BMD lumbar spine → OA knee | entered | 19 | 50 | +0.095 | +0.068 | 5.3×10⁻⁵ | 0.093 | 27.6 | +0.153 | 2.5×10⁻¹⁷ | 16.8 | 823.5 | 82.7 |
| BMD arms → OA knee | entered | 15 | 50 | +0.075 | +0.065 | 2.5×10⁻⁵ | 0.086 | 13.5 | +0.159 | 1.4×10⁻¹⁸ | 19.4 | 889.5 | 83.4 |
| BMD legs → OA knee | entered | 21 | 49 | +0.060 | +0.040 | 6.1×10⁻³ | 0.264 | 33.2 | +0.152 | 4.7×10⁻¹⁷ | 20.7 | 448.7 | 83.4 |
| BMD femoral total → OA knee | extension | 28 | 48 | +0.104 | +0.075 | 3.3×10⁻⁷ | **0.021** | 28.5 | +0.168 | 7.4×10⁻²³ | 18.0 | 679.3 | 79.6 |
| BMD spine (total) → OA knee | extension | 17 | 50 | +0.140 | +0.113 | 1.7×10⁻¹¹ | **0.002** | 19.2 | +0.147 | 3.2×10⁻¹⁸ | 15.7 | 644.2 | 79.4 |
| BMD pelvis → OA knee | extension | 24 | 49 | +0.121 | +0.095 | 2.1×10⁻¹¹ | **0.002** | 21.6 | +0.149 | 4.5×10⁻¹⁸ | 19.9 | 593.4 | 78.5 |
| BMD rib → OA knee | extension | 11 | 50 | +0.117 | +0.098 | 1.8×10⁻⁷ | **0.021** | 16.5 | +0.159 | 1.2×10⁻²⁰ | 14.0 | 513.0 | 80.3 |
| BMD trunk → OA knee | extension | 22 | 50 | +0.122 | +0.103 | 1.2×10⁻¹² | **0.001** | 15.4 | +0.153 | 1.5×10⁻¹⁹ | 19.2 | 668.9 | 78.9 |
## Interpretive note (M1–M2): collider caveat and the stature-proxy limit

Height indexes stature, not bone width or geometric arrangement, so the tabulated attenuation is a sensitivity bound, not an identified stature-attributable share; it does not bound total skeletal size, and the residual is not identified as bone mass (F2 geometry in Table S28 is non-informative: conditional F<10 in every estimable mode). Because height is itself a skeletal-system trait, conditioning on it can collider-condition the BMD-to-OA path; the attenuation and the residual are therefore read as sensitivity bounds, not deconfounded effect partitioning. A diagonal delta-method approximation of the attenuation's uncertainty (treating β_uni and β_MVMR as independent) is deposited but not tabulated, so no interval is claimed for that share.

**Reproducibility limit and the two baselines.** The tabulated coefficients are the published values and are not revised. On the rebuilt per-SNP harmonised frames, the same instrument rule gives θ_BMD within 0.0077 of every tabulated row, but the same-set attenuation ranges from −15.8% to +25.3% (Femoral total −8.9%, Rib −15.8%: the estimate strengthens), whereas the Table 2 baseline column ranges from 13.5% to 33.2%; the largest column-to-deposit difference is 37.4 percentage points (Femoral total). The deposited `mvmr_ten_site_height.csv` carries the same-set recomputation and its JSON records `reproduction_gate_status = DOCUMENTED_DISCREPANCY` against the published rows. Because attenuation is a ratio of a small difference to a baseline that changes with the instrument set, it is reported as a sensitivity diagnostic only and no effect share is derived from it.

Values follow the published Table 2 baseline; the same-set recomputation is deposited separately and differs as documented above.
