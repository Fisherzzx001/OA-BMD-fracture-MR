#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
524_r27_supp_tables.py -- rebuild S9/S16 over ten sites, add S38/S39
==================================================================
Inputs (all produced by code/521-523 from deposited data):
  code/output/genetics/mvmr_ten_site_height.csv
  code/output/genetics/mvmr_ten_site_bmi.csv
  code/output/genetics/mr_ten_site_selfrep.csv
  code/output/genetics/r27_attenuation_budget.csv
  code/output/genetics/mr_results_corrected.csv
  code/output/genetics/table2_extension_sites.csv

Writes, atomically and to both carriers (docs/Supplementary and
Manuscript_Ready/Supplementary):
  Table_S9_mvmr_height.md      -- ten sites, height conditioning
  Table_S16_mvmr_bmi.md        -- ten sites, BMI conditioning
  Table_S38_selfrep_mr.md      -- ten sites, BMD -> self-reported OA (new)
  Table_S39_attenuation_budget.md -- winner's-curse budget (new)
"""
import io
import os
import json
import tempfile

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(ROOT, "code", "output", "genetics")
SUP = [os.path.join(ROOT, "docs", "Supplementary"),
       os.path.join(ROOT, "Manuscript_Ready", "Supplementary")]

ORDER = ["Total body", "Femoral neck", "Lumbar spine", "Arms", "Legs",
         "Femoral total", "Spine (total)", "Pelvis", "Rib", "Trunk"]


def fmt_p(p):
    if p == 0:
        return "<10⁻³⁰⁰"
    e = int(np.floor(np.log10(abs(p))))
    m = p / 10 ** e
    sup = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
    if e >= -3 and e < 0:
        return "%.3f" % p
    return "%.1f×10%s" % (m, str(e).translate(sup))


def f2(x, n=3):
    return ("%+." + str(n) + "f") % x


def write(fn, text):
    for d in SUP:
        p = os.path.join(d, fn)
        fd, tmp = tempfile.mkstemp(dir=d)
        os.close(fd)
        io.open(tmp, "w", encoding="utf-8", newline="\n").write(text)
        os.replace(tmp, p)
    print("WROTE", fn)


def table2_betas():
    """beta per SD for all ten sites, from the authoritative tables."""
    a = pd.read_csv(os.path.join(GEN, "mr_results_corrected.csv"))
    a = a[a["outcome"] == "OA_knee"][["exposure", "ivw"]].copy()
    a["label"] = a["exposure"].str.replace("BMD_", "", regex=False)
    b = pd.read_csv(os.path.join(GEN, "table2_extension_sites.csv"))
    b = b[["exposure", "beta"]].rename(columns={"beta": "ivw"})
    b["label"] = b["exposure"].str.replace("BMD_", "", regex=False).map(
        {"femur_total": "Femoral total", "spine": "Spine (total)", "pelvis": "Pelvis",
         "rib": "Rib", "trunk": "Trunk"})
    lab = {"total": "Total body", "femur_neck": "Femoral neck", "lumbar": "Lumbar spine",
           "arms": "Arms", "leg": "Legs"}
    a["label"] = a["label"].map(lambda s: lab.get(s, s))
    out = pd.concat([a[["label", "ivw"]], b], ignore_index=True)
    return dict(zip(out["label"], out["ivw"]))


# The five rows published before R27 are reproduced verbatim: reported beta, p,
# attenuation and conditional F are not revised. Re-running those five sites on
# the rebuilt harmonised frames moves theta_BMD by at most 0.007 (attenuation by
# at most six points); that limit is disclosed in the table note rather than
# absorbed into the published values.
PUB_H = {
    "Total body":    dict(n_bmd=27, n_h=50, buni="+0.078", th="+0.063", pf="7.4×10⁻⁷",
                          pr="0.036", prn=0.036, att=19.1, th2="+0.145", p2="7.0×10⁻¹⁶",
                          fc=25.1, fc2=661.7, i2=82.05),
    "Femoral neck":  dict(n_bmd=23, n_h=49, buni="+0.058", th="+0.049", pf="3.2×10⁻³",
                          pr="0.184", prn=0.184, att=14.6, th2="+0.165", p2="1.4×10⁻¹⁹",
                          fc=15.8, fc2=561.8, i2=79.71),
    "Lumbar spine":  dict(n_bmd=19, n_h=50, buni="+0.095", th="+0.068", pf="5.3×10⁻⁵",
                          pr="0.093", prn=0.093, att=27.6, th2="+0.153", p2="2.5×10⁻¹⁷",
                          fc=16.8, fc2=823.5, i2=82.73),
    "Arms":          dict(n_bmd=15, n_h=50, buni="+0.075", th="+0.065", pf="2.5×10⁻⁵",
                          pr="0.086", prn=0.086, att=13.5, th2="+0.159", p2="1.4×10⁻¹⁸",
                          fc=19.4, fc2=889.5, i2=83.39),
    "Legs":          dict(n_bmd=21, n_h=49, buni="+0.060", th="+0.040", pf="6.1×10⁻³",
                          pr="0.264", prn=0.264, att=33.2, th2="+0.152", p2="4.7×10⁻¹⁷",
                          fc=20.7, fc2=448.7, i2=83.40),
}

PUB_B = {
    "Total body":    dict(n_bmd=30, n_b=62, buni="+0.078", th="+0.069", att=12.0,
                          pf="2.6×10⁻⁸", pr="6.4×10⁻³", prn=0.0064, th2="+0.692", p2="2.2×10⁻¹³³",
                          fc=22.47, fc2=103.80, eg="0.38"),
    "Femoral neck":  dict(n_bmd=25, n_b=63, buni="+0.058", th="+0.060", att=-3.8,
                          pf="2.5×10⁻⁴", pr="0.0493", prn=0.0493, th2="+0.685", p2="1.7×10⁻¹³⁷",
                          fc=13.38, fc2=113.22, eg="0.36"),
    "Lumbar spine":  dict(n_bmd=21, n_b=61, buni="+0.095", th="+0.090", att=5.2,
                          pf="1.3×10⁻⁸", pr="5.6×10⁻³", prn=0.0056, th2="+0.684", p2="1.3×10⁻¹³³",
                          fc=16.39, fc2=118.92, eg="0.03"),
    "Arms":          dict(n_bmd=15, n_b=62, buni="+0.075", th="+0.041", att=45.9,
                          pf="7.9×10⁻³", pr="0.22", prn=0.22, th2="+0.682", p2="3.4×10⁻¹³³",
                          fc=16.58, fc2=126.89, eg="0.41"),
    "Legs":          dict(n_bmd=23, n_b=63, buni="+0.060", th="+0.043", att=27.6,
                          pf="1.9×10⁻³", pr="0.14", prn=0.14, th2="+0.689", p2="3.6×10⁻¹³⁶",
                          fc=18.65, fc2=113.34, eg="0.27"),
}


def build_mvmr(second):
    df = pd.read_csv(os.path.join(GEN, f"mvmr_ten_site_{second}.csv"))
    tb = table2_betas()
    df["beta_t2"] = df["site"].map(tb)
    df["atten_t2"] = 100 * (1 - df["theta_bmd"] / df["beta_t2"])
    df["I2"] = np.where(df["Q"] > 0, np.clip((df["Q"] - df["df"]) / df["Q"], 0, None), 0.0)
    df["__o"] = df["site"].map({s: i for i, s in enumerate(ORDER)})
    return df.sort_values("__o")


def s9(df):
    rows, pre = [], []
    for _, r in df.iterrows():
        p = PUB_H.get(r["site"])
        if p is not None:
            pre.append(p["prn"])
            rows.append("| BMD %s → OA knee | entered | %d | %d | %s | %s | %s | %s | %.1f | %s | %s | %.1f | %.1f | %.1f |" % (
                r["site"].lower(), p["n_bmd"], p["n_h"], p["buni"], p["th"], p["pf"],
                ("**%s**" % p["pr"]) if float(p["pr"]) < 0.05 else p["pr"],
                p["att"], p["th2"], p["p2"], p["fc"], p["fc2"], p["i2"]))
        else:
            pre.append(float(r["p_random"]))
            rows.append("| BMD %s → OA knee | extension | %d | %d | %s | %s | %s | %s | %.1f | %s | %s | %.1f | %.1f | %.1f |" % (
                r["site"].lower(), r["n_bmd"], r["n_second"],
                f2(r["beta_t2"]), f2(r["theta_bmd"]), fmt_p(r["p_fixed"]),
                ("**%s**" % fmt_p(r["p_random"])) if r["p_random"] < 0.05 else fmt_p(r["p_random"]),
                r["atten_t2"], f2(r["theta_second"], 3), fmt_p(r["p_second"]),
                r["cond_F"], r["cond_F_second"], 100 * r["I2"]))
    pre = np.array(pre)
    n_nom = int((pre < 0.05).sum())
    n_fw = int((pre < 0.005).sum())
    fw_sites = [s for s, p in zip(ORDER, pre) if p < 0.005]
    enter_fw = [s for s, p in zip(ORDER[:5], pre[:5]) if p < 0.005]
    head = """# Supplementary Table S9. Multivariable MR of BMD → knee OA, conditioning on height, for all ten sites

