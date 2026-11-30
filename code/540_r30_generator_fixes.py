# -*- coding: utf-8 -*-
"""R30 generator-first fixes.

Dry-run:  python code/540_r30_generator_fixes.py
Apply:    python code/540_r30_generator_fixes.py APPLY

Only generator sources are touched here; carriers are handled by
code/541_r30_carrier_remediation.py.  All writes are atomic.
"""
import io
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OPS = []


def op(path, old, new, want=1):
    OPS.append((path, old, new, want))


def slice_op(path, start, end, new, want=1):
    OPS.append((path, start, end, new, want, True))


# ---------------------------------------------------------------- figure sources
op("build_figures_v17.py",
   '"No well-powered evidence (power 0.14; excludes only |β| > 0.090–0.105)",',
   '"Null; bounded by 95% CI upper limits (0.0897–0.1047)",')

op("build_figures_v17.py",
   '"MRlap sample-overlap correction, Sample overlap).   Dashed arrows: not well powered / uninformative.",',
   '"MRlap sample-overlap correction, Sample overlap).   Dashed arrows: bounded by 95% CI limits / uninformative.",')

op("build_figures_v17.py",
   '    save(fig, "Figure5_causal_network")\n',
   '    save(fig, "Figure5_causal_network")\n'
   '    # R30: keep the delivery name byte-fresh without breaking the legacy\n'
   '    # code/132 rename chain (which still expects Figure5_causal_network).\n'
   '    for _ext in (".png", ".pdf", ".tif"):\n'
   '        _src = os.path.join(OUT, "Figure5_causal_network" + _ext)\n'
   '        if os.path.exists(_src):\n'
   '            shutil.copy2(_src, os.path.join(OUT, "Figure3_causal_network" + _ext))\n'
   '    _p = os.path.join(PROJECT, "Figures", "Figure3_causal_network.png")\n'
   '    if os.path.isdir(os.path.dirname(_p)) and os.path.exists(\n'
   '            os.path.join(OUT, "Figure5_causal_network.png")):\n'
   '        shutil.copy2(os.path.join(OUT, "Figure5_causal_network.png"), _p)\n')

op("build_figures_v17.py",
   '    save(fig, "Figure8_MR_power")\n',
   '    save(fig, "Figure8_MR_power")\n'
   '    # R30: the delivered name lives in Figures_v18_Suppl and is read by code/135.\n'
   '    _d = os.path.join(PROJECT, "Figures_v18_Suppl")\n'
   '    os.makedirs(_d, exist_ok=True)\n'
   '    for _ext in (".png", ".pdf", ".tif"):\n'
   '        _src = os.path.join(OUT, "Figure8_MR_power" + _ext)\n'
   '        if os.path.exists(_src):\n'
   '            shutil.copy2(_src, os.path.join(_d, "SupplFig16_mr_power" + _ext))\n')

op("code/300_fig_S23_sos_framework.py",
   '    ("P4", "Size a separable\\npartial component",\n'
   '        ["67-91% non-size;", "volume arm", "untested"], AMBER, AMBER_F),',
   '    ("P4", "Size a separable\\npartial component",\n'
   '        ["Size component;", "no share claimed;", "volume arm untested"], AMBER, AMBER_F),')

op("code/300_fig_S23_sos_framework.py",
   '    ("P5", "Constitutional\\nasymmetry", ["Reverse null;", "underpowered", "(0.14-0.26)"], AMBER, AMBER_F),',
   '    ("P5", "Constitutional\\nasymmetry", ["Reverse null;", "bounded by 95%", "CI limits"], AMBER, AMBER_F),')

