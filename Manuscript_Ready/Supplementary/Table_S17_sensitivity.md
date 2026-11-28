## Supplementary Table S17. Sensitivity analyses requested at review

All values below are computed from first-party artefacts and are tabulated
here for reproducibility. No reported beta, SE, p-value or odds ratio is altered anywhere in this table.

### S17-a. Uncertainty of the effect-scale reconstruction constant K

| Scenario | K(1−K) | Implied K | Scale factor 1/√[K(1−K)] | Factor vs reported (%) | OR at the upper end of the reported range | OR at the lower end |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Reported (median) | 0.0871 | 0.0964 | 3.388 | +0.00 | 1.099 | 1.060 |
| Lower quartile of the 39-SNP distribution | 0.0835 | 0.0920 | 3.461 | +2.13 | 1.101 | 1.061 |
| Upper quartile of the 39-SNP distribution | 0.0881 | 0.0976 | 3.369 | -0.57 | 1.098 | 1.060 |
| K deliberately over-specified +10% | 0.0948 | 0.1060 | 3.248 | -4.14 | 1.095 | 1.057 |
| K deliberately under-specified −10% | 0.0792 | 0.0868 | 3.553 | +4.85 | 1.104 | 1.063 |

Reported values sit in the row 'Reported (median)' (factor 3.389, OR 1.060–1.099). Because the reconstruction multiplies beta and SE by the *same* constant, z and therefore every p-value, significance call, Cochran Q, I², Egger-intercept test, PRESSO call and power value are exactly invariant to K; only the absolute effect size moves. Across the inter-quartile range of the 39 SNPs with deposited GO-Consortium log-odds standard errors, the scale factor varies by +2.13% to -0.57%, which shifts the headline odds ratios by less than 0.3% in absolute terms. Even a deliberately pessimistic ±10% mis-specification of K moves the odds ratios by no more than about ±0.5%, well inside their stated confidence intervals, and changes no inference.

**How K was estimated.** K(1−K) is the per-SNP ratio of N_eff = 1/[SE²·2f(1−f)] — inverted from the deposited GO-Consortium knee-OA log-odds SE — to the munged total N (per-SNP detail in the deposited K-estimation table); the median is 0.087082 (IQR 0.083465–0.088120), implying K = 0.0964 and a scale factor of 3.3887, reported as 3.389. The ratio of deposited to reconstructed Z is exactly 1 by construction: Z is invariant to any common rescaling of beta and SE, so this ratio confirms only that the two files share a source and carries no information about K. The SE ratio, not the Z ratio, identifies K; scaling the deposited beta and SE together by any constant leaves every Z unchanged while changing K(1−K) by the square of that constant. No reported beta, SE, p-value or odds ratio depends on this clarification. **Bootstrap CI (39 SNPs, 20,000 resamples).** The median K(1−K)=0.087082 has a bootstrap 95% CI of 0.085457–0.087291, giving K=0.0944–0.0966 and a scale factor 3.385–3.421 (point 3.389); across this interval each forward BMD→knee-OA OR moves <0.2% (total-body 1.0810–1.0819), so K sampling error does not threaten the OR point estimates. **Dual reporting scale (the scale-switch disclosure).** The same ±10% K mis-specification that moves the ORs by only 0.52–0.85% (S17-a rows) moves the log-odds β by ~9% (total-body +0.078 → 0.074–0.082), because the OR compresses absolute change near the null. Literature comparisons quoted on the log-odds scale (e.g. the 3.6–5.8-fold gap to Hartley) therefore carry roughly ±9% K-sensitivity, whereas the OR-scale robustness statement carries <1%; we disclose both so the reporting scale does not change with the direction of the conclusion. **Three K conventions reconciled.** K=0.0964 is the GWAS sample case-fraction estimated from the 39 SNPs with deposited log-odds SE and sets the outcome scale factor 3.389 (Methods L57); K=0.096 is the same quantity rounded for the observed→liability h² conversion (S14: h²_liab=0.106); K=0.12 is an external population-prevalence convention used only for an alternative liability conversion (Table 1: h²_liab=0.094) and is not a GWAS sampling quantity.

### S17-b. Number of statistically significant BMD→knee-OA exposures under three random-effects conventions

| BMD site | IVW fixed-effect p | Multiplicative random (SE×√max(1,Q/df)) p | DerSimonian–Laird additive-τ² p | τ² | I² (%) |
| --- | ---: | ---: | ---: | ---: | ---: |
| total | 3.86e-10 | 0.0062 | 0.00481 | 0.0212 | 81 |
| lumbar | 7.7e-09 | 0.0166 | 0.0495 | 0.0273 | 83 |
| arms | 1.71e-06 | 0.0699 | 0.0333 | 0.0257 | 86 |
| leg | 2.29e-05 | 0.0976 | 0.0735 | 0.0283 | 85 |
| femur neck | 0.000636 | 0.0547 | 0.0538 | 0.0157 | 68 |

