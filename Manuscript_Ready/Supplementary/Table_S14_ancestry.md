# Supplementary Table S14. Population-ancestry composition of the 24 GWAS

The BMD exposure instruments are European-only, whereas the knee-OA outcome is 87.31% European (multi-ancestry meta-analysis); LDSC uses a European-only reference, so cross-population LD differences between the BMD instruments and the multi-ancestry knee-OA outcome can bias r_g and the MR estimates. This ancestry mismatch is a primary limitation (§4). The OA_knee percentages are taken from the GWAS Catalog entry and the originating Nature report of the multi-ancestry meta-analysis.

| GWAS (phenotype) | Source | N (effective) | UK Biobank participants | Ancestry composition | LDSC reference |
| --- | --- | --- | --- | --- | --- |
| BMD total body | Qian et al. 2025 [16] | 31,873 | 31,873 (100%) | 100% European (UK Biobank) | 1000G Phase 3 EUR |
| BMD femoral neck | Qian et al. 2025 [16] | 31,873 | 31,873 (100%) | 100% European (UK Biobank) | 1000G Phase 3 EUR |
| BMD femoral total | Qian et al. 2025 [16] | 31,873 | 31,873 (100%) | 100% European (UK Biobank) | 1000G Phase 3 EUR |
| BMD lumbar spine | Qian et al. 2025 [16] | 31,873 | 31,873 (100%) | 100% European (UK Biobank) | 1000G Phase 3 EUR |
| BMD spine (total) | Qian et al. 2025 [16] | 31,873 | 31,873 (100%) | 100% European (UK Biobank) | 1000G Phase 3 EUR |
| BMD arms | Qian et al. 2025 [16] | 31,873 | 31,873 (100%) | 100% European (UK Biobank) | 1000G Phase 3 EUR |
| BMD legs | Qian et al. 2025 [16] | 31,873 | 31,873 (100%) | 100% European (UK Biobank) | 1000G Phase 3 EUR |
| BMD pelvis | Qian et al. 2025 [16] | 31,873 | 31,873 (100%) | 100% European (UK Biobank) | 1000G Phase 3 EUR |
| BMD rib | Qian et al. 2025 [16] | 31,873 | 31,873 (100%) | 100% European (UK Biobank) | 1000G Phase 3 EUR |
| BMD trunk | Qian et al. 2025 [16] | 31,873 | 31,873 (100%) | 100% European (UK Biobank) | 1000G Phase 3 EUR |
| Knee OA, radiographic (GCST90566800) | GO Consortium 2025 [14] | ≈1,208,397 | includes UKB* | Multi-ancestry: EUR 87.31%, EAS 7.09%, AFR 3.08%, SAS 1.09%, HIS 0.91%, ADM 0.53% | 1000G Phase 3 EUR |
| Self-reported OA (`ukb-b-14486`) | IEU OpenGWAS [15] | 462,933 | 462,933 (100%) | European (UK Biobank) | 1000G Phase 3 EUR |
| Any fracture | GEFOS 2018 [17] | 264,973 | 22,330 (1,832 cases + 20,498 controls) | European | 1000G Phase 3 EUR |
| Hip OA (GCST90566798) | Hatzikotoulas 2025 [14] | 95,395 cases / 1,011,691 controls (EUR) | not separately reported | Mixed-ancestry: EUR plus EAS, AFR, SAS, HIS, admixed | 1000G Phase 3 EUR |
| Hip-shape mode HSM1 (GCST90482704) | Faber et al. 2025 [28] | 43,485 (38,175 EUR + 5,310 EAS) | not reported | European + East Asian | 1000G Phase 3 EUR |
| Hip-shape mode HSM2 (GCST90482705) | Faber et al. 2025 [28] | 43,485 (38,175 EUR + 5,310 EAS) | not reported | European + East Asian | 1000G Phase 3 EUR |
| Hip-shape mode HSM3 (GCST90482706) | Faber et al. 2025 [28] | 43,485 (38,175 EUR + 5,310 EAS) | not reported | European + East Asian | 1000G Phase 3 EUR |
| Hip-shape mode HSM4 (GCST90482707) | Faber et al. 2025 [28] | 43,485 (38,175 EUR + 5,310 EAS) | not reported | European + East Asian | 1000G Phase 3 EUR |
| Hip-shape mode HSM5 (GCST90482708) | Faber et al. 2025 [28] | 43,485 (38,175 EUR + 5,310 EAS) | not reported | European + East Asian | 1000G Phase 3 EUR |
| Hip-shape mode HSM6 (GCST90482709) | Faber et al. 2025 [28] | 43,485 (38,175 EUR + 5,310 EAS) | not reported | European + East Asian | 1000G Phase 3 EUR |
| Hip-shape mode HSM7 (GCST90482710) | Faber et al. 2025 [28] | 43,485 (38,175 EUR + 5,310 EAS) | not reported | European + East Asian | 1000G Phase 3 EUR |
| Hip-shape mode HSM8 (GCST90482711) | Faber et al. 2025 [28] | 43,485 (38,175 EUR + 5,310 EAS) | not reported | European + East Asian | 1000G Phase 3 EUR |
| Hip-shape mode HSM9 (GCST90482712) | Faber et al. 2025 [28] | 43,485 (38,175 EUR + 5,310 EAS) | not reported | European + East Asian | 1000G Phase 3 EUR |
| Hip-shape mode HSM10 (GCST90482713) | Faber et al. 2025 [28] | 43,485 (38,175 EUR + 5,310 EAS) | not reported | European + East Asian | 1000G Phase 3 EUR |

The ten hip-shape modes are deposited as GCST90482704–GCST90482713; the mode index follows deposit order. The eleven test-only sets each enter one registered test (§4) and are not part of the 78-pair LDSC matrix or the family-2 MR panel.

