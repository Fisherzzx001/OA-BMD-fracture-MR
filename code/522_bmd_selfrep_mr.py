#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
522_bmd_selfrep_mr.py -- R27 P1-8: ten-site BMD -> self-reported OA MR
=====================================================================
The manuscript opens by saying the field's second gap is that "OA was usually
represented by a single definition", yet every causal estimate in Table 2 uses
one radiographic knee-OA GWAS.  The same paper carries a second, independent OA
definition (self-reported OA, 38,472 cases) that was used only for LDSC.

This script runs the ten-site BMD -> self-reported-OA MR with the identical
instrument sets, harmonisation and estimator as Table 2, so the two outcome
definitions are directly comparable.

Scaling.  BMD beta/se come from the deposited per-SNP harmonised frames, i.e.
the verified per-SD exposure scale.  The self-reported outcome is case-control,
so its log-OR is put on the same liability convention used for knee OA
(code/21: beta,se x 1/sqrt(K(1-K))) with K = 38,472/462,933 = 0.0831, i.e.
x3.6227.  The unscaled beta is also written so any reader can rescale.

Overlap.  The BMD GWAS (N=31,986) and the self-reported OA GWAS are both
UK Biobank-based, so the overlap is larger than for knee OA; the table note says
so and the estimates are reported as instrument-based approximations, not as
overlap-corrected causal effects.

Output
------
  code/output/genetics/mr_ten_site_selfrep.csv
  code/output/genetics/r27_selfrep_mr.json