# ---------------------------------------------------------------- reproduction gate
_521_OLD = (
    '    # --------- reproduction gate against the published entered-site rows\n'
    '    PUB_H = {"Total body": 0.063, "Femoral neck": 0.049, "Lumbar spine": 0.068,\n'
    '             "Arms": 0.065, "Legs": 0.040}\n'
    '    PUB_B = {"Total body": 0.069, "Femoral neck": 0.060, "Lumbar spine": 0.090,\n'
    '             "Arms": 0.041, "Legs": 0.043}\n'
    '    bad = []\n'
    '    for r in rows_h:\n'
    '        if r["site"] in PUB_H and abs(r["theta_bmd"] - PUB_H[r["site"]]) > 0.0015:\n'
    '            bad.append(("S9", r["site"], round(r["theta_bmd"], 4), PUB_H[r["site"]]))\n'
    '    for r in rows_b:\n'
    '        if r["site"] in PUB_B and abs(r["theta_bmd"] - PUB_B[r["site"]]) > 0.0015:\n'
    '            bad.append(("S16", r["site"], round(r["theta_bmd"], 4), PUB_B[r["site"]]))\n'
    '    if bad:\n'
    '        raise SystemExit("REPRODUCTION GATE FAILED (|delta| > 0.0015 vs Tables S9/S16): %s" % bad)\n'
    '    print("REPRODUCTION GATE: PASS")\n'
)
_521_NEW = (
    '    # --------- reproduction comparison against the published entered-site rows\n'
    '    # R30: the comparison is diagnostic, not fatal.  The deposited JSON must be\n'
    '    # regenerable by this script, so a published/recomputed mismatch is reported\n'
    '    # as DOCUMENTED_DISCREPANCY and carried into the deposit alongside both tracks.\n'
    '    PUB_H = {"Total body": 0.063, "Femoral neck": 0.049, "Lumbar spine": 0.068,\n'
    '             "Arms": 0.065, "Legs": 0.040}\n'
    '    PUB_B = {"Total body": 0.069, "Femoral neck": 0.060, "Lumbar spine": 0.090,\n'
    '             "Arms": 0.041, "Legs": 0.043}\n'
    '    published_vs_recomputed_delta = []\n'
    '    for r in rows_h:\n'
    '        if r["site"] in PUB_H and abs(r["theta_bmd"] - PUB_H[r["site"]]) > 0.0015:\n'
    '            published_vs_recomputed_delta.append(\n'
    '                ("S9", r["site"], round(r["theta_bmd"], 4), PUB_H[r["site"]]))\n'
    '    for r in rows_b:\n'
    '        if r["site"] in PUB_B and abs(r["theta_bmd"] - PUB_B[r["site"]]) > 0.0015:\n'
    '            published_vs_recomputed_delta.append(\n'
    '                ("S16", r["site"], round(r["theta_bmd"], 4), PUB_B[r["site"]]))\n'
    '    repro_status = ("DOCUMENTED_DISCREPANCY" if published_vs_recomputed_delta else "MATCH")\n'
    '    if published_vs_recomputed_delta:\n'
    '        print("REPRODUCTION GATE: DOCUMENTED_DISCREPANCY (%d pairs; carried into deposit)"\n'
    '              % len(published_vs_recomputed_delta))\n'
    '    else:\n'
    '        print("REPRODUCTION GATE: PASS")\n'
)
op("code/521_ten_site_mvmr.py", _521_OLD, _521_NEW)

op("code/521_ten_site_mvmr.py",
   '        "reproduction_gate_status": "PASS",\n'
   '        "published_vs_recomputed_delta": bad,\n',
   '        "reproduction_gate_status": repro_status,\n'
   '        "reproduction_gate_execution": "COMPLETED_NO_HARD_EXIT",\n'
   '        "published_table_baseline": {"height": PUB_H, "bmi": PUB_B},\n'
   '        "published_vs_recomputed_delta": published_vs_recomputed_delta,\n')

# ---------------------------------------------------------------- main text sources
op("code/525_r27_maintext.py",
   "9/10 meeting family-wise significance (median OR 1.14; I² 21–45%; Table S38).",
   "9/10 at α=0.005, exploratory (median OR 1.14; I² 21–45%; Table S38).")

op("code/525_r27_maintext.py",
   "That gap is neither sampling error nor a difference of sub-phenotype:",
   "That gap is exposure-side inflation within comparator limits:")

op("code/525_r27_maintext.py",
   "red open circles the three null pairs (excluding only |β|≥0.09)",
   "orange filled bars are the three null pairs (the MDE is a design-sensitivity quantity, not an exclusion bound)")

op("code/525_r27_maintext.py",
   "Among the first direct MR tests of OA→any-fracture, it excludes large but not moderate effects.",
   "One of few direct MR tests of OA→any-fracture, it excludes large but not moderate effects.")

op("code/487_r19_remediation.py",
   '"so attenuation reflects size confounding, not dilution.", 1),',
   '"so attenuation is size-consistent, not simple dilution.", 1),')

# ---------------------------------------------------------------- supplement sources
op("code/524_r27_supp_tables.py",
   "Values are the deposited MVMR estimates for all ten sites.",
   "Values follow the published Table 2 baseline; the separately recomputed harmonised estimates and their differences are deposited.")

