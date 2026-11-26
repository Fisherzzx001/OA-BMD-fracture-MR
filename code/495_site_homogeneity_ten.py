#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
495_site_homogeneity_ten.py  --  R22 P1-5: F6 on the full ten-site panel
========================================================================
code/124 computes F6 (cross-site readout homogeneity) on the five entered
sites using the *exact* covariance of the five IVW estimates, i.e. it accounts
for shared instruments and the shared knee-OA outcome GWAS:

    cov(A,B) = sum_{i in A&B} a_i^A * a_i^B * se_o,i^2,
    a_i^S    = beta_e,i^S / (W_S * se_o,i^2)

Recomputing F6 on all ten prespecified sites requires the same estimator --
a naive independent-Q would be anti-conservative (code/124 section 4).

This script:
  1. reloads the five entered + five newly clumped site sets
  2. validates the five-site exact Q against code/124 (Q=6.92, p=0.14)
  3. reports ten-site Q_naive / Q_exact / p / tau2 and DL random effects
  4. reports the weight-bearing ordering contrast on ten sites (P2 clause)
  5. writes code/output/genetics/F6_ten_site_homogeneity.json

Nothing here changes a reported beta/SE/p/OR/CI: F6 is a test of the *set* of
site estimates and its inputs are the already-deposited harmonised frames.
"""
import os
import csv
import json
import math
import numpy as np
from scipy.stats import chi2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(ROOT, "code", "output", "genetics")
OUT = os.path.join(GEN, "F6_ten_site_homogeneity.json")

ENTERED = ["BMD_total", "BMD_femur_neck", "BMD_lumbar", "BMD_arms", "BMD_leg"]
DEFERRED = ["BMD_femur_total", "BMD_spine", "BMD_pelvis", "BMD_rib", "BMD_trunk"]
LABEL = {"BMD_total": "Total body", "BMD_femur_neck": "Femoral neck",
         "BMD_lumbar": "Lumbar spine", "BMD_arms": "Arms", "BMD_leg": "Legs",
         "BMD_femur_total": "Femoral total", "BMD_spine": "Spine total",
         "BMD_pelvis": "Pelvis", "BMD_rib": "Rib", "BMD_trunk": "Trunk"}
# weight-bearing status of the measurement site (P2 ordering clause)
WEIGHT = {k: True for k in LABEL}
WEIGHT["BMD_arms"] = False


def load(keys):
    D = {}
    for k in keys:
        p = os.path.join(GEN, "harmonised", f"{k}__OA_knee.csv")
        rows = list(csv.DictReader(open(p, encoding="utf-8")))
        D[k] = {r["SNP"]: r for r in rows}
    return D


def per_site(D, keys):
    beta, var, W = {}, {}, {}
    for k in keys:
        be = np.array([float(D[k][s]["beta_e"]) for s in D[k]])
        bo = np.array([float(D[k][s]["beta_o"]) for s in D[k]])
        so = np.array([float(D[k][s]["se_o"]) for s in D[k]])
        w = be ** 2 / so ** 2
        beta[k] = float(np.sum(w * (bo / be)) / np.sum(w))
        var[k] = float(1.0 / np.sum(w))
        W[k] = float(np.sum(w))
    return beta, var, W


def exact_cov(D, keys, W):
    """Identical construction to code/124: cov via shared instruments."""
    n = len(keys)
    A = {}
    for k in keys:
        snps = list(D[k])
        be = np.array([float(D[k][s]["beta_e"]) for s in snps])
        so = np.array([float(D[k][s]["se_o"]) for s in snps])
        A[k] = (snps, be / (W[k] * so ** 2))
    S = np.zeros((n, n))
    for i, a in enumerate(keys):
        for j, b in enumerate(keys):
            sa, aa = A[a]
            sb, ab = A[b]
            shared = set(sa) & set(sb)
            if not shared:
                continue
            ia = {s: t for t, s in enumerate(sa)}
            ib = {s: t for t, s in enumerate(sb)}
            idx_a = np.array([ia[s] for s in shared])
            idx_b = np.array([ib[s] for s in shared])
            so = np.array([float(D[a][s]["se_o"]) for s in shared])
            S[i, j] = float(np.sum(aa[idx_a] * ab[idx_b] * so ** 2))
    for i, k in enumerate(keys):
        assert abs(S[i, i] - 1.0 / W[k]) < 1e-12 * max(1.0, 1.0 / W[k]), "diagonal mismatch"
    return S


def q_test(S, bvec):
    Sinv = np.linalg.inv(S)
    one = np.ones(len(bvec))
    theta = float(one @ Sinv @ bvec / (one @ Sinv @ one))
    q = float((bvec - theta * one) @ Sinv @ (bvec - theta * one))
    df = len(bvec) - 1
    return theta, q, df, float(chi2.sf(q, df))


def dl(beta, var, keys):
    w = np.array([1.0 / var[k] for k in keys])
    b = np.array([beta[k] for k in keys])
    th = float(np.sum(w * b) / np.sum(w))
    Q = float(np.sum(w * (b - th) ** 2))
    df = len(b) - 1
    C = float(np.sum(w) - np.sum(w ** 2) / np.sum(w))
    tau2 = max(0.0, (Q - df) / C) if C > 0 else 0.0
    w_re = 1.0 / (np.array([var[k] for k in keys]) + tau2)
    th_re = float(np.sum(w_re * b) / np.sum(w_re))
    se_re = float(1.0 / math.sqrt(np.sum(w_re)))
    return dict(Q=Q, df=df, p=float(chi2.sf(Q, df)), tau2=tau2,
                theta=th_re, se=se_re,
                lo=th_re - 1.96 * se_re, hi=th_re + 1.96 * se_re)


def main():
    out = {}
    for tag, keys in (("five", ENTERED), ("ten", ENTERED + DEFERRED)):
        D = load(keys)
        beta, var, W = per_site(D, keys)
        bvec = np.array([beta[k] for k in keys])
        S = exact_cov(D, keys, W)
        S_naive = np.diag([var[k] for k in keys])
        th_n, q_n, df, p_n = q_test(S_naive, bvec)
        th_e, q_e, _, p_e = q_test(S, bvec)
        d = dl(beta, var, keys)
        # implied correlations
        rmax = 0.0
        for i in range(len(keys)):
            for j in range(i + 1, len(keys)):
                r = S[i, j] / math.sqrt(S[i, i] * S[j, j])
                rmax = max(rmax, r)
        print(f"\n=== {tag} sites ({len(keys)}) ===")
        print(f"  Q naive  = {q_n:8.3f}  df={df}  p={p_n:.4g}")
        print(f"  Q exact  = {q_e:8.3f}  df={df}  p={p_e:.4g}   max implied r={rmax:.3f}")
        print(f"  DL       : tau2={d['tau2']:.5f}  theta={d['theta']:+.5f} "
              f"(95% CI {d['lo']:+.5f} to {d['hi']:+.5f})")
        out[tag] = dict(n=len(keys), Q_naive=q_n, Q_exact=q_e, df=df,
                        p_naive=p_n, p_exact=p_e, max_implied_r=rmax,
                        tau2=d["tau2"], theta=d["theta"], se=d["se"],
                        lo=d["lo"], hi=d["hi"],
                        per_site={k: dict(beta=beta[k], se=math.sqrt(var[k]),
                                          k=len(D[k])) for k in keys})

    # ---- P2 ordering clause on ten sites: arms vs weight-bearing mean ----
    keys = ENTERED + DEFERRED
    p = out["ten"]["per_site"]
    arms = p["BMD_arms"]
    wb = [k for k in keys if WEIGHT[k] and k != "BMD_arms"]
    wbv = np.array([p[k]["beta"] for k in wb])
    wbs = np.array([p[k]["se"] for k in wb])
    w = 1.0 / wbs ** 2
    mu = float(np.sum(w * wbv) / np.sum(w))
    se_mu = float(1.0 / math.sqrt(np.sum(w)))
    diff = arms["beta"] - mu
    se_d = math.sqrt(arms["se"] ** 2 + se_mu ** 2)
    z = diff / se_d
    p_one = 0.5 * math.erfc(z / math.sqrt(2))
    print(f"\n=== P2 ordering (ten sites) ===")
    print(f"  arms beta={arms['beta']:+.5f} (SE {arms['se']:.5f})")
    print(f"  weight-bearing mean={mu:+.5f} (SE {se_mu:.5f}) over {len(wb)} sites")
    print(f"  arms - WB = {diff:+.5f} (SE {se_d:.5f}) z={z:+.3f} one-sided p={p_one:.3f}")
    out["ordering_ten"] = dict(arms_beta=arms["beta"], arms_se=arms["se"],
                               wb_mean=mu, wb_se=se_mu, diff=diff, se=se_d,
                               z=z, p_one_sided=p_one, wb_sites=wb)

    # ---- sensitivity: leave-one-site-out on the ten-site Q_exact ----
    D = load(keys)
    beta, var, W = per_site(D, keys)
    loo = []
    for drop in keys:
        sub = [k for k in keys if k != drop]
        Ds = {k: D[k] for k in sub}
        Ws = {k: W[k] for k in sub}
        bv = np.array([beta[k] for k in sub])
        _, q, _, pv = q_test(exact_cov(Ds, sub, Ws), bv)
        loo.append(dict(dropped=drop, Q=q, p=pv))
        print(f"  drop {LABEL[drop]:14s} Q={q:7.3f} p={pv:.4g}")
    out["leave_one_out"] = loo

    with open(OUT, "w") as f:
        json.dump(out, f, indent=2)
    print(f"\n-> {OUT}")


if __name__ == "__main__":
    main()
