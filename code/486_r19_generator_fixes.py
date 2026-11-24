# -*- coding: utf-8 -*-
"""Round-19 P1-F/P1-G/P1-C/P2-9/P2-11/P1-D: fix SINGLE-SOURCE GENERATORS first.

Default dry-run. APPLY=1 writes atomically. This script touches ONLY generator
sources (and the machine-readable numeric gate), not derived artifacts or the
manuscript carriers. Derived artifacts are rebuilt by their own builders AFTER
this script, so a later regeneration cannot reintroduce the stale strings.

Generator fixes:
  G1 code/50  : STROBE checklist writes to BOTH docs/Supplementary and
                Manuscript_Ready/Supplementary (md/docx/pdf), fixing P1-F at source.
  G2 code/135 : README builder: current title, word counts (3994/344), supplement
                range (S25–S36), and main-figure whitelist (Figure 1–5 + GA only).
  G3 code/192 : physically valid R2 = sum(2p(1-p) beta^2), F=(beta/se)^2,
                Steiger on the R2 scale. Verdict strings left byte-identical.
  G4 code/483 : relative paths in deposit provenance (no absolute Windows path).
  G5 code/475 : add R2 in [0,1] numeric assertion to the machine-readable gate.
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = os.environ.get("APPLY") == "1"
P = lambda r: os.path.join(ROOT, r)

# (path, label, old, new, expected_count)
OPS = [
    # ---- G1: STROBE dual output (docs + Manuscript_Ready) ----
    ("code/50_make_strobe_checklist.py", "G1-dir",
     'OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "docs", "Supplementary")\nos.makedirs(OUT_DIR, exist_ok=True)',
     'OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "docs", "Supplementary")\n'
     'OUT_DIR2 = os.path.join(os.path.dirname(__file__), "..", "Manuscript_Ready", "Supplementary")\n'
     'for _d in (OUT_DIR, OUT_DIR2):\n    os.makedirs(_d, exist_ok=True)',
     1),
    ("code/50_make_strobe_checklist.py", "G1-docx",
     'docx_path = os.path.join(OUT_DIR, "STROBE-MR_checklist.docx")\ndoc.save(docx_path)\nprint("WROTE", docx_path)',
     'for _out in (OUT_DIR, OUT_DIR2):\n'
     '    docx_path = os.path.join(_out, "STROBE-MR_checklist.docx")\n'
     '    doc.save(docx_path)\n'
     '    print("WROTE", docx_path)',
     1),
    ("code/50_make_strobe_checklist.py", "G1-pdf",
     'pdf_path = os.path.join(OUT_DIR, "STROBE-MR_checklist.pdf")\npdf = SimpleDocTemplate(pdf_path, pagesize=A4,',
     'pdf_path = os.path.join(OUT_DIR, "STROBE-MR_checklist.pdf")\n'
     '_pdf2 = os.path.join(OUT_DIR2, "STROBE-MR_checklist.pdf")\n'
     'pdf = SimpleDocTemplate(pdf_path, pagesize=A4,',
     1),
    ("code/50_make_strobe_checklist.py", "G1-pdf-build",
     'pdf.build(elems)\nprint("WROTE", pdf_path)',
     'pdf.build(elems)\n'
     'import shutil as _sh\n'
     '_sh.copy2(pdf_path, _pdf2)\n'
     'print("WROTE", pdf_path, "and", _pdf2)',
     1),
    ("code/50_make_strobe_checklist.py", "G1-md",
     'io.open(md_path, "w", encoding="utf-8").write("\\n".join(lines))\nprint("WROTE", md_path)',
     'for _out in (OUT_DIR, OUT_DIR2):\n'
     '    _p = os.path.join(_out, "STROBE-MR_checklist.md")\n'
     '    io.open(_p, "w", encoding="utf-8").write("\\n".join(lines))\n'
     '    print("WROTE", _p)',
     1),

    # ---- G2: README generator single source (title, counts, range, figures) ----
    ("code/135_build_manuscript_ready.py", "G2-title",
     '**Title.** Genetically higher BMD raises knee osteoarthritis risk yet protects against fracture on pleiotropy-robust evidence',
     '**Title.** Genetically higher BMD is associated with higher knee-osteoarthritis risk yet lower fracture risk: pleiotropy-aware Mendelian-randomisation evidence',
     1),
    ("code/135_build_manuscript_ready.py", "G2-range",
     'Independent supplementary tables S8–S9, S12–S17, S25–S32;',
     'Independent supplementary tables S8–S9, S12–S17, S25–S36;',
     1),
    ("code/135_build_manuscript_ready.py", "G2-body",
     '(body 3996/4000 words on the Word-compatible count that INCLUDES numerals; abstract 341/350;',
     '(body 3994/4000 words on the Word-compatible count that INCLUDES numerals; abstract 344/350;',
     1),
    ("code/135_build_manuscript_ready.py", "G2-docstring",
     '    Figures/Main/               主图 Figure1–10 + Graphical Abstract',
     '    Figures/Main/               主图 Figure1–5 + Graphical Abstract',
     1),
    ("code/135_build_manuscript_ready.py", "G2-fig-whitelist",
     '    for f in sorted(glob.glob(os.path.join(MAIN_FIG_SRC, "*.png"))):\n        shutil.copy2(f, os.path.join(OUT, "Figures", "Main"))\n        n_main += 1',
     '    MAIN_FIG_WHITELIST = {\n'
     '        "Figure1_rg_heatmap_13.png", "Figure2_MR_forest.png",\n'
     '        "Figure3_causal_network.png", "Figure4_MR_scatter.png",\n'
     '        "Figure5_MRlap_overlap_correction.png", "GraphicalAbstract.png"}\n'
     '    for f in sorted(glob.glob(os.path.join(MAIN_FIG_SRC, "*.png"))):\n'
     '        if os.path.basename(f) not in MAIN_FIG_WHITELIST:\n'
     '            continue\n'
     '        shutil.copy2(f, os.path.join(OUT, "Figures", "Main"))\n'
     '        n_main += 1',
     1),

    # ---- G3: code/192 physically valid R2/F/Steiger (leave verdict literals) ----
    ("code/192_l7_f1_final_adjudication.py", "G3-r2",
     '        r2_e = v * r["beta_e"]**2 / (v * r["beta_e"]**2 + r["se_e"]**2)\n'
     '        r2_o = v * r["beta_o"]**2 / (v * r["beta_o"]**2 + r["se_o"]**2)\n'
     '        r2e.append(r2_e); r2o.append(r2_o)\n'
     '        Fs.append(r2_e / (1 - r2_e) * n if n > 1 else float("nan"))',
     '        # Standard per-SNP variance explained: v=2p(1-p) on the exposure\n'
     '        # (per-SD standardized) scale; summing gives R2 in [0,1].  The old\n'
     '        # ratio of signal variance to sampling-error variance was NOT R2\n'
     '        # and produced impossible values (>1); round-19 P1-C.\n'
     '        r2_e = v * r["beta_e"]**2\n'
     '        r2_o = v * r["beta_o"]**2\n'
     '        r2e.append(r2_e); r2o.append(r2_o)\n'
     '        Fs.append((r["beta_e"] / r["se_e"])**2)',
     1),

    # ---- G4: code/483 relative provenance paths ----
    ("code/483_s31_conditional_f_deposit.py", "G4-paths",
     '"sources": {"oa_fracture": H1, "oa_bmd": H2, "csv": P("code/output/genetics/mvmr_oa_fracture_bmd.csv")},',
     '"sources": {"oa_fracture": os.path.relpath(H1, ROOT).replace("\\\\", "/"),\n'
     '                     "oa_bmd": os.path.relpath(H2, ROOT).replace("\\\\", "/"),\n'
     '                     "csv": "code/output/genetics/mvmr_oa_fracture_bmd.csv"},',
     1),

    # ---- G5: 475 numeric validity assertion for F1 deposit R2 ----
    ("code/475_deposit_result_semantic_verify.py", "G5-r2lock",
     '    ck(f"β=+0.097" in md and "1.068–1.136" in md,\n'
     '       "C5 manuscript S27 reported values retained")',
     '    ck(f"β=+0.097" in md and "1.068–1.136" in md,\n'
     '       "C5 manuscript S27 reported values retained")\n'
     '    # Round-19 P1-C: machine-readable layer must reject physically invalid R2.\n'
     '    for side in ("hip", "knee"):\n'
     '        re_, ro_ = fj[side]["R2_exposure"], fj[side]["R2_outcome"]\n'
     '        ck(0.0 <= re_ <= 1.0 and 0.0 <= ro_ <= 1.0,\n'
     '           f"C6 [{side}] F1 deposit R2 values lie in [0,1]", f"{re_:.4f}/{ro_:.4f}")',
     1),
]

def read(p): return open(P(p), encoding="utf-8").read()

def main():
    print("=" * 80)
    print("code/486 — round-19 GENERATOR fixes (dry-run unless APPLY=1)")
    print("=" * 80)
    staged = {}
    fail = 0
    for path, label, old, new, exp in OPS:
        txt = staged.get(path, read(path))
        c = txt.count(old)
        cn = txt.count(new)
        # 幂等守卫方向性: when old is a prefix/substring of new, the landed state
        # still contains old; drive by the NEW landing marker first in that case.
        if cn == exp and new != old and (new.count(old) > 0 or c != exp):
            act = "LANDED"
        elif c == exp:
            staged[path] = txt.replace(old, new)
            act = "HIT"
        elif c == 0 and cn == exp:
            act = "LANDED"
        else:
            act = "MISS"; fail += 1
        print(f"  {act:6s} {label:14s} {path} count={c} exp={exp}")
    print(f"\nRESULT: {len(OPS)-fail}/{len(OPS)} generator ops ready; FAIL={fail}")
    if fail:
        print("ABORT: generator pre-assertions failed")
        return 1
    if APPLY:
        for path, txt in staged.items():
            open(P(path), "w", encoding="utf-8", newline="\n").write(txt)
            print("  WROTE", path)
    return 0

if __name__ == "__main__":
    sys.exit(main())
