# Genetic-correlation h2 scale note

`rg_h2.csv` stores BMD_total h2=0.0313 at a placeholder N=400,000 carried in the source munge file. It is an internal scaling artefact: h2 = slope/N is linear in the N column, so replacing the placeholder by the verified N=31,873 recovers h2=0.3479 (Table S30c). Table 1 uses a separate rounded-N=32,000 internal-LDSC estimate (h2=0.391) on the shared HapMap SNP set. These are distinct regression objects; genetic correlations and MR estimates are N-scale-invariant and do not depend on which h2 convention is displayed.
