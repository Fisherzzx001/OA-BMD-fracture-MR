<!-- Standalone supplementary table S25 (F3 tissue enrichment). Table values are extracted
     from docs/08_投稿稿_OA_BMD_fracture.md; the tissue label and perm-p column are aligned to
     the inline version (docs/157 P1-4). No statistic was rewritten: the 27 trait x gene-set rows
     are numerically identical to the inline table; only the skeletal_system_development tissue
     label (bone -> mixed_skeletal*) and the added perm-p column match the inline interpretation. -->

## Supplementary Table S25. Bone-versus-cartilage tissue enrichment — permutation-calibrated competitive gene-set test (F3, this revision)

Tissue specificity was tested by competitive gene-set enrichment with permutation calibration (code/342): SNPs were assigned to the nearest gene (±50 kb); gene-level association = −log10 of the minimum p across assigned SNPs; each GO set's mean was compared with background, calibrated by 10,000 permutations matched on gene length and chromosome. Because cartilage_development and chondrocyte_differentiation overlap (Jaccard 0.44) and skeletal-system-development is 67% shared with cartilage sets, a direct cartilage-minus-bone contrast (overlapping genes removed) was also tested. Bone-side sets: bone development, ossification; mixed: skeletal-system development (28/42 shared with cartilage); cartilage-side: cartilage development, chondrocyte differentiation, extracellular-matrix organisation, skeletal-joint morphogenesis. Sources: OA knee, total-body BMD, any-fracture.

| Trait | Gene set | Tissue | n (set) | mean −log10p set | mean −log10p bg | enrichment Δ | MWW p (1-sided) | perm p (length/chr-matched) |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| OA_knee | bone_development | bone | 83 | 3.415 | 2.610 | +0.805 | 2.21e-04 | 2.30e−03 |
| OA_knee | cartilage_development | cartilage | 72 | 5.036 | 2.606 | +2.430 | 1.45e-08 | <1×10⁻⁴ |
| OA_knee | ossification | bone | 71 | 3.741 | 2.609 | +1.131 | 2.78e-03 | 1.70e−03 |
| OA_knee | chondrocyte_differentiation | cartilage | 81 | 4.932 | 2.605 | +2.326 | 1.58e-08 | <1×10⁻⁴ |
| OA_knee | bone_morphogenesis | other | 9 | 2.084 | 2.613 | -0.528 | 6.07e-01 | 8.90e−01 |
| OA_knee | extracellular_matrix_organization | cartilage | 37 | 3.084 | 2.612 | +0.472 | 3.27e-02 | 1.30e−01 |
| OA_knee | skeletal_system_development | mixed_skeletal* | 42 | 5.354 | 2.608 | +2.746 | 9.96e-07 | 3.00e−04 |
| OA_knee | skeletal_joint_morphogenesis | cartilage | 82 | 4.057 | 2.608 | +1.449 | 4.58e-10 | <1×10⁻⁴ |
| OA_knee | bone_remodeling | other | 1 | 4.853 | 2.612 | +2.241 | NA | NA (n=1) |
| BMD_total | bone_development | bone | 83 | 2.121 | 1.671 | +0.450 | 3.07e-03 | 1.84e−02 |
| BMD_total | cartilage_development | cartilage | 72 | 2.198 | 1.671 | +0.526 | 1.35e-02 | 1.63e−02 |
| BMD_total | ossification | bone | 71 | 2.285 | 1.671 | +0.614 | 1.00e-01 | 8.70e−03 |
| BMD_total | chondrocyte_differentiation | cartilage | 81 | 2.277 | 1.671 | +0.606 | 2.11e-02 | 1.38e−02 |
| BMD_total | bone_morphogenesis | other | 9 | 2.124 | 1.673 | +0.452 | 1.74e-02 | 1.13e−01 |
| BMD_total | extracellular_matrix_organization | cartilage | 37 | 1.903 | 1.673 | +0.230 | 1.52e-02 | 1.52e−01 |
| BMD_total | skeletal_system_development | mixed_skeletal* | 42 | 3.403 | 1.670 | +1.733 | 1.26e-04 | <1×10⁻⁴ |
| BMD_total | skeletal_joint_morphogenesis | cartilage | 82 | 2.530 | 1.670 | +0.860 | 3.16e-07 | 3.34e−02 |
| BMD_total | bone_remodeling | other | 1 | 3.645 | 1.673 | +1.972 | NA | NA (n=1) |
| fracture | bone_development | bone | 83 | 1.599 | 1.455 | +0.144 | 3.14e-02 | 1.00e−01 |
| fracture | cartilage_development | cartilage | 72 | 1.895 | 1.454 | +0.441 | 2.16e-04 | 3.00e−04 |
| fracture | ossification | bone | 71 | 1.538 | 1.455 | +0.083 | 3.52e-01 | 1.18e−01 |
| fracture | chondrocyte_differentiation | cartilage | 81 | 1.812 | 1.454 | +0.357 | 8.38e-04 | 2.10e−03 |
| fracture | bone_morphogenesis | other | 9 | 1.590 | 1.455 | +0.135 | 1.81e-01 | 6.41e−01 |
| fracture | extracellular_matrix_organization | cartilage | 37 | 1.696 | 1.455 | +0.241 | 5.33e-04 | 1.38e−01 |
| fracture | skeletal_system_development | mixed_skeletal* | 42 | 1.825 | 1.455 | +0.370 | 5.42e-04 | 1.36e−02 |
| fracture | skeletal_joint_morphogenesis | cartilage | 82 | 1.902 | 1.454 | +0.448 | 1.36e-06 | 9.00e−04 |
| fracture | bone_remodeling | other | 1 | 1.445 | 1.455 | -0.010 | NA | NA (n=1) |

## Interpretive note (Y3): multiplicity context for permutation tests
The competitive gene-set permutation tests form a third, exploratory family and are not part of the two confirmatory multiplicity families declared in the main text. Across the 23 permutation-calibrated tests, Benjamini-Hochberg FDR q<0.05 holds for 14 and Bonferroni correction for 6; the central cartilage-minus-bone contrast for knee OA (permutation p=0.0013) survives both (BH q≈0.005). These counts are context for an exploratory diagnostic, not a new confirmatory claim; no reported p value is changed. Enrichment Δ is computed on unrounded means, so recomputing it from the rounded mean columns can differ in the last tabulated digit.
