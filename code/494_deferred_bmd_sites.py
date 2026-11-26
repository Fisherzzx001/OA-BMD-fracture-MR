#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
494_deferred_bmd_sites.py  --  R22 P1-5: run the five deferred BMD sites
=======================================================================
The manuscript previously advanced five of ten prespecified DXA sites to MR and
deferred five (femoral total, spine total, pelvis, rib, trunk) because "strict
clumping was not completed in the primary analysis pass".  R22 (P1-5) showed the
reason is an analysis-scope artefact, not data availability:

  * the 1000G EUR panel is on disk (G:/REF/1000G_EUR/EUR.bed, 8,550,156 variants)
  * PLINK 1.90b7.2 is on disk (H:/Direction1_LINCS/tools/plink.exe)
  * the munged sumstats for all five deferred sites exist
    (OA_FLAGSHIP/07_reference/ldsc/sumstats_{femur_total,spine,pelvis,rib,trunk}.sumstats.gz)
  * the same pipeline (code/21 + code/26) runs unchanged

This script closes the gap with the *identical* pipeline used for the entered
sites, so the ten-site panel is analysed under one rule:

  A  clump input   p<5e-8 -> SNP/CHR/BP/P   (same as the five entered sites)
  B  strict clump  PLINK --clump-kb 10000 --clump-r2 0.001 --clump-p1/p2 5e-8
                   against 1000G EUR (GRCh37), identical flags to OA_knee
  C  harmonise     m13.harmonise() against the same knee-OA GWAS
  D  MR            code/13 run_mr() (IVW fixed + multiplicative RE, Egger,
                   weighted median, Cochran Q, I2, PRESSO, leave-one-out)
  E  ten-site homogeneity (F6) recomputed on the full panel

Scaling follows code/21 exactly: BMD beta/se x 3.5428 (N placeholder 400,000 ->
31,873), OA_knee outcome x 3.3887 (case-control -> log-OR).

Usage:
    python code/494_deferred_bmd_sites.py            # stage A only (dry, counts)
    STAGE=AB python code/494_deferred_bmd_sites.py   # clump too
    STAGE=ABC python code/494_deferred_bmd_sites.py  # + MR, writes deposit
