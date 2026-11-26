# Supplementary Table S12. Exposure (BMD-site) selection and instrument counts

Genome-wide-significant (GWS, p<5×10⁻⁸) locus counts per BMD site were counted from the full candidate-SNP clump-input files and validated against `strict_clump_summary.csv` (514/246/170/277/301 match exactly). `n_strict_instruments` is the count of unique instruments after strict PLINK-equivalent clumping (r²<0.001/10 Mb, 1000G EUR); all ten prespecified regions are now clumped and analysed (see Provenance note below).

The cranial head site (UKB DXA field 23226) was excluded at instrument selection, before any clumping: it is not a load-bearing skeletal region, and head BMD is genetically correlated with intracranial aneurysm in the source GWAS (Qian et al. 2025), a non-skeletal pleiotropy risk. Because the head site was never clumped, its signal is reported as genome-wide-significant SNPs from the deposited top-hits file (20 at p<5×10⁻⁸), documenting that the exclusion is principled rather than instrument-driven.

**Provenance note (R22).** All ten prespecified DXA regions are now strict-clumped
and carried into MR under one rule. Two earlier drafts gave two different reasons
for analysing only five sites (first that the 1000G EUR reference panel was
unavailable, then that strict clumping had not completed in the primary pass);
neither survives review:
the panel is public and on disk (8,550,156 variants), PLINK 1.90b7.2 is on disk,
the munged summary statistics for all ten sites exist, and the five previously
deferred sites reach 229–345 GWS loci. `code/494_deferred_bmd_sites.py` reproduces
the published GWS counts exactly (262/291/345/229/344, matching the S12 column
above) and then runs the identical PLINK flags used for the entered sites
(`--clump-kb 10000 --clump-r2 0.001 --clump-p1/p2 5e-8`, 1000G EUR). The five
extension sites yield 34/23/29/15/27 unique clumped instruments, all at or above
the prespecified ≥15 threshold, and harmonise to 30/20/26/13/25 instruments
against the same knee-OA GWAS. Their MR estimates are reported in Table 2 and
Table S37 and are positive at every site (OR 1.110–1.150). The five-site subset
was therefore an analysis-scope artefact, not a data limitation, and the
manuscript no longer scopes causal claims to it. No reported β/SE/p/OR/CI from the
primary panel is changed.

| BMD_site | n_gws_loci_p5e-8 | n_strict_instruments | entered_MR | reason |
| --- | --- | --- | --- | --- |
| Total body | 514 | 35 | Yes | Strict-clumped; >=15 independent instruments; entered MR |
| Femoral neck | 170 | 28 | Yes | Strict-clumped; >=15 independent instruments; entered MR |
| Femoral total | 262 | 34 | Yes | Strict-clumped under the same rule (34 unique instruments; 30 after harmonisation); extension site, Table S37 |
| Lumbar spine | 301 | 24 | Yes | Strict-clumped; >=15 independent instruments; entered MR |
| Spine (total) | 291 | 23 | Yes | Strict-clumped under the same rule (23 unique instruments; 20 after harmonisation); extension site, Table S37 |
| Arms | 246 | 20 | Yes | Strict-clumped; >=15 independent instruments; entered MR |
| Legs | 277 | 26 | Yes | Strict-clumped; >=15 independent instruments; entered MR |
| Pelvis | 345 | 29 | Yes | Strict-clumped under the same rule (29 unique instruments; 26 after harmonisation); extension site, Table S37 |
| Rib | 229 | 15 | Yes | Strict-clumped under the same rule (15 unique instruments, the minimum of the ten; 13 after harmonisation); extension site, Table S37 |
| Trunk | 344 | 27 | Yes | Strict-clumped under the same rule (27 unique instruments; 25 after harmonisation); extension site, Table S37 |
| Head (excluded at instrument selection) | 20 | NA | No | Excluded at instrument selection: not a load-bearing skeletal region; head BMD is genetically correlated with intracranial aneurysm in the source GWAS (Qian et al. 2025), a non-skeletal pleiotropy risk. Genome-wide signal was present (20 SNPs at p<5e-8), so the exclusion is principled rather than instrument-driven. |

**Provenance note (W5).** The cranial-head exclusion and the strict-clumping instrument gate were fixed at the analysis stage, before clumping; this rule is not recorded in the retrospective preregistration (docs/118). The reason for the exclusion itself — genetically correlated with intracranial aneurysm in the source GWAS (Qian et al. 2025), a non-skeletal pleiotropy risk — is independently supported and is unchanged. No reported beta/SE/p/OR/CI depends on this wording.