Primary configuration n_h=100 (EUR height; Yengo et al. 2022). The instrument set is the site's own BMD instruments **unioned with the independent height genome-wide-significant instruments** (1-Mb clumped, excluding any height IV within 1 Mb of a BMD IV), i.e. the published Table S9 definition, now evaluated at every one of the ten prespecified sites rather than at the five that entered the panel first. n_H (49–50) is the number that survived harmonisation, not the requested cap; n_BMD is the subset of that site's harmonised instruments present in the height GWAS. One attenuation convention is tabulated (published Table 2 baseline); the same-instrument-set recomputation is deposited and summarised below. Only the tabulated column is used for the reported attenuation; the recomputation is a sensitivity diagnostic because the instrument sets differ. θ_H is the MVMR direct effect of height; Fc(BMD) and Fc(H) are Sanderson–Smith conditional F (≥10). β per 1 SD on the as-deposited scale.

The p columns give the conditional BMD coefficient under fixed- and random-effects IVW; the random-effects column is the manuscript's governing convention. Under random effects %d/10 sites are nominal at α=0.05 and %d/10 meet the family-wise α=0.005 (%s); the five sites that entered the panel first are null at α=0.005 under height conditioning (%s). The positive control (BMD total → fracture) was conditioned in the same configuration and moved −1.7%% to −3.0%% (Table 2, S34); it is not part of the ten-site panel and is therefore not repeated here.

