# Supplementary Table S12. Exposure (BMD-site) selection and instrument counts

Genome-wide-significant (GWS, p<5×10⁻⁸) locus counts per BMD site were counted from the full candidate-SNP clump-input files and validated against `strict_clump_summary.csv` (514/246/170/277/301 match exactly). `n_strict_instruments` is the count after strict PLINK-equivalent clumping (r²<0.001/10 Mb, 1000G EUR); 'NA' = strict clumping not completed in the primary analysis pass (an analysis-scope decision, not data unavailability; see Provenance note below).

The cranial head site (UKB DXA field 23226) was excluded at instrument selection, before any clumping: it is not a load-bearing skeletal region, and head BMD is genetically correlated with intracranial aneurysm in the source GWAS (Qian et al. 2025), a non-skeletal pleiotropy risk. Because the head site was never clumped, its signal is reported as genome-wide-significant SNPs from the deposited top-hits file (20 at p<5×10⁻⁸), documenting that the exclusion is principled rather than instrument-driven.

**Provenance note (P0-2).** The five deferred sites were not excluded because
the 1000G EUR reference panel was unavailable. That panel is a public resource and
was used throughout this study: `code/output/genetics/strict_clump_summary.csv`
records successful strict clumping for the five BMD sites entering MR
(arms/femur_neck/leg/lumbar/total; n_in_panel ≈ n_gws; 20/28/26/23/35 retained
instruments) and for OA_knee (116 retained loci), and
`code/output/genetics/OA_knee_plink.log` records "116 clumps formed from 1970 top
variants" (--clump-r2 0.001, --clump-kb 10000) against that same reference. The
five deferred sites (femoral total, spine total, pelvis, rib, trunk) showed
comparable discovery signal (229–345 GWS loci) but were not carried through the
strict-clumping step in the primary analysis pass; they were retained in the LDSC
discovery analysis (all 78 r_g pairs include them) and not advanced to
confirmatory MR, so causal claims remain scoped to the entered sites. An earlier
draft attributed this to an "unavailable panel"; that phrasing was inaccurate and
has been removed. No reported β/SE/p/OR/CI depends on this wording.

| BMD_site | n_gws_loci_p5e-8 | n_strict_instruments | entered_MR | reason |
| --- | --- | --- | --- | --- |
| Total body | 514 | 35 | Yes | Strict-clumped; >=15 independent instruments; entered MR |
| Femoral neck | 170 | 28 | Yes | Strict-clumped; >=15 independent instruments; entered MR |
| Femoral total | 262 | NA | No | Strong GWS signal present but strict clumping was not completed in the primary analysis pass; the 1000G EUR reference is public and was used for the entered sites and independent-locus audit (S36) so deferral reflects analysis scope not data unavailability or signal; retained in discovery only; not analysed with a non-prespecified set |
| Lumbar spine | 301 | 23 | Yes | Strict-clumped; >=15 independent instruments; entered MR |
| Spine (total) | 291 | NA | No | Strong GWS signal present but strict clumping was not completed in the primary analysis pass; the 1000G EUR reference is public and was used for the entered sites and independent-locus audit (S36) so deferral reflects analysis scope not data unavailability or signal; retained in discovery only; not analysed with a non-prespecified set |
| Arms | 246 | 20 | Yes | Strict-clumped; >=15 independent instruments; entered MR |
| Legs | 277 | 26 | Yes | Strict-clumped; >=15 independent instruments; entered MR |
| Pelvis | 345 | NA | No | Strong GWS signal present but strict clumping was not completed in the primary analysis pass; the 1000G EUR reference is public and was used for the entered sites and independent-locus audit (S36) so deferral reflects analysis scope not data unavailability or signal; retained in discovery only; not analysed with a non-prespecified set |
| Rib | 229 | NA | No | Strong GWS signal present but strict clumping was not completed in the primary analysis pass; the 1000G EUR reference is public and was used for the entered sites and independent-locus audit (S36) so deferral reflects analysis scope not data unavailability or signal; retained in discovery only; not analysed with a non-prespecified set |
| Trunk | 344 | NA | No | Strong GWS signal present but strict clumping was not completed in the primary analysis pass; the 1000G EUR reference is public and was used for the entered sites and independent-locus audit (S36) so deferral reflects analysis scope not data unavailability or signal; retained in discovery only; not analysed with a non-prespecified set |
| Head (excluded at instrument selection) | 20 | NA | No | Excluded at instrument selection: not a load-bearing skeletal region; head BMD is genetically correlated with intracranial aneurysm in the source GWAS (Qian et al. 2025), a non-skeletal pleiotropy risk. Genome-wide signal was present (20 SNPs at p<5e-8), so the exclusion is principled rather than instrument-driven. |

**Provenance note (W5).** The cranial-head exclusion and the strict-clumping instrument gate were fixed at the analysis stage, before clumping; this rule is not recorded in the retrospective preregistration (docs/118). The reason for the exclusion itself — genetically correlated with intracranial aneurysm in the source GWAS (Qian et al. 2025), a non-skeletal pleiotropy risk — is independently supported and is unchanged. No reported beta/SE/p/OR/CI depends on this wording.
