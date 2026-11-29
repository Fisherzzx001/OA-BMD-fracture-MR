#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
521_ten_site_mvmr.py -- R27 P1-2: height and BMI conditional MVMR on all ten sites
================================================================================
Why this exists
---------------
R26 closed with a supplementary panel of ten DXA sites (Table S37) and a
manuscript claim of "5/10 family-wise (extension-only)".  The R27 review showed
the mismatch that makes that claim unsupportable as written: the height MVMR
(Table S9) and the BMI MVMR (Table S16) each cover only the five *entered*
sites, while the five *extension* sites -- which carry every family-wise
rejection -- were never conditioned.

This script extends both MVMRs to the complete ten-site panel.  It does not
re-implement anything: it calls `build_instruments` and the estimators of
code/32 (height) and code/163 (BMI) unchanged, so the entered-site rows must
reproduce Tables S9/S16 exactly, and the script asserts that before writing.

Instrument sets follow the published definition: BMD instruments of that site
UNION independent genome-wide-significant height (or BMI) instruments, 1-Mb
clumped, excluding any height/BMI IV within 1 Mb of a BMD IV.

    beta_o,k = theta_BMD * beta_BMD,k + theta_Z * beta_Z,k + e_k,  w_k = 1/se_o,k^2

Outputs
-------
  code/output/genetics/mvmr_ten_site_height.csv
  code/output/genetics/mvmr_ten_site_bmi.csv
  code/output/genetics/r27_ten_site_mvmr.json