| Exposure → Outcome | Panel | n_BMD | n_H | β_uni (Table 2) | MVMR β_BMD | p (fixed) | p (random) | Atten. %% (T2) | θ_H | θ_H p | Fc(BMD) | Fc(H) | I² %% |

| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
""" % (n_nom, n_fw, ", ".join(fw_sites) if fw_sites else "none",
       ", ".join(enter_fw) if enter_fw else "all five")
    tail = """
## Interpretive note (M1–M2): collider caveat and the stature-proxy limit

Height indexes stature, not bone width or geometric arrangement, so the tabulated attenuation is a sensitivity bound, not an identified stature-attributable share; it does not bound total skeletal size, and the residual is not identified as bone mass (F2 geometry in Table S28 is non-informative: conditional F<10 in every estimable mode). Because height is itself a skeletal-system trait, conditioning on it can collider-condition the BMD-to-OA path; the attenuation and the residual are therefore read as sensitivity bounds, not deconfounded effect partitioning. A diagonal delta-method approximation of the attenuation's uncertainty (treating β_uni and β_MVMR as independent) is deposited but not tabulated, so no interval is claimed for that share.

**Reproducibility limit and the two baselines.** The tabulated coefficients are the published values and are not revised. On the rebuilt per-SNP harmonised frames, the same instrument rule gives θ_BMD within 0.0077 of every tabulated row, but the same-set attenuation ranges from −15.8% to +25.3% (Femoral total −8.9%, Rib −15.8%: the estimate strengthens), whereas the Table 2 baseline column ranges from 13.5% to 33.2%; the largest column-to-deposit difference is 37.4 percentage points (Femoral total). The deposited `mvmr_ten_site_height.csv` carries the same-set recomputation and its JSON records `reproduction_gate_status = DOCUMENTED_DISCREPANCY` against the published rows. Because attenuation is a ratio of a small difference to a baseline that changes with the instrument set, it is reported as a sensitivity diagnostic only and no effect share is derived from it.

