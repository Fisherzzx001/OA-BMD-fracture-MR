# MRlap deposit — scale warning

`code/output/mrlap_overlap_results.csv` was produced by MRlap v0.0.3.3 with its
default 500-kb pruning. It re-clumps the instruments and reports beta on its own
unstandardised raw scale; `observed_effect` is **not** the primary-table IVW beta. Transferring the
relative displacement from this pruned instrument set onto the primary table
assumes the relative correction is approximately instrument-set invariant;
that assumption is not tested and the transferred values are a sensitivity
bound only.

| pair class | observed_effect / primary-table beta |
| --- | --- |
| seven BMD-exposure pairs | 0.29–0.42× |
| OA_knee → fracture | 1.41× |
| OA_knee → BMD_total / femoral neck | 6.23× / 8.76× |

Only **relative** displacement (corrected/observed, in percent) is transported
onto the primary-table estimates, as in Table S33 Part B. Never quote
`observed_effect` or `corrected_effect` as a primary-table effect size. The
instrument-set difference (156 vs 69 for the reverse pairs) is reported in the
manuscript; it, not the overlap correction, drives the nominal reverse signals.