Significant at p<0.05 among the five prespecified family-2 sites: **5/5** under the fixed-effect model, **2/5** under the multiplicative convention used as primary, and **3/5** under an additive DerSimonian–Laird τ² implementation. All five point estimates are positive and all five agree in direction under every convention; only the significance count depends on the convention, which is why the causal reading rests on estimator concordance rather than on fixed-effect p-values. **Complete ten-site panel (Table S37).** The five additional sites are all significant under fixed effects (largest p=6.4×10⁻¹⁰) and all five remain significant under the multiplicative random-effects convention (p=2.9×10⁻⁴ to 3.1×10⁻⁸), so on the complete ten-site panel the counts are **10/10** fixed-effect and **7/10** multiplicative random-effects; the three that do not survive random effects (arms, legs, femoral neck) are the three smallest effects. This does not change any number in the five-site table above, which presents
the primary subset of the ten-pair family-2 panel. At Bonferroni α=0.005 under the primary multiplicative random-effects convention none of these five prespecified sites passes; family-wise confirmation is confined to the five extension sites, which were analysed after the primary pass (Table S37). This distinction limits any confirmatory reading of the ten-site count.

### S17-c. Change in the IVW estimate on removal of MR-PRESSO outliers (all ten pairs)

| Pair | Instruments | Outliers removed | IVW beta (full) | IVW beta (outlier-removed) | Absolute change | Relative change (%) | Direction changed? |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| total → fracture | 31 | 2 | -0.3371 | -0.3520 | -0.0148 | -4.4 | no |
| femur_neck → fracture | 25 | 3 | -0.3507 | -0.3447 | +0.0060 | +1.7 | no |
| total → knee | 31 | 3 | +0.0783 | +0.0884 | +0.0101 | +12.9 | no |
| femur_neck → knee | 25 | 3 | +0.0579 | +0.0708 | +0.0129 | +22.3 | no |
| lumbar → knee | 21 | 3 | +0.0946 | +0.1133 | +0.0187 | +19.8 | no |
| arms → knee | 16 | 2 | +0.0751 | +0.0866 | +0.0115 | +15.3 | no |
| leg → knee | 24 | 3 | +0.0600 | +0.0494 | -0.0106 | -17.7 | no |
| OA_knee → fracture | 69 | 2 | +0.0272 | +0.0591 | +0.0319 | +117.2 | no |
| OA_knee → BMD_total | 69 | 1 | +0.0313 | +0.0506 | +0.0193 | +61.5 | no |
| OA_knee → BMD_femur_neck | 69 | 0 | +0.0419 | +0.0419 | +0.0000 | +0.0 | no |

No pair changed direction on outlier removal; its effect moved away from the null for the majority of pairs, so the outlier correction is not load-bearing for any headline conclusion.

### S17-d. Colocalisation counts across the knee-OA endpoint as a function of the PP.H4 threshold

| Threshold | Loci reaching PP.H4 ≥ threshold (of 31 BMD instrument loci) | Comment |
| --- | ---: | --- |
| ≥0.90 | 0/31 |  |
| ≥0.80 | 0/31 | pre-specified cut-off; the applied analysis |
| ≥0.75 | 1/31 |  |
| ≥0.70 | 1/31 | relaxed: admits the single marginal locus rs11228269 (PP.H4 0.7994) |
| ≥0.60 | 2/31 | admits a second locus (rs9594759, PP.H4 0.6271) |
| ≥0.50 | 3/31 |  |

The five highest PP.H4 values against knee OA are rs11228269 (0.7994), rs9594759 (0.6271), rs12600549 (0.5530), rs9293511 (0.4518), rs6040061 (0.2941). Against the fracture endpoint 9/31 loci reach PP.H4 ≥0.8, so the endpoint-split contrast reported in the manuscript is preserved at every threshold from 0.5 to 0.9: relaxing the cut-off to 0.7 adds exactly one locus and leaves the interpretation unchanged.

### S17-e. Pleiotropy-robust estimators: magnitude attenuation and bootstrap-CI asymmetry

The body reports that weighted medians share the IVW sign at all five sites; the full pattern is a material attenuation at some sites. From Table 2:

| Pair | IVW β | Weighted median β | WM/IVW | Weighted-median 95% CI |
| --- | ---: | ---: | ---: | --- |
| total → knee | +0.078 | +0.065 | 0.83 | +0.027 to +0.177 |
| lumbar → knee | +0.095 | +0.115 | 1.21 | +0.014 to +0.189 |
| arms → knee | +0.075 | +0.026 | 0.35 | +0.019 to +0.217 |
| legs → knee | +0.060 | +0.026 | 0.43 | −0.003 to +0.132 |
| femoral neck → knee | +0.058 | +0.052 | 0.90 | −0.000 to +0.109 |