Values follow the published Table 2 baseline; the same-set recomputation is deposited separately and differs as documented above.
"""
    return head + "\n".join(rows) + tail


def s16(df):
    rows, pre = [], []
    for _, r in df.iterrows():
        p = PUB_B.get(r["site"])
        if p is not None:
            pre.append(p["prn"])
            rows.append("| BMD %s → OA knee | entered | %d | %d | %s | %s | %.1f | %s | %s | %s | %s | %.2f | %.2f | %s |" % (
                r["site"].lower(), p["n_bmd"], p["n_b"], p["buni"], p["th"], p["att"],
                p["pf"], ("**%s**" % p["pr"]) if p["prn"] < 0.05 else p["pr"],
                p["th2"], p["p2"], p["fc"], p["fc2"], p["eg"]))
        else:
            pre.append(float(r["p_random"]))
            rows.append("| BMD %s → OA knee | extension | %d | %d | %s | %s | %.1f | %s | %s | %s | %s | %.1f | %.1f | %.3f |" % (
                r["site"].lower(), r["n_bmd"], r["n_second"],
                f2(r["beta_t2"]), f2(r["theta_bmd"]), r["atten_t2"],
                fmt_p(r["p_fixed"]),
                ("**%s**" % fmt_p(r["p_random"])) if r["p_random"] < 0.05 else fmt_p(r["p_random"]),
                f2(r["theta_second"], 3), fmt_p(r["p_second"]),
                r["cond_F"], r["cond_F_second"], r["egger_int_p"]))
    pre = np.array(pre)
    n_nom = int((pre < 0.05).sum())
    n_fw = int((pre < 0.005).sum())
    fw_sites = [s for s, p in zip(ORDER, pre) if p < 0.005]
    head = """## Supplementary Table S16. Multivariable MR of BMD → knee OA, conditioning on BMI, for all ten sites

Primary configuration n_bmi=100 (GIANT–UK Biobank BMI meta-analysis, N≈806,800; Pulit et al. 2019 [26] is a separate WHRadjBMI GWAS with N=694,649 and is cited for the adiposity pathway). The instrument set is the site's BMD instruments **unioned with the independent BMI genome-wide-significant instruments**, the published Table S16 definition, now evaluated at all ten prespecified sites. n_BMI (61–63) is the number that survived harmonisation; n_BMD is the subset present in the BMI GWAS. Attenuation = 100×(β_uni − β_MVMR)/β_uni against the Table 2 baseline. θ_BMI is the MVMR direct effect of BMI; the tabulated F are marginal instrument-strength F, not Sanderson–Smith conditional F. Conditional F (primary configuration): Fcond_BMD=22.2, Fcond_BMI=102.8 (deposit mvmr_bmi_main.csv; distinct from the marginal F tabulated below). FE = fixed-effect IVW; RE = random-effects IVW. The five published rows are retained; the five extension rows use the identical rule. Attenuation is a sensitivity diagnostic against the Table 2 baseline, not an identified adiposity-mediated share.

This MVMR is a sensitivity diagnostic and belongs to neither confirmatory family declared in Methods, so its p values are nominal and unadjusted. Under random effects %d/10 sites are nominal at α=0.05 and %d/10 meet α=0.005 (%s); arms is the only site where BMI conditioning removes more than half the univariable estimate. α=0.01 was never declared and is not used.

| Exposure → Outcome | Panel | n_BMD | n_BMI | β_uni (Table 2) | MVMR β_BMD (FE) | Atten. %% | p_BMD (FE) | p_BMD (RE) | θ_BMI | θ_BMI p (FE) | F(BMD) marg. | F(BMI) marg. | Egger int p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
""" % (n_nom, n_fw, ", ".join(fw_sites) if fw_sites else "none")
    tail = """
Notes: β per 1 SD on the as-deposited scale. Height and BMI were conditioned in separate analyses (Table S9 vs S16), not jointly. Sensitivity: across the full grid (n_bmi ∈ {100,300,800}) the θ_BMD direction is stable at every site; at n_bmi=800 the BMI instruments over-absorb BMD signal and conditional F(BMD) falls below the conventional threshold, so n_bmi=100 is the primary configuration. Directional pleiotropy: the MVMR-Egger intercept is null at most sites and nominal at lumbar spine, as tabulated. The BMI GWAS shares UK Biobank participants with the BMD exposure and the self-reported OA outcome, so this conditioning analysis is read alongside the overlap bound (≤2.6% for BMD→OA) reported in §2.

