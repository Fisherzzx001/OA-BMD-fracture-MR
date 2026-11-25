#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R20 P1-1: reproducible MRlap p_difference triangle-inequality audit.

Reads code/output/mrlap_overlap_results.csv (retained verbatim as provenance)
and emits code/output/mrlap_p_floor_audit.json.  The manuscript's '9/10
difference significant' claim is downgraded because 3/10 reported p-values
are below the mathematical floor implied by the SE triangle inequality.
No reported beta/SE/p/OR/CI is modified.
"""
import os, csv, json
from statistics import NormalDist

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "code", "output", "mrlap_overlap_results.csv")
OUT = os.path.join(ROOT, "code", "output", "mrlap_p_floor_audit.json")
Z = NormalDist()

def main():
    pairs = []
    nviol = 0
    with open(CSV, newline="") as f:
        for r in csv.DictReader(f):
            try:
                obs = float(r["observed_effect"]); cor = float(r["corrected_effect"])
                so = float(r["observed_effect_se"]); sc = float(r["corrected_effect_se"])
                p = float(r["p_difference"])
            except (ValueError, KeyError):
                continue
            d = abs(cor - obs)
            minse = abs(sc - so)
            if minse <= 0:
                pfloor = 0.0
            else:
                pfloor = 2 * (1 - Z.cdf(d / minse))
            viol = bool(p < pfloor)
            nviol += int(viol)
            pairs.append({
                "exposure": r["exposure"], "outcome": r["outcome"],
                "delta": round(d, 5), "se_obs": round(so, 5), "se_cor": round(sc, 5),
                "p_floor": float(f"{pfloor:.3g}"), "p_reported": float(f"{p:.3g}"),
                "violates": viol,
            })
    audit = {
        "schema": "R20 MRlap p_difference mathematical-validity audit",
        "purpose": ("Deposited MRlap p_difference retained verbatim as provenance; this audit "
                    "records that a difference p cannot fall below the SE-triangle bound. "
                    "Three of ten pairs violate it, so the '9/10 significant' claim is "
                    "downgraded to a qualitative sensitivity reading."),
        "method": {
            "inequality": ("Var(delta)=SE_c^2+SE_o^2-2*rho*SE_c*SE_o with rho<=1 => "
                           "SE(delta)>=|SE_c-SE_o| => |z|<=|delta|/|SE_c-SE_o|"),
            "p_floor": "2*(1-Phi(|delta|/|SE_c-SE_o|))",
            "data_source": "code/output/mrlap_overlap_results.csv",
        },
        "pairs": pairs,
        "n_pairs": len(pairs),
        "n_violations": nviol,
        "verdict": ("p_difference for 3/10 pairs is mathematically impossible under the SE "
                    "triangle bound; the difference is read qualitatively as a sensitivity "
                    "bound, not a formal significance count. No reported primary MR statistic changed."),
        "remediation": "R20 P1-1; MRlap output CSV retained unchanged as provenance.",
    }
    json.dump(audit, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"wrote {os.path.relpath(OUT, ROOT)}: {len(pairs)} pairs, {nviol} violations")
    for p in pairs:
        if p["violates"]:
            print(f"  VIOL {p['exposure']}->{p['outcome']}: floor={p['p_floor']:.3g} report={p['p_reported']:.3g}")

if __name__ == "__main__":
    main()
