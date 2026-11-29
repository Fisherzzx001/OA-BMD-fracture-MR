# Supplementary Table S38. BMD → self-reported OA: the second OA definition, all ten sites

The manuscript's second stated gap in the field is that OA has usually been represented by a single definition. Every causal estimate in Table 2 nonetheless uses one radiographic knee-OA GWAS. This table closes that gap with the second OA definition already carried in this paper — self-reported OA (IEU OpenGWAS `ukb-b-14486`, N=462,933; 38,472 cases) — using the same instrument sets, the same harmonisation and the same estimator as Table 2.

Instruments are each site's own clumped BMD set (K tabulated; palindromic SNPs dropped), so instrument selection is outcome-independent. The outcome is case-control, so its log-OR is put on the liability convention used throughout (β, SE × 1/√[K(1−K)], K=38,472/462,933=0.083, i.e. ×3.623); the unscaled β is deposited in the same output. β per 1 SD higher BMD; OR per SD.

**Result.** 10/10 sites are directionally positive, 9/10 are nominally significant and 9/10 reach α=0.005; as an exploratory extension of family 2 (20 tests, α=0.0025) 7/10 survive, and the median OR is 1.14 per SD. Heterogeneity is markedly lower than for knee OA (I² 21–45% versus 56–86%), and no site required outlier removal.

| Exposure (per SD) | Panel | K | β (log-OR) | SE | p | OR (95% CI) | p (random) | Egger int p | I² % | outliers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BMD total body | entered | 30 | +0.094 | 0.0246 | 1.3×10⁻⁴ | 1.099 (1.047–1.153) | 0.003 | 0.312 | 41 | 0 |
| BMD femoral neck | entered | 25 | +0.046 | 0.0330 | 0.167 | 1.047 (0.981–1.117) | 0.284 | 0.617 | 40 | 0 |
| BMD lumbar spine | entered | 21 | +0.128 | 0.0310 | 3.9×10⁻⁵ | 1.136 (1.069–1.207) | 4.8×10⁻⁴ | 0.961 | 28 | 0 |
| BMD arms | entered | 15 | +0.109 | 0.0322 | 7.6×10⁻⁴ | 1.115 (1.046–1.187) | 0.003 | 0.765 | 21 | 0 |
| BMD legs | entered | 23 | +0.129 | 0.0281 | 4.3×10⁻⁶ | 1.138 (1.077–1.202) | 6.4×10⁻⁴ | 0.556 | 45 | 0 |
| BMD femoral total | extension | 30 | +0.123 | 0.0299 | 4.0×10⁻⁵ | 1.131 (1.066–1.199) | 0.002 | 0.556 | 41 | 0 |
| BMD spine (total) | extension | 19 | +0.157 | 0.0322 | 1.1×10⁻⁶ | 1.170 (1.099–1.246) | 1.6×10⁻⁴ | 0.832 | 40 | 0 |
| BMD pelvis | extension | 26 | +0.131 | 0.0286 | 4.8×10⁻⁶ | 1.140 (1.078–1.206) | 1.1×10⁻⁴ | 0.230 | 29 | 0 |
| BMD rib | extension | 12 | +0.205 | 0.0378 | 6.1×10⁻⁸ | 1.227 (1.140–1.322) | 4.6×10⁻⁵ | 0.250 | 43 | 0 |
| BMD trunk | extension | 24 | +0.135 | 0.0287 | 2.6×10⁻⁶ | 1.144 (1.082–1.211) | 5.7×10⁻⁵ | 0.273 | 27 | 0 |
**Caveats specific to this outcome.** (i) *Overlap.* The BMD GWAS (N=31,986) and self-reported OA are both UK Biobank-based, so the participant overlap is larger than for knee OA (where the UKB contribution is not separately reported and the overlap is bounded at 2.6%). The overlap is 31,873 participants, i.e. 6.9% of OA_selfrep but 100% of the BMD exposure. Burgess bias scales with overlap × r_g and therefore acts away from the null; the estimates here are instrument-based approximations, not overlap-corrected causal effects, and the direction — not the exact magnitude — is the inferential content. (ii) *Outcome breadth.* Self-reported OA is not site-specific and includes hip, knee and hand disease, so the contrast with the knee-OA estimates is one of definition as well as of phenotype breadth. (iii) *Scaling.* The K used is the case fraction of the self-reported GWAS; a different K rescales every OR by a common factor and changes no p value, no direction and no heterogeneity statistic. (iv) *Independence.* The two OA GWAS are not independent of each other (both draw on UK Biobank), so agreement across them strengthens robustness to phenotype definition but is not external replication.

The point of the table is not a second headline estimate. It is that the direction of the BMD→OA association — the paper's causal claim — does not depend on which of the two available OA definitions is instrumented.

Values are the deposited MR estimates for all ten sites.
