#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
523_pca_null_and_attenuation.py -- R27 P1-5 (PCA null model) + P1-3 (attenuation budget)
=======================================================================================
Two independent numerical questions raised in the R27 review, both answerable
from deposits already on disk.

(1) P1-5.  The manuscript read PC1 = 66.7% and PC2 = 14.1% of the 13-phenotype
    r_g matrix as evidence that "BMD and OA occupy separate genetic dimensions".
    Two checks are run on the deposited matrix:
      * parallel analysis -- 1,000 permutations of the off-diagonal entries
        (symmetry preserved, diagonal pinned at 1) and 1,000 random-normal
        samples of the same dimension, giving a null distribution for each
        eigenvalue;
      * block arithmetic -- the eigenvalue a k-variable block of average
        correlation rbar contributes is 1 + (k-1)*rbar, which is what a 10:2:1
        block design produces regardless of any biology.
    If PC2's share equals the 2-variable block eigenvalue, the component is a
    bookkeeping artefact of the block sizes, not a discovered axis.

(2) P1-3.  Three deposits estimate the same exposure-side inflation:
    median(GEFOS/deposited beta) = 0.79, the positive-control gap
    (1.40 vs GEFOS 1.55 on the log scale), and the MRlap median displacement
    (+20.5%).  This script tabulates the implied rescaling of every headline OR
    so the manuscript can quote an attenuation budget instead of a narrative.

Outputs
-------
  code/output/genetics/r27_pca_null.json
  code/output/genetics/r27_attenuation_budget.csv