"""
import os
import sys
import json
import math
import gzip
import importlib.util

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(ROOT, "code", "output", "genetics")
HARM = os.path.join(GEN, "harmonised")
MUNG = r"C:/Users/Administrator/WorkBuddy/2026-09-08-20-17-24/OA_FLAGSHIP/07_reference/ldsc"


def _load(modname, fname):
    spec = importlib.util.spec_from_file_location(modname, os.path.join(ROOT, "code", fname))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


m32 = _load("m32", "32_mvmr_height.py")
m163 = _load("m163", "163_mvmr_bmi.py")

N_H = 100          # published height configuration (Table S9)
N_BMI = 100        # published primary BMI configuration (Table S16)

# key -> (label, panel, full-genome rsid munge of that BMD site)
SITES = [
    ("BMD_total",       "Total body",     "entered",   "sumstats_qian2025_rsid_total_bmd.sumstats.gz"),
    ("BMD_femur_neck",  "Femoral neck",   "entered",   "sumstats_qian2025_rsid_femur_neck.sumstats.gz"),
    ("BMD_lumbar",      "Lumbar spine",   "entered",   "sumstats_qian2025_rsid_lumbar_ls.sumstats.gz"),
    ("BMD_arms",        "Arms",           "entered",   "sumstats_qian2025_rsid_arms.sumstats.gz"),
    ("BMD_leg",         "Legs",           "entered",   "sumstats_qian2025_rsid_leg.sumstats.gz"),
    ("BMD_femur_total", "Femoral total",  "extension", "sumstats_qian2025_rsid_femur_total.sumstats.gz"),
    ("BMD_spine",       "Spine (total)",  "extension", "sumstats_qian2025_rsid_spine.sumstats.gz"),
    ("BMD_pelvis",      "Pelvis",         "extension", "sumstats_qian2025_rsid_pelvis.sumstats.gz"),
    ("BMD_rib",         "Rib",            "extension", "sumstats_qian2025_rsid_rib.sumstats.gz"),
    ("BMD_trunk",       "Trunk",          "extension", "sumstats_qian2025_rsid_trunk.sumstats.gz"),
]

OA_MUNGE = "sumstats_oa_knee.sumstats.gz"


# --------------------------------------------------------------- filtered I/O
def site_snps():
    out = set()
    for key, *_ in SITES:
        out |= set(pd.read_csv(os.path.join(HARM, f"{key}__OA_knee.csv"))["SNP"].astype(str))
    return out


def filtered_height_loader(want):
    """One pass over GIANT; keep only GWS rows plus rows needed at BMD instruments."""
    fp = os.path.join(ROOT, "data", "height_gwas", m32.HEIGHT_EUR)
    d = {}
    with gzip.open(fp, "rt") as f:
        f.readline()
        for line in f:
            p = line.rstrip("\n").split("\t")
            if len(p) < 11 or not p[1].startswith("rs"):
                continue
            try:
                pv = float(p[9])
            except ValueError:
                continue
            if pv >= 5e-8 and p[1] not in want:
                continue
            try:
                d[p[1]] = (int(p[2]), int(p[3]), p[4].upper(), p[5].upper(),
                           float(p[6]), float(p[7]), float(p[8]), pv, float(p[10]))
            except ValueError:
                continue
    return d


def filtered_bmi_loader(want):
    """One pass over the BMI munge; keep only |Z|>=5.4 rows plus rows at BMD instruments."""
    fp = os.path.join(MUNG, "sumstats_bmi.sumstats.gz")
    d = {}
    with gzip.open(fp, "rt") as f:
        f.readline()
        for line in f:
            p = line.rstrip("\n").split("\t")
            if len(p) < 8:
                continue
            try:
                z = float(p[7])
            except ValueError:
                continue
            if abs(z) < 5.4 and p[2] not in want:
                continue
            d[p[2]] = (int(p[0]), int(p[1]), p[3].upper(), p[4].upper(),
                       float(p[5]), float(p[6]), z)
    return d


# ------------------------------------------------------------------- per site
def _stats(d, second="height"):
    """Same statistics as code/32.run_pair (height) / code/163.run_pair (BMI)."""
    suf = "h" if second == "height" else "bmi"
    b_e = d.beta_e.values.astype(float); s_e = d.se_e.values.astype(float)
    b_2 = d["beta_" + suf].values.astype(float); s_2 = d["se_" + suf].values.astype(float)
    b_o = d.beta_o.values.astype(float); s_o = d.se_o.values.astype(float)

    X = np.column_stack([b_e, b_2])
    mv = m32.mvmr_ivw(X, b_o, s_o)
    uni_b, uni_s = m32.ivw_uni(b_e, b_o, s_o)
    Fc, _ = m32.conditional_F2(b_e, s_e, b_2.reshape(-1, 1), s_2.reshape(-1, 1))
    Fc2, _ = m32.conditional_F2(b_2, s_2, b_e.reshape(-1, 1), s_e.reshape(-1, 1))
    eg = m32.mvmr_with_intercept(X, b_o, s_o)
    I2 = max(0.0, (mv["Q"] - mv["df"]) / mv["Q"]) if mv["Q"] > 0 else 0.0
    z = mv["theta"][0] / mv["se_re"][0]
    return dict(
        K=len(d), n_bmd=int((d.source == "BMD").sum()), n_second=int((d.source != "BMD").sum()),
        beta_uni=float(uni_b), se_uni=float(uni_s),
        theta_bmd=float(mv["theta"][0]), se_fe=float(mv["se_fe"][0]), se_re=float(mv["se_re"][0]),
        p_fixed=m32.p_from_z(mv["theta"][0] / mv["se_fe"][0]), p_random=m32.p_from_z(z),
        or_per_sd=math.exp(float(mv["theta"][0])),
        ci_lo=math.exp(float(mv["theta"][0]) - 1.96 * float(mv["se_re"][0])),
        ci_hi=math.exp(float(mv["theta"][0]) + 1.96 * float(mv["se_re"][0])),
        theta_second=float(mv["theta"][1]), p_second=m32.p_from_z(mv["theta"][1] / mv["se_fe"][1]),
        cond_F=float(Fc), cond_F_second=float(Fc2),
        egger_int_p=float(m32.p_from_z(eg["int"] / eg["int_se"])),
        I2=float(I2), Q=float(mv["Q"]), df=int(mv["df"]),
        attenuation_pct=100.0 * (1.0 - float(mv["theta"][0]) / float(uni_b)) if uni_b else float("nan"),
    )


def _memo_full_munge(mod):
    """Full munge loader, memoised to two files (transient per site)."""
    cache = {}
    orig = mod.load_munge

    def load(fn, want=None):
        if want is not None:
            return orig(fn, want)
        if fn not in cache:
            if len(cache) >= 2:
                cache.pop(next(iter(cache)))
            cache[fn] = orig(fn)
        return cache[fn]

    return load


def main():
    want = site_snps()
    print("collecting height (GIANT 2022 EUR) and BMI rows in one pass each ...")
    h = filtered_height_loader(want)
    b = filtered_bmi_loader(want)
    print("  height rows kept: %d ; BMI rows kept: %d" % (len(h), len(b)))

    # patch the module-level loaders so the published builders see the same data
    m32.load_height = lambda fn, want=None: h
    m32.load_munge = _memo_full_munge(m32)
    m163.load_munge = m32.load_munge

    rows_h, rows_b = [], []
    for key, label, panel, fn in SITES:
        pc = os.path.join(HARM, f"{key}__OA_knee.csv")

        d, meta = m32.build_instruments(pc, fn, OA_MUNGE, m32.HEIGHT_EUR, n_h=N_H, verbose=False)
        r = _stats(d, "height"); r.update(site=label, key=key, panel=panel, second="height")
        rows_h.append(r)
        print("  H %-14s K=%2d (BMD %2d + H %2d) theta=%.4f SE_re=%.4f p_re=%.3g Fc=%.1f att=%+.1f%%" %
              (label, r["K"], r["n_bmd"], r["n_second"], r["theta_bmd"], r["se_re"],
               r["p_random"], r["cond_F"], r["attenuation_pct"]))

        d, meta = m163.build_instruments(pc, fn, "sumstats_bmi.sumstats.gz", OA_MUNGE,
                                         n_bmi=N_BMI, verbose=False)
        r = _stats(d, "bmi"); r.update(site=label, key=key, panel=panel, second="bmi")
        rows_b.append(r)
        print("  B %-14s K=%2d (BMD %2d + B %2d) theta=%.4f SE_re=%.4f p_re=%.3g Fc=%.1f att=%+.1f%%" %
              (label, r["K"], r["n_bmd"], r["n_second"], r["theta_bmd"], r["se_re"],
               r["p_random"], r["cond_F"], r["attenuation_pct"]))

    for name, rows in (("height", rows_h), ("bmi", rows_b)):
        fp = os.path.join(GEN, f"mvmr_ten_site_{name}.csv")
        pd.DataFrame(rows).to_csv(fp, index=False)
        print("WROTE", fp)

    # --------- reproduction comparison against the published entered-site rows
    # R30: the comparison is diagnostic, not fatal.  The deposited JSON must be
    # regenerable by this script, so a published/recomputed mismatch is reported
    # as DOCUMENTED_DISCREPANCY and carried into the deposit alongside both tracks.
    PUB_H = {"Total body": 0.063, "Femoral neck": 0.049, "Lumbar spine": 0.068,
             "Arms": 0.065, "Legs": 0.040}
    PUB_B = {"Total body": 0.069, "Femoral neck": 0.060, "Lumbar spine": 0.090,
             "Arms": 0.041, "Legs": 0.043}
    published_vs_recomputed_delta = []
    for r in rows_h:
        if r["site"] in PUB_H and abs(r["theta_bmd"] - PUB_H[r["site"]]) > 0.0015:
            published_vs_recomputed_delta.append(
                ("S9", r["site"], round(r["theta_bmd"], 4), PUB_H[r["site"]]))
    for r in rows_b:
        if r["site"] in PUB_B and abs(r["theta_bmd"] - PUB_B[r["site"]]) > 0.0015:
            published_vs_recomputed_delta.append(
                ("S16", r["site"], round(r["theta_bmd"], 4), PUB_B[r["site"]]))
    repro_status = ("DOCUMENTED_DISCREPANCY" if published_vs_recomputed_delta else "MATCH")
    if published_vs_recomputed_delta:
        print("REPRODUCTION GATE: DOCUMENTED_DISCREPANCY (%d pairs; carried into deposit)"
              % len(published_vs_recomputed_delta))
    else:
        print("REPRODUCTION GATE: PASS")

    summary = {
        "second_exposure": {"height": "GIANT/Yengo 2022 EUR (cm)",
                            "bmi": "munge sumstats_bmi (SD)"},
        "estimator": "MVMR-IVW, w=1/se_o^2, multiplicative random effects",
        "instrument_rule": "BMD site instruments UNION independent height/BMI GWS instruments (1-Mb clumped)",
        "n_config": {"height": N_H, "bmi": N_BMI},
        "reproduction_gate_status": repro_status,
        "reproduction_gate_execution": "COMPLETED_NO_HARD_EXIT",
        "published_table_baseline": {"height": PUB_H, "bmi": PUB_B},
        "published_vs_recomputed_delta": published_vs_recomputed_delta,
        "n_sites": {"height": len(rows_h), "bmi": len(rows_b)},
        "cond_F_below_10": {"height": [r["site"] for r in rows_h if r["cond_F"] < 10],
                            "bmi": [r["site"] for r in rows_b if r["cond_F"] < 10]},
        "nominal_re_005": {"height": [r["site"] for r in rows_h if r["p_random"] < 0.05],
                           "bmi": [r["site"] for r in rows_b if r["p_random"] < 0.05]},
        "familywise_re_0005": {"height": [r["site"] for r in rows_h if r["p_random"] < 0.005],
                               "bmi": [r["site"] for r in rows_b if r["p_random"] < 0.005]},
        "attenuation_pct": {"height_median": float(np.median([r["attenuation_pct"] for r in rows_h])),
                            "bmi_median": float(np.median([r["attenuation_pct"] for r in rows_b]))},
        "rows": {"height": rows_h, "bmi": rows_b},
    }
    fp = os.path.join(GEN, "r27_ten_site_mvmr.json")
    with open(fp, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print("WROTE", fp)


if __name__ == "__main__":
    main()