At arms and legs the most pleiotropy-robust single estimator is roughly one-third of the IVW point estimate, and the legs interval crosses zero. This is disclosed rather than hidden: the headline OR 1.060–1.099 is an IVW quantity, and a reader who prefers the more conservative robust estimator should read the effect as smaller and less certain at those two sites. The weighted-median bootstrap intervals are visibly right-skewed (point estimates near the lower bound, e.g. arms +0.026 against 0.019–0.217): Bowden weights (β_exposure/SE_outcome)² are highly uneven with 16–31 instruments, so a few strong instruments dominate and the percentile bootstrap distribution has a long right tail. The asymmetry is a small-instrument-number property of the estimator, not evidence of a second effect direction; we therefore report the intervals as computed and do not force symmetry. **Inferential consequence (N4).** A percentile-bootstrap interval is not required to be centred on its point estimate, so a point estimate near the lower bound is expected here rather than a defect of the computation; a symmetric Wald interval built around the weighted median would be misleading. The substantive consequence is that the legs interval (−0.003 to +0.132) includes zero while IVW is significant (p=2.3×10⁻⁵): at that site the most pleiotropy-robust single estimator does not support a non-null effect. Sign agreement across estimators therefore establishes only that no estimate reverses direction; it establishes neither stability of magnitude nor stability of significance, and is not offered as robustness evidence (Fig. S11/S20 are comparison grids).

### S17-f. Why reverse MR has more instruments yet lower power

The reverse analysis uses 69 OA instruments versus 16–31 per forward BMD site, yet its achieved power is 0.14–0.26 against 0.93–1.00 forward. Instrument count is not the driver of power: the exposure variance explained is. From `instrument_strength_steiger.csv`, forward BMD→OA pairs have R²_exposure 0.034–0.063, whereas the OA→BMD pairs have R²_exposure≈0.0003, because OA liability has low SNP heritability (h²=0.035) versus 0.26–0.39 for BMD. With near-zero exposure R² the non-centrality parameter stays small regardless of instrument number. The reverse MDE (0.089–0.090 in Table 3) is 2.8 × the fixed-effect IVW SE (≈0.032) and is a **design-sensitivity** quantity, not an exclusion bound: the exclusion limit is the 95% CI upper bound |β| + 1.96 SE = 0.0897 / 0.0937 / 0.1047 for OA→fracture / OA→BMD_total / OA→BMD_femoral_neck, all at or above the MDE and 16.9% above it at the femoral-neck site. Achieved power is post-hoc (observed) power, a deterministic function of the observed p value that cannot independently explain a null; see the Table 3 note for the full adjudication. Forward and reverse β are **not** on one scale — forward β is log-odds of OA per SD BMD, reverse β is SD of BMD per unit OA liability (the reverse exposure is a binary liability, not a 1-SD continuous trait) — so forward and reverse MDEs are not commensurable. The power asymmetry is driven by exposure variance explained (low OA h²), not by instrument count and not by a scale difference.

### S17-g. Three statistical distinctions

**(i) A Bayesian posterior threshold is not a multiplicity control.** PP.H4≥0.8 is a locus-level decision rule on a posterior probability under fixed priors (p1=p2=1×10⁻⁴, p12=5×10⁻⁶); it controls no frequentist FWER or FDR across the 31 loci. Multiplicity control in this study is confined to the two analysis-defined families in the Limitations (the 78 LDSC pairs and the ten primary MR pairs). Accordingly the 9/31-versus-0/31 endpoint split is a descriptive count, not multiplicity-adjusted inference. The archived paired-Wilcoxon statistics (one-sided 0.0043, exact two-sided 0.0086) are retained only as a descriptive record: PP.H4 values are locus-specific posteriors rather than sampled observations, so no sampling null distribution exists and the p values carry no frequentist interpretation; they are not used in §2/§3 or in any conclusion. No colocalisation claim is a confirmatory test.

**(ii) Sign concordance is not robustness evidence.** Weighted-median point estimates fall to about one-third (arms) and two-fifths (legs) of IVW, the legs bootstrap interval crosses zero, and MR-PRESSO removes only the 0–3 detected outliers per pair while 9/10 global distortion tests remain significant. Outlier removal therefore addresses detectable outlying variants, not systematic (balanced) horizontal pleiotropy, and is not offered as robustness evidence. The multi-estimator grids (Figs S11/S20) show direction agreement only.

**(iii) MDE, exclusion limit and post-hoc power are distinct.** MDE is design sensitivity at 80% power; the exclusion limit of a null result is the 95% CI upper bound; achieved power is post-hoc and circular as an explanation of non-significance. These are quantified in the Table 3 note and §S17-f. No reported β/SE/p/OR/CI is affected.


## Weighted-median bootstrap-CI asymmetry

S17-e discloses that the percentile bootstrap intervals for the weighted median
are right-skewed (point estimate near the lower bound, e.g. arms +0.026 with
0.019-0.217; legs interval crossing zero). The inferential boundary is
stated: with 16-31 instruments the Bowden weights (beta_exposure/SE_outcome)^2
are highly uneven, so a few instruments dominate and the percentile bootstrap
distribution acquires a long right tail; a point estimate lying near the lower
bound is a small-instrument-number property, not evidence of a second effect
direction. The asymmetry is a property of the bootstrap distribution, so the
intervals are reported as computed and are not forced to symmetry. Because the
legs interval includes zero while IVW is significant, direction agreement across
estimators establishes only that no estimate reverses sign; it establishes
neither magnitude nor significance stability and is not offered as robustness
evidence. These intervals are not re-computed here and no reported value changes.
