# -*- coding: utf-8 -*-
"""核验稿件 S9 表全部列 vs mvmr_height_main.csv"""
import csv

with open('code/output/genetics/mvmr_height_main.csv', newline='', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        ref = float(r['ref_uni_beta']); mv = float(r['mvmr_beta'])
        a = 100.0 * (ref - mv) / ref
        print("%-18s -> %-9s uni(T2)=%+.4f mvmr=%+.4f atten=%+.1f%% egger_p=%.3f I2=%.2f "
              "FcB=%.1f FcH=%.1f nB=%s nH=%s mvmr_h=%+.4f mvmr_h_p=%.1e"
              % (r['exposure'], r['outcome'], ref, mv, a,
                 float(r['egger_int_p']), float(r['I2']),
                 float(r['Fc_bmd']), float(r['Fc_h']), r['n_bmd'], r['n_h'],
                 float(r['mvmr_h']), float(r['mvmr_h_p'])))

# --- R23 P1-1: inline (docs/08) and standalone S9 p columns must agree -------
import io as _io
_INL = _io.open("docs/08_投稿稿_OA_BMD_fracture.md", encoding="utf-8").read()
_P_COLS = [c.strip(" *") for c in
           "| p (fixed) | p (random) |".strip("|").split("|")]
assert "**p (fixed)**" in _INL and "**p (random)**" in _INL, \
    "P1-1 inline S9 lacks fixed/random p columns"
for _fn in ("docs/Supplementary/Table_S9_mvmr_height.md",
            "Manuscript_Ready/Supplementary/Table_S9_mvmr_height.md"):
    _t = _io.open(_fn, encoding="utf-8").read()
    assert "**p (fixed)**" in _t and "**p (random)**" in _t, \
        f"P1-1 {_fn} lacks fixed/random p columns"
print("R23-P1-1 S9 fixed/random p columns present in all three carriers")