"""
import os
import csv
import json
import math
import gzip
import importlib

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(ROOT, "code", "output", "genetics")
HARM = os.path.join(GEN, "harmonised")
MUNG = r"C:/Users/Administrator/WorkBuddy/2026-09-08-20-17-24/OA_FLAGSHIP/07_reference/ldsc"
SELFREP = "sumstats_oa_selfrep.sumstats.gz"

K_SELF = 38472.0 / 462933.0                      # case fraction of the self-reported GWAS
F_SELF = 1.0 / math.sqrt(K_SELF * (1.0 - K_SELF))

m13 = importlib.import_module("13_mr_analysis")

SITES = [
    ("BMD_total",       "Total body",     "entered"),
    ("BMD_femur_neck",  "Femoral neck",   "entered"),
    ("BMD_lumbar",      "Lumbar spine",   "entered"),
    ("BMD_arms",        "Arms",           "entered"),
    ("BMD_leg",         "Legs",           "entered"),
    ("BMD_femur_total", "Femoral total",  "extension"),
    ("BMD_spine",       "Spine (total)",  "extension"),
    ("BMD_pelvis",      "Pelvis",         "extension"),
    ("BMD_rib",         "Rib",            "extension"),
    ("BMD_trunk",       "Trunk",          "extension"),
]

# full-genome rsid munge of each BMD site -> exposure A1/A2 for allele alignment
EXP_MUNGE = {
    "BMD_total":       "sumstats_qian2025_rsid_total_bmd.sumstats.gz",
    "BMD_femur_neck":  "sumstats_qian2025_rsid_femur_neck.sumstats.gz",
    "BMD_lumbar":      "sumstats_qian2025_rsid_lumbar_ls.sumstats.gz",
    "BMD_arms":        "sumstats_qian2025_rsid_arms.sumstats.gz",
    "BMD_leg":         "sumstats_qian2025_rsid_leg.sumstats.gz",
    "BMD_femur_total": "sumstats_qian2025_rsid_femur_total.sumstats.gz",
    "BMD_spine":       "sumstats_qian2025_rsid_spine.sumstats.gz",
    "BMD_pelvis":      "sumstats_qian2025_rsid_pelvis.sumstats.gz",
    "BMD_rib":         "sumstats_qian2025_rsid_rib.sumstats.gz",
    "BMD_trunk":       "sumstats_qian2025_rsid_trunk.sumstats.gz",
}

COMP = {"A": "T", "T": "A", "C": "G", "G": "C"}


def pal(a1, a2):
    return COMP.get(a1) == a2


def align(a1r, a2r, a1, a2):
    if a1 == a1r and a2 == a2r:
        return 1.0
    if a1 == a2r and a2 == a1r:
        return -1.0
    if COMP.get(a1) == a1r and COMP.get(a2) == a2r:
        return 1.0
    if COMP.get(a1) == a2r and COMP.get(a2) == a1r:
        return -1.0
    return None


def load_exp_alleles(fn, want):
    """{SNP: (A1, A2)} from the full-genome rsid munge of the site."""
    d = {}
    with gzip.open(os.path.join(MUNG, fn), "rt") as f:
        f.readline()
        for line in f:
            p = line.rstrip("\n").split("\t")
            if len(p) < 5 or p[2] not in want:
                continue
            d[p[2]] = (p[3].upper(), p[4].upper())
    return d


def load_outcome(want):
    d = {}
    with gzip.open(os.path.join(MUNG, SELFREP), "rt") as f:
        f.readline()
        for line in f:
            p = line.rstrip("\n").split("\t")
            if len(p) < 8 or p[2] not in want:
                continue
            try:
                maf, n, z = float(p[5]), float(p[6]), float(p[7])
            except ValueError:
                continue
            if not (0 < maf < 1) or n <= 0:
                continue
            se = 1.0 / math.sqrt(2.0 * n * maf * (1.0 - maf))
            d[p[2]] = (p[3].upper(), p[4].upper(), maf, n, z * se, se)
    return d


def main():
    want = set()
    frames = {}
    for key, *_ in SITES:
        fr = pd.read_csv(os.path.join(HARM, f"{key}__OA_knee.csv"))
        frames[key] = fr
        want |= set(fr["SNP"].astype(str))
    out = load_outcome(want)
    print("self-reported OA rows matched: %d / %d instrument SNPs" % (len(out), len(want)))

    rows = []
    for key, label, panel in SITES:
        fr = frames[key]
        exp_al = load_exp_alleles(EXP_MUNGE[key], set(fr["SNP"].astype(str)))
        be, see, bo, so, snps = [], [], [], [], []
        drop = 0
        for _, r in fr.iterrows():
            s = str(r["SNP"])
            if s not in out or s not in exp_al:
                drop += 1
                continue
            a1e, a2e = exp_al[s]
            a1o, a2o, mafo, no, bo_obs, so_obs = out[s]
            if pal(a1e, a2e) or pal(a1o, a2o):
                drop += 1
                continue
            g = align(a1e, a2e, a1o, a2o)
            if g is None:
                drop += 1
                continue
            snps.append(s)
            be.append(float(r["beta_e"])); see.append(float(r["se_e"]))
            bo.append(g * bo_obs * F_SELF); so.append(so_obs * F_SELF)

        res = m13.run_mr(be, see, bo, so, snps)
        row = dict(site=label, key=key, panel=panel, K=int(res.get("n_snp", len(be))),
                   dropped=int(drop),
                   beta_obs=float(res["ivw"]) / F_SELF,
                   beta=float(res["ivw"]), se=float(res["ivw_se"]),
                   p=float(res["ivw_p"]), or_per_sd=math.exp(float(res["ivw"])),
                   ci_lo=math.exp(float(res["ivw"]) - 1.96 * float(res["ivw_se"])),
                   ci_hi=math.exp(float(res["ivw"]) + 1.96 * float(res["ivw_se"])),
                   p_re=float(res.get("ivw_re_p", float("nan"))),
                   se_re=float(res.get("ivw_re_se", float("nan"))),
                   egger_beta=float(res.get("egger", float("nan"))),
                   egger_p=float(res.get("egger_p", float("nan"))),
                   egger_int_p=float(res.get("egger_intercept_p", float("nan"))),
                   wmed=float(res.get("wmed", float("nan"))),
                   Q=float(res.get("Q", float("nan"))), Q_p=float(res.get("Q_p", float("nan"))),
                   I2=float(res.get("I2", float("nan"))),
                   n_outlier=int(res.get("n_outlier", -1)))
        rows.append(row)
        print("  %-14s K=%2d beta=%+.4f SE=%.4f p=%.3g OR=%.3f (%.3f-%.3f) I2=%.0f%% out=%d" %
              (label, row["K"], row["beta"], row["se"], row["p"], row["or_per_sd"],
               row["ci_lo"], row["ci_hi"], 100 * row["I2"], row["n_outlier"]))

    pd.DataFrame(rows).to_csv(os.path.join(GEN, "mr_ten_site_selfrep.csv"), index=False)

    npos = sum(r["beta"] > 0 for r in rows)
    sig = [r["site"] for r in rows if r["p"] < 0.05]
    strict = [r["site"] for r in rows if r["p"] < 0.005]
    summ = dict(
        outcome="self-reported OA (38,472 cases; N=462,933)",
        scale="log-OR x 1/sqrt(K(1-K)), K=0.0831 -> x3.6227",
        overlap_caveat="BMD and self-reported OA are both UK Biobank-based; instruments overlap",
        n_sites=len(rows),
        positive_direction=npos,
        nominally_significant=sig,
        familywise_significant=strict,
        median_or_per_sd=float(np.median([r["or_per_sd"] for r in rows])),
        rows=rows)
    with open(os.path.join(GEN, "r27_selfrep_mr.json"), "w", encoding="utf-8") as f:
        json.dump(summ, f, indent=2)
    print("positive: %d/%d ; nominal %d ; family-wise %d ; median OR %.3f" %
          (npos, len(rows), len(sig), len(strict), summ["median_or_per_sd"]))


if __name__ == "__main__":
    main()