"""
import os
import json
import math

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(ROOT, "code", "output", "genetics")

RNG = np.random.default_rng(20261129)
N_PERM = 1000

BMD_COLS = ["BMD_total", "BMD_femur_neck", "BMD_femur_total", "BMD_lumbar",
            "BMD_spine", "BMD_arms", "BMD_leg", "BMD_pelvis", "BMD_rib", "BMD_trunk"]


# ------------------------------------------------------------------ P1-5 PCA
def pca_null():
    m = pd.read_csv(os.path.join(GEN, "rg_matrix_13.csv"), index_col=0)
    labels = list(m.index)
    R = m.values.astype(float)
    R = (R + R.T) / 2.0
    np.fill_diagonal(R, 1.0)
    p = len(labels)

    w_obs, V = np.linalg.eigh(R)
    order = np.argsort(w_obs)[::-1]
    w_obs = w_obs[order]
    V = V[:, order]
    share = w_obs / w_obs.sum()

    # --- null A: permutation of the off-diagonal entries (keeps the marginal
    #     distribution of observed r_g, destroys the block assignment)
    iu = np.triu_indices(p, 1)
    off = R[iu].copy()
    lam_perm = np.empty((N_PERM, p))
    for i in range(N_PERM):
        Rp = np.eye(p)
        vals = RNG.permutation(off)
        Rp[iu] = vals
        Rp[(iu[1], iu[0])] = vals
        lam_perm[i] = np.sort(np.linalg.eigvalsh(Rp))[::-1]

    # --- null B: conventional parallel analysis (random normal data, n=1000)
    lam_rand = np.empty((N_PERM, p))
    for i in range(N_PERM):
        X = RNG.standard_normal((1000, p))
        lam_rand[i] = np.sort(np.linalg.eigvalsh(np.corrcoef(X, rowvar=False)))[::-1]

    q95_perm = np.percentile(lam_perm, 95, axis=0)
    q95_rand = np.percentile(lam_rand, 95, axis=0)

    # --- block arithmetic: 10 BMD sites, 2 OA definitions, 1 fracture
    rbar_bmd = float(np.mean([R[labels.index(a), labels.index(b)]
                              for i, a in enumerate(BMD_COLS)
                              for b in BMD_COLS[i + 1:]]))
    rbar_oa = float(R[labels.index("OA_knee"), labels.index("OA_selfrep")])
    lam_block_bmd = 1.0 + 9.0 * rbar_bmd
    lam_block_oa = 1.0 + rbar_oa
    lam_block_fx = 1.0

    # --- between-block mean (the actual claim: blocks are more correlated
    #     within than between)
    oa = ["OA_knee", "OA_selfrep"]
    within_oa = rbar_oa
    between = [R[labels.index(a), labels.index(b)] for a in BMD_COLS for b in oa]
    within_bmd = rbar_bmd

    load = pd.DataFrame(V[:, :3], index=labels, columns=["PC1", "PC2", "PC3"])

    out = dict(
        n_variables=p,
        labels=labels,
        eigenvalues=[float(x) for x in w_obs],
        share_pct=[float(100 * x) for x in share],
        null_permutation_q95=[float(x) for x in q95_perm],
        null_random_sample_q95=[float(x) for x in q95_rand],
        pc1_exceeds_permutation_null=bool(w_obs[0] > q95_perm[0]),
        pc2_exceeds_permutation_null=bool(w_obs[1] > q95_perm[1]),
        pc1_exceeds_sample_null=bool(w_obs[0] > q95_rand[0]),
        pc2_exceeds_sample_null=bool(w_obs[1] > q95_rand[1]),
        block_arithmetic=dict(
            rbar_within_bmd=rbar_bmd, rbar_between_oa=rbar_oa,
            lambda1_bmd_block=lam_block_bmd, lambda_oa_block=lam_block_oa,
            pc1_share_predicted_pct=float(100 * lam_block_bmd / p),
            pc2_share_predicted_pct=float(100 * lam_block_oa / p)),
        between_block=dict(mean_rg=float(np.mean(between)), min=float(min(between)),
                           max=float(max(between)), n=len(between)),
        within_block=dict(bmd_mean=rbar_bmd, oa=rbar_oa),
        pc2_equals_oa_block=bool(abs(share[1] * p - lam_block_oa) < 0.15),
    )
    load.to_csv(os.path.join(GEN, "r27_pca_loadings.csv"))
    with open(os.path.join(GEN, "r27_pca_null.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print("eigenvalues:", np.round(w_obs, 3))
    print("share %%:    ", np.round(100 * share, 1))
    print("null q95 (permutation):", np.round(q95_perm[:4], 3))
    print("null q95 (random n=1000):", np.round(q95_rand[:4], 3))
    print("PC1 > null:", out["pc1_exceeds_permutation_null"], " PC2 > null:", out["pc2_exceeds_permutation_null"])
    print("block-predicted PC1 share %.1f%% vs observed %.1f%%" % (100 * lam_block_bmd / p, 100 * share[0]))
    print("block-predicted PC2 share %.1f%% vs observed %.1f%%" % (100 * lam_block_oa / p, 100 * share[1]))
    print("within-BMD rbar %.3f ; OA pair %.3f ; between-block mean %.3f (%.3f to %.3f)" %
          (rbar_bmd, rbar_oa, np.mean(between), min(between), max(between)))
    return out


# --------------------------------------------------- P1-3 attenuation budget
def attenuation_budget():
    mr = pd.read_csv(os.path.join(GEN, "mr_results_corrected.csv"))
    mr = mr[mr["outcome"] == "OA_knee"].copy()
    ext = pd.read_csv(os.path.join(GEN, "table2_extension_sites.csv"))
    ext = ext.rename(columns={"beta": "ivw", "se": "ivw_se", "p": "ivw_p"})
    ext["outcome"] = "OA_knee"
    ext = ext[["exposure", "outcome", "ivw", "ivw_se", "ivw_p"]]
    mr = pd.concat([mr[["exposure", "outcome", "ivw", "ivw_se", "ivw_p"]], ext],
                   ignore_index=True)
    factor = 1.0 / 0.79                      # median(GEFOS/deposited beta) = 0.79

    rows = []
    for _, r in mr.iterrows():
        b = float(r["ivw"]); se = float(r["ivw_se"])
        lo, hi = math.exp(b - 1.96 * se), math.exp(b + 1.96 * se)
        br = b * factor
        rows.append(dict(site=r["exposure"].replace("BMD_", ""), beta=b, se=se,
                         or_reported=math.exp(b), ci_lo=lo, ci_hi=hi, p=float(r["ivw_p"]),
                         or_rescaled=math.exp(br),
                         ci_lo_rescaled=math.exp(b * factor - 1.96 * se * factor),
                         ci_hi_rescaled=math.exp(b * factor + 1.96 * se * factor),
                         pct_in_log_scale=100 * (factor - 1)))
    df = pd.DataFrame(rows).sort_values("beta")
    df.to_csv(os.path.join(GEN, "r27_attenuation_budget.csv"), index=False)

    pc = {r["outcome"]: r for r in pd.read_csv(os.path.join(GEN, "mr_results_corrected.csv"))
          .to_dict("records") if r["outcome"] == "fracture"}
    print("\nattenuation budget (factor 1/0.79 = %.4f)" % factor)
    print(df[["site", "or_reported", "or_rescaled"]].to_string(index=False))
    print("OR envelope: reported %.3f-%.3f -> rescaled %.3f-%.3f" %
          (df["or_reported"].min(), df["or_reported"].max(),
           df["or_rescaled"].min(), df["or_rescaled"].max()))

    # positive-control check: does the same factor close the GEFOS gap?
    fx = pd.read_csv(os.path.join(GEN, "mr_results_corrected.csv"))
    fx = fx[(fx["outcome"] == "fracture")]
    chk = []
    for _, r in fx.iterrows():
        b = float(r["ivw"])
        chk.append(dict(site=r["exposure"].replace("BMD_", ""),
                        or_observed=math.exp(abs(b)),
                        or_rescaled=math.exp(abs(b) * factor)))
    print("positive control (|OR|):", chk, " GEFOS reference 1.55")

    summ = dict(factor=factor,
                source_median_ratio=0.79,
                mrlap_median_displacement_pct=20.5,
                positive_control_log_ratio=math.log(1.55) / math.log(1.40),
                or_envelope=dict(reported=[float(df["or_reported"].min()), float(df["or_reported"].max())],
                                 rescaled=[float(df["or_rescaled"].min()), float(df["or_rescaled"].max())]),
                positive_control=chk)
    with open(os.path.join(GEN, "r27_attenuation_budget.json"), "w", encoding="utf-8") as f:
        json.dump(summ, f, indent=2)
    return summ


if __name__ == "__main__":
    pca_null()
    attenuation_budget()