**MRlap overlap correction** (full per-pair values in the manuscript's Table S14 note). No overlap proportion was supplied; MRlap v0.0.3.3 ran on its default and does not return a scalar overlap fraction — overlap is accommodated through the internally estimated cross-trait LDSC intercept λ (`int_crosstrait` in the deposited MRlap output), which ranged from −0.0361 to +0.0153 (|λ| ≤ 0.037) across the ten pairs. A negative cross-trait intercept (BMD_total→fracture, λ=−0.0361) runs opposite to the positive bias expected from sample overlap; in cross-trait LDSC such negative values are compatible with sampling variation around a near-zero intercept and with assortative-mating / dynastic (genetic nurture) effects, not with negative genetic sharing. **Interpretation:** λ is an intercept, not a sample-overlap fraction, so its sign does not license the inference that no positive overlap-driven inflation exists. Eight of ten λ are negative yet all ten corrected estimates moved away from the null, and λ is essentially uncorrelated with the relative correction across the ten pairs (Pearson r = −0.23; the most negative λ, −0.0361, shows only a +15.3% shift, while a near-zero λ, +0.0010, shows +21.8%). The away-from-null displacement is therefore attributable to MRlap's weak-instrument and winner's-curse correction rather than to the λ sign. Overlap-bias magnitude is bounded by the independently tabulated UKB counts and the Burgess bounds below, which do not depend on λ; the negative values do not contradict the conclusion that residual overlap is minor. The UKB overlap counts tabulated above are reported independently and were not fed to MRlap; all ten corrected estimates retained their direction (median +20.5% away from the null), so no conclusion depends on the default.

**Burgess overlap-bias bounds (bias = overlap fraction × r_g; §2 of the manuscript).** The tabulated counts are BMD 31,873 participants (100% UKB), OA_selfrep 462,933 (100% UKB), fracture 22,330 UKB participants (8.4% of 264,973; 70% of BMD), and OA_knee UKB participation not separately reported (overlap upper bound 31,873 / 1,208,397 = 2.6%). Hence BMD→OA_knee bias ≤ ~0.3–0.7% (2.6% × r_g 0.12–0.25), BMD→OA_selfrep ~0.8–1.7% (6.9% × 0.12–0.25) and BMD→fracture ~3.4–4.5% on the 8.4%-of-fracture basis, ~11.8–12.4% on the symmetric geometric-mean overlap √(0.701×0.084)=24.3%, and ~34–36% on the literal 70%-of-BMD basis; all act in the direction of r_g. The three denominators and their correctly derived biases are reported side by side (Table S33 Part A); the ~12% figure refers to the geometric-mean overlap, not the exposure-referenced denominator. Because Burgess's exact form is olsbias × overlap.prop × (1/F), the overlap × r_g expression omits the 1/F attenuation (aggregate F≈44–74 here) and is a conservative ceiling: even ~34–36% is a worst-case bound, not an expected bias. MRlap's scale-free relative displacement (+15.3% total-body, +19.4% femoral-neck) transfers onto the Table-2 IVW as OR 1.475 and 1.521, narrowing the log-odds gap to GEFOS 1.55 from 23.1%/19.9% to 11.4%/4.4% (Table S33 Part B); under 70% sharing of the BMD sample the positive control is not a strictly two-sample comparison, and MRlap moves it toward, not away from, GEFOS. Because the fracture control shares 70% of the BMD sample, its 3.6–5.8-fold log-odds contrast with the one-sample estimate is down-weighted as a calibration anchor rather than treated as an independent replication; the EUR-only FinnGen check (S35) shares the BMD instruments and is likewise a within-ancestry direction-consistency check, not individual-level replication of the causal claim. MRlap retained all ten directions (median +20.5% away from the null), so the positive BMD→knee-OA effect survives the worst-case overlap correction.


## Overlap denominators are endpoint-specific

The main-text limitations report "residual overlap
(<=2.6% at knee)" to avoid implying that every pair has small overlap. The 2.6% figure
is the knee-OA overlap UPPER BOUND (31,873 / 1,208,397) only. The other pairs use
their own denominators: self-reported OA ~6.9%, and fracture 8.4% of the
fracture sample or up to 70% of the BMD sample (Table S33 Part A tabulates all
three fracture denominators and biases side by side). The main text now says
"overlap (<=2.6% at knee; S14)" and this note supplies the full denominator set.
No reported value changes.


**Symmetric denominators and MRlap scale.** The endpoint-referenced
Only an upper bound on the overlap fraction is available; the net direction of the combined overlap, weak-instrument and winner's-curse biases is therefore conditional on an assumed overlap fraction and is not established. The overlap fraction governs the reported headline bounds for every pair; the
geometric-mean and exposure-referenced denominators are worst-case diagnostics,
not alternatives used selectively by endpoint. For BMD→OA_knee (endpoint fraction
2.6%) the three Burgess bounds are 0.3–0.7%, 1.9–4.1% (geometric mean 16.2%) and
11.7–25.0% (BMD-referenced 100%); for BMD→OA_selfrep (endpoint fraction 6.9%) they
are 0.8–1.7%, 3.1–6.6% (geometric mean 26.3%) and 11.7–25.0%; for the two fracture
pairs they are 3.4–4.5%, 11.8–12.4% and 34–36% (Table S33 Part A). MRlap inputs are
on its own unstandardised raw-beta scale: its `observed_effect` is 0.29–0.42× the
primary-table β for the seven BMD-exposure pairs and 1.4–8.8× for the three
OA-exposure pairs because MRlap re-clumps and prunes at 500 kb. Only relative
displacement (%) is transported across scales; `observed_effect` must not be read
as the primary-table estimate (deposit README:
the deposited MRlap scale note).

