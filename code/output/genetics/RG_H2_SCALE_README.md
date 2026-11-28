# Genetic-correlation h2 scale note

`rg_h2.csv` stores BMD_total h2=0.0313 at a placeholder N=400,000 carried in the
source munge file. Because h2 = slope/N is linear in the N column, rescaling to
the verified N=31,873 gives 0.0313 x 400000 / 31873 = 0.393, which is close to
the Table 1 internal-LDSC estimate (h2=0.391) obtained with a rounded N=32,000.
It does **not** reproduce the separate multi-trait estimate h2=0.3479 in Table
S30c: that value comes from a different regression object and must not be read
as an N-rescaled version of `rg_h2.csv`. Placeholder N values are also carried
for OA_selfrep (N=350,000) and any-fracture (N=400,000) in the source munge
files. Genetic correlations and MR estimates are N-scale-invariant and do not
depend on which h2 convention is displayed.