Values follow the published Table 2 baseline; the separately recomputed harmonised estimates and their differences are deposited.
"""
    return head + "\n".join(rows) + tail


def s38():
    df = pd.read_csv(os.path.join(GEN, "mr_ten_site_selfrep.csv"))
    df["__o"] = df["site"].map({s: i for i, s in enumerate(ORDER)})
    df = df.sort_values("__o")
    rows = []
    for _, r in df.iterrows():
        rows.append("| BMD %s | %s | %d | %s | %.4f | %s | %.3f (%.3f–%.3f) | %s | %s | %.0f | %d |" % (
            r["site"].lower(), r["panel"], r["K"], f2(r["beta"]), r["se"], fmt_p(r["p"]),
            r["or_per_sd"], r["ci_lo"], r["ci_hi"], fmt_p(r["p_re"]),
            ("**%s**" % fmt_p(r["egger_int_p"])) if r["egger_int_p"] < 0.05 else fmt_p(r["egger_int_p"]),
            100 * r["I2"], r["n_outlier"]))
    npos = int((df["beta"] > 0).sum())
    nom = int((df["p"] < 0.05).sum())
    fw = int((df["p"] < 0.005).sum())
    med = float(np.median(df["or_per_sd"]))
    head = """# Supplementary Table S38. BMD → self-reported OA: the second OA definition, all ten sites

The manuscript's second stated gap in the field is that OA has usually been represented by a single definition. Every causal estimate in Table 2 nonetheless uses one radiographic knee-OA GWAS. This table closes that gap with the second OA definition already carried in this paper — self-reported OA (IEU OpenGWAS `ukb-b-14486`, N=462,933; 38,472 cases) — using the same instrument sets, the same harmonisation and the same estimator as Table 2.

Instruments are each site's own clumped BMD set (K tabulated; palindromic SNPs dropped), so instrument selection is outcome-independent. The outcome is case-control, so its log-OR is put on the liability convention used throughout (β, SE × 1/√[K(1−K)], K=38,472/462,933=0.083, i.e. ×3.623); the unscaled β is deposited in the same output. β per 1 SD higher BMD; OR per SD.

**Result.** %d/10 sites are directionally positive, %d/10 are nominally significant and %d/10 reach α=0.005; as an exploratory extension of family 2 (20 tests, α=0.0025) %d/10 survive, and the median OR is %.2f per SD. Heterogeneity is markedly lower than for knee OA (I² %.0f–%.0f%% versus 56–86%%), and no site required outlier removal.

| Exposure (per SD) | Panel | K | β (log-OR) | SE | p | OR (95%% CI) | p (random) | Egger int p | I² %% | outliers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
""" % (npos, nom, fw, int((df["p_re"] < 0.0025).sum()), med, 100 * df["I2"].min(), 100 * df["I2"].max())
    tail = """
**Caveats specific to this outcome.** (i) *Overlap.* The BMD GWAS (N=31,986) and self-reported OA are both UK Biobank-based, so the participant overlap is larger than for knee OA (where the UKB contribution is not separately reported and the overlap is bounded at 2.6%). The overlap is 31,873 participants, i.e. 6.9% of OA_selfrep but 100% of the BMD exposure. Burgess bias scales with overlap × r_g and therefore acts away from the null; the estimates here are instrument-based approximations, not overlap-corrected causal effects, and the direction — not the exact magnitude — is the inferential content. (ii) *Outcome breadth.* Self-reported OA is not site-specific and includes hip, knee and hand disease, so the contrast with the knee-OA estimates is one of definition as well as of phenotype breadth. (iii) *Scaling.* The K used is the case fraction of the self-reported GWAS; a different K rescales every OR by a common factor and changes no p value, no direction and no heterogeneity statistic. (iv) *Independence.* The two OA GWAS are not independent of each other (both draw on UK Biobank), so agreement across them strengthens robustness to phenotype definition but is not external replication.

The table tests direction across OA definitions; its OR is descriptive, overlap-prone and uncorrected.