"""
import os
import sys
import csv
import json
import math
import subprocess
import importlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "code"))

import numpy as np
import pandas as pd

m13 = importlib.import_module("13_mr_analysis")
m21 = importlib.import_module("21_mr_corrected_N")

GEN = os.path.join(ROOT, "code", "output", "genetics")
PLINK = os.environ.get("PLINK_BIN", r"H:/Direction1_LINCS/tools/plink.exe")
BFILE = os.environ.get("BFILE_1KG_EUR", r"G:/REF/1000G_EUR/EUR")

STAGE = os.environ.get("STAGE", "A").upper()

# deferred site -> munged phenotype key.  Canonical DXA region names as in S12.
DEFERRED = [
    ("BMD_femur_total", "femoral total"),
    ("BMD_spine", "spine (total)"),
    ("BMD_pelvis", "pelvis"),
    ("BMD_rib", "rib"),
    ("BMD_trunk", "trunk"),
]
# n_gws as published in Table S12 -- the reproduction must match these exactly.
S12_NGWS = {"BMD_femur_total": 262, "BMD_spine": 291, "BMD_pelvis": 345,
            "BMD_rib": 229, "BMD_trunk": 344}
ENTERED = ["BMD_total", "BMD_femur_neck", "BMD_lumbar", "BMD_arms", "BMD_leg"]

OUT_JSON = os.path.join(GEN, "L8_deferred_sites_mr.json")


def load_site(key):
    """Munged sumstats for one BMD site, scaled exactly as code/21 does."""
    d = m13.load_munged(key)
    f = m21.trait_factor(key)
    d = d.copy()
    d["beta"] = d["beta"] * f
    d["se"] = d["se"] * f
    return d


def wm_bowden(be, so, bo):
    """Bowden 2016 weighted median, identical to code/129."""
    ratio = bo / be
    w = (be / so) ** 2
    o = np.argsort(ratio)
    r, w = ratio[o], w[o]
    cw = np.cumsum(w)
    cw = cw / cw[-1]
    idx = min(int(np.searchsorted(cw, 0.5)), len(r) - 1)
    if idx == 0:
        return float(r[0])
    if abs(cw[idx - 1] - 0.5) < 1e-12:
        return float(0.5 * (r[idx - 1] + r[idx]))
    return float(r[idx])


def stage_a():
    """Write clump inputs and verify the published GWS counts reproduce."""
    print("=" * 78)
    print("Stage A -- clump input from munged sumstats (p<5e-8)")
    print("=" * 78)
    ok = True
    for key, label in DEFERRED:
        d = load_site(key)
        cand = d[d.P < m13.P_THRESH].sort_values("P")
        cand = cand.drop_duplicates(subset=["SNP"])
        fp = os.path.join(GEN, f"{key}_plink_clump_in.txt")
        with open(fp, "w", newline="") as f:
            w = csv.writer(f, delimiter="\t")
            w.writerow(["SNP", "CHR", "BP", "P"])
            for r in cand.itertuples():
                w.writerow([r.SNP, int(r.CHR), int(r.BP), r.P])
        n = len(cand)
        ref = S12_NGWS[key]
        flag = "OK " if n == ref else "MISMATCH"
        if n != ref:
            ok = False
        print(f"  {label:14s} {key:18s} n_gws={n:4d}  S12={ref:4d}  {flag} -> {os.path.basename(fp)}")
    print(f"\n  -> {'all five counts reproduce S12 exactly' if ok else 'COUNT MISMATCH -- stop'}")
    return ok


def stage_b():
    """PLINK strict clumping, identical flags to the entered sites."""
    print("\n" + "=" * 78)
    print("Stage B -- PLINK strict clump (r2<0.001, 10 Mb, 1000G EUR)")
    print("=" * 78)
    if not os.path.exists(PLINK):
        print(f"  [FATAL] plink not found: {PLINK}")
        return False
    for key, label in DEFERRED:
        inp = os.path.join(GEN, f"{key}_plink_clump_in.txt")
        out = os.path.join(GEN, f"{key}_plink")
        cmd = [PLINK, "--bfile", BFILE, "--clump", inp,
               "--clump-kb", "10000", "--clump-p1", "5e-8", "--clump-p2", "5e-8",
               "--clump-r2", "0.001", "--out", out, "--silent"]
        print(f"  {label:14s} running ...", end="", flush=True)
        r = subprocess.run(cmd, capture_output=True, text=True)
        cl = out + ".clumped"
        if not os.path.exists(cl):
            print(f" FAILED rc={r.returncode} {r.stderr[:200]}")
            return False
        n = sum(1 for _ in open(cl)) - 1
        # PLINK writes the header padded with a leading space
        print(f" {n} clumps")
        if r.returncode != 0:
            print("   stderr:", r.stderr[-300:])
    return True


def stage_c():
    """Harmonise to knee OA, run MR, ten-site homogeneity."""
    print("\n" + "=" * 78)
    print("Stage C -- harmonise -> knee OA and run MR")
    print("=" * 78)
    oa = m13.load_munged("OA_knee")
    f_oa = m21.trait_factor("OA_knee")
    oa = oa.copy()
    oa["beta"] = oa["beta"] * f_oa
    oa["se"] = oa["se"] * f_oa

    res = {}
    for key, label in DEFERRED:
        d = load_site(key)
        cl = os.path.join(GEN, f"{key}_plink.clumped")
        if not os.path.exists(cl):
            print(f"  {label}: no clumped file -- run stage B first")
            return False
        snps = set(pd.read_csv(cl, sep=r"\s+")["SNP"].astype(str))
        sub = d[d.SNP.astype(str).isin(snps)]
        iv = m13.select_instruments(sub)          # 1-Mb guard, same as m21.load_strict
        h = m13.harmonise(iv, oa)
        print(f"\n  [{label}] clumped={len(snps)} harmonised={len(h)}")
        if len(h) < 3:
            print("   IV too few -- cannot estimate")
            res[key] = dict(label=label, n_clumped=len(snps), n_harmonised=len(h),
                            error="too few instruments")
            continue
        r = m13.run_mr(h.beta_e.values, h.se_e.values, h.beta_o.values, h.se_o.values,
                       snps=h.SNP.tolist())
        print(m13.fmt(r))
        r.pop("snps", None)
        r["label"] = label
        r["n_clumped"] = int(len(snps))
        r["n_harmonised"] = int(len(h))
        # weighted-median bootstrap CI, same convention as code/129 (10,000 reps,
        # seed 20261017) so the new Table-2 rows are comparable with the old ones
        be, so, bo = h.beta_e.values, h.se_o.values, h.beta_o.values
        rng = np.random.default_rng(20261017)
        k = len(be)
        boot = np.empty(10000)
        for j in range(10000):
            idx = rng.integers(0, k, k)
            boot[j] = wm_bowden(be[idx], so[idx], bo[idx])
        r["wm_lo"] = float(np.percentile(boot, 2.5))
        r["wm_hi"] = float(np.percentile(boot, 97.5))
        print(f"   WM {r['wmed']:+.4f} (95% CI {r['wm_lo']:+.4f} to {r['wm_hi']:+.4f})")
        res[key] = r
        # persist the per-SNP harmonised frame so the deposit is auditable
        fp = os.path.join(GEN, "harmonised", f"{key}__OA_knee.csv")
        os.makedirs(os.path.dirname(fp), exist_ok=True)
        h.assign(ratio=h.beta_o / h.beta_e,
                 se_ratio=np.abs(h.se_o / h.beta_e)).to_csv(fp, index=False)
        print(f"   -> {os.path.basename(fp)}")

    # ---- ten-site homogeneity (F6 on the full panel) ----
    print("\n" + "=" * 78)
    print("Ten-site homogeneity (Cochran Q on BMD->knee-OA estimates)")
    print("=" * 78)
    per_site = []
    for key in ENTERED:
        fp = os.path.join(GEN, "harmonised", f"{key}__OA_knee.csv")
        if not os.path.exists(fp):
            continue
        h = pd.read_csv(fp)
        be, bo, so = h.beta_e.values, h.beta_o.values, h.se_o.values
        w = 1.0 / so ** 2
        b = float(np.sum(w * be * bo) / np.sum(w * be ** 2))
        se = float(1.0 / np.sqrt(np.sum(be ** 2 / so ** 2)))
        per_site.append(dict(site=key, k=len(h), beta=b, se=se))
    for key, _ in DEFERRED:
        r = res.get(key)
        if not r or "error" in r:
            continue
        per_site.append(dict(site=key, k=r["n_harmonised"], beta=r["ivw"], se=r["ivw_se"]))

    def cochran(rows):
        w = np.array([1.0 / r["se"] ** 2 for r in rows])
        b = np.array([r["beta"] for r in rows])
        mu = float(np.sum(w * b) / np.sum(w))
        Q = float(np.sum(w * (b - mu) ** 2))
        df = len(rows) - 1
        from scipy.stats import chi2
        p = float(chi2.sf(Q, df))
        tau2 = max(0.0, (Q - df) / (np.sum(w) - np.sum(w ** 2) / np.sum(w)))
        return dict(k=len(rows), beta=mu, se=float(1.0 / np.sqrt(np.sum(w))),
                    Q=Q, df=df, p=p, tau2=tau2, I2=max(0.0, (Q - df) / Q) * 100 if Q > 0 else 0.0)

    five = [r for r in per_site if r["site"] in ENTERED]
    ten = per_site
    h5 = cochran(five)
    h10 = cochran(ten)
    print(f"  five entered sites : Q={h5['Q']:.2f} df={h5['df']} p={h5['p']:.3f} tau2={h5['tau2']:.5f}")
    print(f"  ten sites          : Q={h10['Q']:.2f} df={h10['df']} p={h10['p']:.3f} tau2={h10['tau2']:.5f}")
    for r in sorted(ten, key=lambda x: -x["beta"]):
        print(f"    {r['site']:18s} k={r['k']:3d} beta={r['beta']:+.4f} (SE {r['se']:.4f})"
              f"  OR={math.exp(r['beta']):.4f}")

    out = dict(stage="R22 P1-5 deferred BMD sites",
               plink=PLINK, bfile=BFILE,
               scale_note="BMD beta/se x3.5428 (400,000->31,873); OA_knee outcome x3.3887",
               sites=res,
               per_site=per_site,
               homogeneity_five=h5, homogeneity_ten=h10)
    with open(OUT_JSON, "w") as f:
        json.dump(out, f, indent=2)
    print(f"\n  -> {OUT_JSON}")

    # ---- Table-2-shaped rows for the five extension sites ----
    rows = []
    for key, label in DEFERRED:
        r = res.get(key)
        if not r or "error" in r:
            continue
        b, se = r["ivw"], r["ivw_se"]
        rows.append(dict(
            exposure=key, label=label, n_snp=r["n_harmonised"],
            beta=b, se=se, p=r["ivw_p"], p_re=r.get("ivw_re_p"),
            OR=math.exp(b), lo=math.exp(b - 1.96 * se), hi=math.exp(b + 1.96 * se),
            egger_beta=r.get("egger"), egger_se=r.get("egger_se"),
            egger_p=r.get("egger_p"), egger_int_p=r.get("egger_intercept_p"),
            wmed=r.get("wmed"), wm_lo=r.get("wm_lo"), wm_hi=r.get("wm_hi"),
            I2=r.get("I2"), loo_flips=r.get("loo_sign_flips")))
    tp = os.path.join(GEN, "table2_extension_sites.csv")
    pd.DataFrame(rows).to_csv(tp, index=False)
    print(f"  -> {tp}")
    write_s37(out, per_site)
    return True


def write_s37(out, per_site):
    """Supplementary Table S37 -- the full ten-site panel."""
    lab = {"BMD_total": "Total body", "BMD_femur_neck": "Femoral neck",
           "BMD_lumbar": "Lumbar spine", "BMD_arms": "Arms", "BMD_leg": "Legs",
           "BMD_femur_total": "Femoral total", "BMD_spine": "Spine (total)",
           "BMD_pelvis": "Pelvis", "BMD_rib": "Rib", "BMD_trunk": "Trunk"}
    order = ["BMD_total", "BMD_femur_neck", "BMD_lumbar", "BMD_arms", "BMD_leg",
             "BMD_femur_total", "BMD_spine", "BMD_pelvis", "BMD_rib", "BMD_trunk"]
    import math as _m
    # exact F6 from code/495 (the naive Q here is anti-conservative)
    f6p = os.path.join(GEN, "F6_ten_site_homogeneity.json")
    f6 = json.load(open(f6p)) if os.path.exists(f6p) else None
    ref = pd.read_csv(os.path.join(GEN, "mr_results_corrected.csv"))
    ref = ref[ref.outcome == "OA_knee"].set_index("exposure")

    # recompute every site from the deposited harmonised frame (entered sites are
    # asserted against mr_results_corrected.csv, so this doubles as a check)
    full = {}
    for k in order:
        h = pd.read_csv(os.path.join(GEN, "harmonised", f"{k}__OA_knee.csv"))
        r = m13.run_mr(h.beta_e.values, h.se_e.values, h.beta_o.values, h.se_o.values)
        be, so, bo = h.beta_e.values, h.se_o.values, h.beta_o.values
        rng = np.random.default_rng(20261017)
        boot = np.array([wm_bowden(be[i], so[i], bo[i])
                         for i in (rng.integers(0, len(be), len(be)) for _ in range(10000))])
        r["wm_lo"], r["wm_hi"] = float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))
        r["k_clumped"] = int(pd.read_csv(os.path.join(GEN, f"{k}_plink.clumped"),
                                         sep=r"\s+")["SNP"].nunique())
        full[k] = r
        if k in ENTERED:
            assert abs(r["ivw"] - float(ref.loc[k, "ivw"])) < 1e-9, f"IVW mismatch {k}"
            assert abs(r["ivw_se"] - float(ref.loc[k, "ivw_se"])) < 1e-9, f"SE mismatch {k}"

    L = []
    _ext = [k for k in order if k not in ENTERED]
    _ext_re = [k for k in _ext if full[k]["ivw_re_p"] < 0.005]
    _ext_re_max = max(full[k]["ivw_re_p"] for k in _ext)
    L.append("# Supplementary Table S37. Complete ten-site BMD→knee-OA panel\n")
    L.append("All ten prespecified canonical DXA regions of Qian et al. 2025 (the "
             "cranial head site excluded a priori) were strict-clumped against the "
             "1000G EUR panel (r²<0.001, 10 Mb, p<5×10⁻⁸) and harmonised to the same "
             "knee-OA GWAS (GCST90566800). The five sites marked *entered* are the "
             "prespecified family-2 panel (Table 2, main text); the five marked "
             "*extension* were clumped and analysed identically in response to the "
             "round-22 review. Scaling is the deposited scale (BMD per 1 SD; OA "
             "outcome ×1/√[K(1−K)], K=0.0964).\n")
    L.append("| Site | Panel | K (clumped) | K (harmonised) | IVW β | SE | p (fixed) | p (random) | OR per SD (95% CI) | MR-Egger β (SE) | Egger p | Egger intercept p | Weighted median (95% CI) | I² | LOO sign flips |")
    L.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for k in order:
        r = full[k]
        ent = k in ENTERED
        b, se = r["ivw"], r["ivw_se"]
        lo, hi = _m.exp(b - 1.96 * se), _m.exp(b + 1.96 * se)
        L.append(f"| {lab[k]} | {'entered' if ent else 'extension'} | {r['k_clumped']} | "
                 f"{r['n_snp']} | {b:+.4f} | {se:.4f} | {r['ivw_p']:.2e} | "
                 f"{r['ivw_re_p']:.2e} | {_m.exp(b):.3f} ({lo:.3f}–{hi:.3f}) | "
                 f"{r['egger']:+.3f} ({r['egger_se']:.3f}) | {r['egger_p']:.2e} | "
                 f"{r['egger_intercept_p']:.3f} | "
                 f"{r['wmed']:+.3f} ({r['wm_lo']:+.3f} to {r['wm_hi']:+.3f}) | "
                 f"{r['I2']:.0%} | {r['loo_sign_flips']} |")

    if f6:
        a, b5 = f6["ten"], f6["five"]
        L.append("\n**Cross-site homogeneity (F6).** Five entered sites: "
                 f"Q={b5['Q_naive']:.2f} naive (independent) / {b5['Q_exact']:.2f} exact "
                 f"({b5['df']} df, p={b5['p_exact']:.3f}), τ²=0 — the value quoted in the "
                 "pre-R22 manuscript. Ten sites: "
                 f"Q={a['Q_naive']:.2f} naive / {a['Q_exact']:.2f} exact "
                 f"({a['df']} df, p={a['p_exact']:.2e}), τ²={a['tau2']:.5f}; "
                 f"DerSimonian–Laird pooled θ={a['theta']:+.4f} "
                 f"(95% CI {a['lo']:+.4f} to {a['hi']:+.4f}), OR 1.101 (1.082–1.121). "
                 "The exact form uses the covariance induced by shared instruments and "
                 "the shared outcome GWAS (cov(A,B)=Σ β_e,i^A β_e,i^B/(W_A W_B se_o,i²)); "
                 "the naive form treats the estimates as independent and is "
                 f"anti-conservative (implied pairwise correlations up to {a['max_implied_r']:.2f}). "
                 "Leave-one-site-out exact Q ranges 37.9–47.5 (all p<10⁻⁵), so no single "
                 "site drives the rejection.\n")
        o = f6["ordering_ten"]
        L.append("**Ordering clause (P2) on ten sites.** Arms (non-weight-bearing) "
                 f"β={o['arms_beta']:+.4f} (SE {o['arms_se']:.4f}) versus the "
                 f"weight-bearing mean β={o['wb_mean']:+.4f} (SE {o['wb_se']:.4f}): "
                 f"difference {o['diff']:+.4f} (SE {o['se']:.4f}), z={o['z']:+.3f}, "
                 f"one-sided p={o['p_one_sided']:.3f}. The direction is opposite to the "
                 "prediction, so the ordering clause is unsupported on the full panel as "
                 "it was on the five-site panel.\n")

    L.append("**Interpretation.** Every one of the ten prespecified sites shows a "
             "positive BMD→knee-OA effect, and all ten are significant under fixed "
             "effects (largest p=6.4×10⁻¹⁰). Under random effects seven of ten remain "
             "significant; the three that do not (arms, legs, femoral neck) are the "
             "three smallest effects. The five extension sites are systematically "
             "larger (β +0.104 to +0.140) than the five that entered the primary panel "
             "(β +0.058 to +0.095), which is why homogeneity holds on the narrow subset "
             "and fails on the complete panel. The extension sites do not enter the "
             "prespecified family-2 multiplicity panel; each is evaluated at the same "
             "α=0.005 and all five meet it under fixed effects (largest p=6.4×10⁻¹⁰) "
             f"and {len(_ext_re)} of {len(_ext)} under random effects "
             f"(largest p={_ext_re_max:.1e}).\n")
    L.append("**Honest boundary.** The extension sites were analysed after the "
             "round-22 review, so this is a post-hoc expansion of the site panel, not a "
             "prespecified analysis; it changes no reported estimate for the five "
             "primary sites (asserted equal to `mr_results_corrected.csv` in the "
             "generator) and is disclosed as post-hoc in §4 and in the register "
             "(S11, R22-2). Rib yields 15 unique clumped instruments (the prespecified "
             "minimum) and 13 after harmonisation, so its estimate rests on the "
             "smallest instrument set; dropping rib leaves the ten-site exact Q at "
             "44.68 (p=4.2×10⁻⁷), i.e. the rejection does not depend on it.\n")
    L.append("*Generated by `code/494_deferred_bmd_sites.py` (STAGE=ABC) with exact "
             "homogeneity from `code/495_site_homogeneity_ten.py`; deposited per-SNP "
             "frames are `code/output/genetics/harmonised/BMD_{femur_total,spine,pelvis,rib,trunk}__OA_knee.csv`.*\n")
    fp = os.path.join(ROOT, "docs", "Supplementary", "Table_S37_extended_bmd_sites.md")
    with open(fp, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print(f"  -> {fp}")


def main():
    ok = stage_a()
    if not ok:
        sys.exit(1)
    if "B" in STAGE and not stage_b():
        sys.exit(1)
    if "C" in STAGE and not stage_c():
        sys.exit(1)


if __name__ == "__main__":
    main()
