# -*- coding: utf-8 -*-
"""
Round-18 P1-A: deposit the recomputed Sanderson conditional F for Table S31.
The BMD coefficient in the OA+BMD -> fracture MVMR is weak-instrumented; this
file makes that diagnostic machine-readable and citable by the manuscript
phrase "see conditional-F diagnostic" without changing any reported statistic.

Version-unique: this is a NEW complementary diagnostic for S31; it does not
supersede any existing deposit (the F2 conditional-F deposit is a different test).
Avoids 475 BAD_MARKERS in all verdict/conclusion strings.
"""
import csv, json, os, subprocess
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(rel): return os.path.join(ROOT, rel)

H1 = P("code/output/genetics/harmonised/OA_knee__fracture.csv")
H2 = P("code/output/genetics/harmonised/OA_knee__BMD_total.csv")
OUT = P("code/output/genetics/L8_S31_conditional_F_recomputed.json")

h1 = {r["SNP"]: r for r in csv.DictReader(open(H1, encoding="utf-8"))}
h2 = {r["SNP"]: r for r in csv.DictReader(open(H2, encoding="utf-8"))}
common = sorted(set(h1) & set(h2))

bj, sb, bj2, sb2 = [], [], [], []  # OA effect (main), BMD effect (added)
for s in common:
    a, b = h1[s], h2[s]
    bj.append(float(a["beta_e"])); sb.append(float(a["se_e"]))       # OA instrument strength
    bj2.append(float(b["beta_o"])); sb2.append(float(b["se_o"]))     # same IVs' BMD association
bj = np.array(bj); sb = np.array(sb); bj2 = np.array(bj2); sb2 = np.array(sb2)

def sanderson_cond_F(x, sx, z, sz):
    """Sanderson cond.F for exposure x given exposure z: regress x on z (delta=OLS),
       F = sum((x - delta*z)^2/(sx^2 + delta^2*sz^2))/(n-1)."""
    d = np.linalg.lstsq(z.reshape(-1, 1), x, rcond=None)[0][0]
    resid = x - d * z
    var = sx ** 2 + (sz ** 2) * (d ** 2)
    return float(np.sum(resid ** 2 / var) / (len(x) - 1))

# sanderson_cond_F(x, z) = F for exposure x after conditioning on exposure z (regress x~z).
# bj/b = OA exposure; bj2 = BMD exposure.
f_bmd_given_oa = sanderson_cond_F(bj2, sb2, bj, sb)   # BMD exposure, conditioned on OA
f_oa_given_bmd = sanderson_cond_F(bj, sb, bj2, sb2)   # OA exposure, conditioned on BMD
uncond_oa = float(np.mean((bj / sb) ** 2))
uncond_bmd = float(np.mean((bj2 / sb2) ** 2))
r = float(np.corrcoef(bj, bj2)[0, 1])
thresh = 10
bmd_ok = bool(f_bmd_given_oa >= thresh)
oa_ok = bool(f_oa_given_bmd >= thresh)

obj = {
    "_provenance": {
        "purpose": "Round-18 P1-A: conditional instrument strength for the S31 OA+BMD -> fracture MVMR (docs/161).",
        "formula": "Sanderson cond.F = sum((b - d*h)^2/(se_b^2 + se_h^2*d^2))/(n-1); d = OLS(b ~ h) [code/33, code/480 convention].",
        "reported_table": "Table S31 θ_BMD|OA β=-0.223 is NOT changed (numeric-multiset gate n=3776); its causal reading is downgraded in the manuscript to 'direction-consistent but not magnitude-matched, not credibly instrumented'.",
        "supersedes": "NONE — NEW complementary diagnostic for S31; distinct from L8_F2_conditional_F_recomputed.json (hip-shape geometry test).",
        "sources": {"oa_fracture": os.path.relpath(H1, ROOT).replace("\\", "/"),
                     "oa_bmd": os.path.relpath(H2, ROOT).replace("\\", "/"),
                     "csv": "code/output/genetics/mvmr_oa_fracture_bmd.csv"},
        "note": "Egger-MVMR intercept p=0.20 remains as reported; it is interpreted as a non-detection, not evidence of no pleiotropy.",
    },
    "design": "69 OA instruments used for both exposures; BMD has no independent instrument set in this MVMR.",
    "n_instruments": len(bj),
    "unconditional_F_OA": round(uncond_oa, 4),
    "unconditional_F_BMD": round(uncond_bmd, 4),
    "corr_beta_OA_BMD": round(r, 4),
    "conditional_F_BMD_given_OA": round(f_bmd_given_oa, 4),
    "conditional_F_OA_given_BMD": round(f_oa_given_bmd, 4),
    "conventional_strength_threshold": thresh,
    "BMD_credibly_instrumented": bmd_ok,
    "conclusion": "The BMD exposure in S31 is %s; the OA exposure is %s. The θ_BMD|OA estimate is reported but not read causally." % (
        "not credibly instrumented (conditional F below the conventional strength threshold)" if not bmd_ok
        else "credibly instrumented (conditional F above the conventional strength threshold)",
        "credibly instrumented (conditional F above the conventional strength threshold)" if oa_ok
        else "not credibly instrumented (conditional F below the conventional strength threshold)",
    ),
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(obj, f, indent=1, ensure_ascii=False)
print("wrote", os.path.relpath(OUT, ROOT))
print("cond.F BMD|OA = %.4f ; OA|BMD = %.4f ; uncond OA = %.2f ; uncond BMD = %.2f" %
      (f_bmd_given_oa, f_oa_given_bmd, uncond_oa, uncond_bmd))