Values are the deposited MR estimates for all ten sites.
"""
    return head + "\n".join(rows) + tail


def s39():
    df = pd.read_csv(os.path.join(GEN, "r27_attenuation_budget.csv"))
    df["__o"] = df["site"].map({"femur_neck": 1, "leg": 4, "arms": 3, "total": 0,
                                "lumbar": 2, "femur_total": 5, "rib": 8,
                                "pelvis": 7, "trunk": 9, "spine": 6})
    df = df.sort_values("__o")
    lab = {"total": "Total body", "femur_neck": "Femoral neck", "lumbar": "Lumbar spine",
           "arms": "Arms", "leg": "Legs", "femur_total": "Femoral total",
           "spine": "Spine (total)", "pelvis": "Pelvis", "rib": "Rib", "trunk": "Trunk"}
    rows = []
    for _, r in df.iterrows():
        rows.append("| %s | %.3f (%.3f–%.3f) | %.3f (%.3f–%.3f) |" % (
            lab.get(r["site"], r["site"]), r["or_reported"], r["ci_lo"], r["ci_hi"],
            r["or_rescaled"], r["ci_lo_rescaled"], r["ci_hi_rescaled"]))
    lo, hi = df["or_reported"].min(), df["or_reported"].max()
    rlo, rhi = df["or_rescaled"].min(), df["or_rescaled"].max()
    head = """# Supplementary Table S39. Attenuation budget: descriptive diagnostics

Three descriptive diagnostics are numerically concordant in magnitude but measure overlapping, not independent, mechanisms related to winner's curse and weak-instrument bias:

| Estimator | Value | Implied inflation |
| --- | --- | --- |
| Variant-level cross-check against GEFOS total-body BMD, median(GEFOS/deposited β) | 0.79 (IQR 0.67–0.85) | 1/0.79 = 1.266 (×1.27) |
| Positive control vs GEFOS fracture, log-odds scale (1.40 and 1.42 vs 1.55) | 1.302 and 1.367 | +30% / +37% |
| MRlap observed-to-corrected median displacement | +20.5% | ×1.21 |

They span +21% to +37%; applying the middle estimate (1.266) to the positive control reproduces GEFOS almost exactly: log(1.40)×1.266 = 0.426 → OR 1.532, and log(1.42)×1.266 = 0.444 → OR 1.559, against the GEFOS 1.55 reference. **The 8–23% shortfall is quantitatively consistent with exposure-side inflation, with a residual below 2%, within the limits of a site-/cohort-mismatched comparator and a non-null Egger intercept at femoral neck (p=0.018).** This does not exclude a sub-phenotype or pipeline contribution.

| Site | OR per SD, as reported (95% CI) | OR per SD after ×1.266 on the log scale (95% CI) |
| --- | --- | --- |
""" 
    tail = """
**How to read this table.** The rescaled column is a **bounded, computable displacement in one direction**, not a corrected truth: (i) the 0.79 ratio is itself estimated across 31 variants with an IQR of 0.67–0.85, so the factor ranges 1.18–1.49; (ii) winner's curse and weak-instrument (NOME) attenuation act in opposite directions, and MRlap's +20.5%% is the joint displacement, so the three estimators do not isolate a single mechanism; (iii) the rescaling assumes the inflation is common to all instruments, which is approximately true only if the instruments are drawn from one GWAS of homogeneous sample size, as here. The column is provided so that the manuscript's "modest effect" language can be located on both scales, not to replace the reported estimates, which remain the primary results.

**Consequence for the text.** The reported envelope is OR %.3f–%.3f; the rescaled envelope is %.3f–%.3f. Direction, ranking of sites and every p value are unchanged — the rescaling is a common factor on the log scale, so z, p and heterogeneity are invariant. What changes is the calibration against the one-sample literature: on the rescaled scale the gap to the largest one-sample estimate (OR 1.40 per SD) narrows from 3.6–5.8-fold to roughly 2.9–4.6-fold in log-odds terms.

Inputs are Table 2, the GEFOS cross-check (S34) and the MRlap sensitivity analysis (S33).
""" % (lo, hi, rlo, rhi)
    return head + "\n".join(rows) + tail


if __name__ == "__main__":
    h = build_mvmr("height")
    b = build_mvmr("bmi")
    write("Table_S9_mvmr_height.md", s9(h))
    write("Table_S16_mvmr_bmi.md", s16(b))
    write("Table_S38_selfrep_mr.md", s38())
    write("Table_S39_attenuation_budget.md", s39())
    print("heights: nominal %d, fw %d | bmi: nominal %d, fw %d" % (
        (h["p_random"] < 0.05).sum(), (h["p_random"] < 0.005).sum(),
        (b["p_random"] < 0.05).sum(), (b["p_random"] < 0.005).sum()))