op("code/524_r27_supp_tables.py",
   "The point of the table is not a second headline estimate. It is that the direction of the BMD→OA association — the paper's causal claim — does not depend on which of the two available OA definitions is instrumented.",
   "The table tests direction across OA definitions; its OR is descriptive, overlap-prone and uncorrected.")

op("code/524_r27_supp_tables.py",
   "# Supplementary Table S39. Attenuation budget: a computable exposure-side inflation",
   "# Supplementary Table S39. Attenuation budget: descriptive diagnostics")

op("code/444_reviewer3_p1p2.py",
   "yet its achieved power is 0.14–0.26 against 0.93–1.00 forward.",
   "yet its design sensitivity is low against the forward pairs.")

D2_NEW = (
    '**D2 — per-test register verdict.** The SOS register (F1–F10) is an interpretive\n'
    'post-hoc framework, not the study\'s central hypothesis. F2\'s decisive volumetric\n'
    'arm is unexecuted, F5 rests on a public-data site-stratification surrogate, and\n'
    'F10 rests on an ancestry-composition robustness proxy. These decisive arms are\n'
    'weak, so verdicts are reported per test rather than as an aggregate survival\n'
    'count. The 9/10 MR-PRESSO distortion count is unrelated and remains unchanged;\n'
    'the MRlap observed-versus-corrected count is 6/10 after the SE-floor correction.\n'
    '\n'
)
slice_op("code/460_d1d3_remediation.py",
         '**D2 — falsification "9/10" counts executed tests only (2026-11-17).**',
         '**D3 — "causal direction" wording aligned with the title (2026-11-17).**',
         D2_NEW)

op("code/458_m1m4_remediation.py",
   "## Interpretive note (M3): why the positive control bounds, not certifies",
   "## Interpretive limits: why the positive control bounds, not certifies")

op("code/458_m1m4_remediation.py",
   "Table S14), so a nominally 'successful' positive control does not ",
   "Table 2 and S34), so a nominally 'successful' positive control does not ")

op("code/458_m1m4_remediation.py",
   "establish absence of horizontal pleiotropy for the pipeline. These limits are ",
   "establish absence of horizontal pleiotropy for the pipeline. Accordingly, ")

op("code/458_m1m4_remediation.py",
   "why the scale claim is limited to 'bounded by' / 'partly bounds' rather than \"\n"
   "    \"'bounded by' / 'partly bounds'. The variant-level per-SD validation (Section B) ",
   "the scale claim is limited to 'bounded by' / 'partly bounds', not \"\n"
   "    \"'anchored by' / 'external anchor'. The variant-level per-SD validation (Section B) ")

# ---------------------------------------------------------------- cover-letter historical generators
op("code/500_r22_p2_remediation.py",
   "as stated in the Methods (§2) and Strengths and limitations (§4)",
   "as reported in Results §3 and Strengths and limitations §4")


def atomic(path, text):
    d = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".r30gen-", suffix=".tmp")
    os.close(fd)
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, path)


def main():
    apply = len(sys.argv) > 1 and sys.argv[1].upper() == "APPLY"
    report = []
    bad = []
    for item in OPS:
        path = item[0]
        is_slice = len(item) == 6
        p = os.path.join(ROOT, path)
        text = io.open(p, encoding="utf-8", newline="").read()
        if is_slice:
            _, start, end, new, want, _flag = item
            i = text.find(start)
            j = text.find(end, i + len(start)) if i >= 0 else -1
            n = 1 if (i >= 0 and j > i) else 0
            old = text[i:j]
            if n != want:
                bad.append((path, "slice", n, want))
                continue
            new_text = text[:i] + new + text[j:]
        else:
            _, old, new, want = item
            n = text.count(old)
            if n != want:
                bad.append((path, old[:48].replace("\n", "\\n"), n, want))
                continue
            new_text = text.replace(old, new)
        report.append((path, old[:48].replace("\n", "\\n"), n))
        if apply:
            atomic(p, new_text)

    for path, frag, n in report:
        print("OK   %-46s %2d  %s" % (path, n, frag))
    for path, frag, n, want in bad:
        print("MISS %-46s got=%d want=%d  %s" % (path, n, want, frag))
    print("\n%s: %d ops / %d files; misses=%d" %
          ("APPLY" if apply else "DRY-RUN", len(report), len(set(x[0] for x in report)), len(bad)))
    if bad or not apply:
        raise SystemExit(0 if not bad else 2)


if __name__ == "__main__":
    main()
