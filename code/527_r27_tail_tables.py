#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
527_r27_tail_tables.py -- R27 P1-1 and P1-9 in the display layer
=================================================================
1) Table S14: enumerate all 24 datasets (13 primary + 11 test-only) instead
   of the four aggregated rows, in both carriers and in the embedded copy.
2) Table S28 Part B: tabulate the recomputed Sanderson conditional F
   (deposit L8_F2_conditional_F_recomputed.json) as its own column, so the
   manuscript's citation of a conditional F no longer points at a column the
   table disclaims. P2-11: "corroborates" -> "is consistent in sign but
   non-informative for direction". Stale 9.5-33.2% -> 13.5-38.5%.

Usage: python code/527_r27_tail_tables.py [--apply]
"""
import io
import json
import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MS = os.path.join(ROOT, "docs", "08_投稿稿_OA_BMD_fracture.md")
MIR = os.path.join(ROOT, "Manuscript_Ready", "01_Manuscript.md")
S14 = [os.path.join(ROOT, "docs", "Supplementary", "Table_S14_ancestry.md"),
       os.path.join(ROOT, "Manuscript_Ready", "Supplementary", "Table_S14_ancestry.md")]
S28 = [os.path.join(ROOT, "docs", "Supplementary", "Table_S28_geometry_arm.md"),
       os.path.join(ROOT, "Manuscript_Ready", "Supplementary", "Table_S28_geometry_arm.md")]
CONDF = os.path.join(ROOT, "code", "output", "genetics",
                     "L8_F2_conditional_F_recomputed.json")

SITES = ["total body", "femoral neck", "femoral total", "lumbar spine",
         "spine (total)", "arms", "legs", "pelvis", "rib", "trunk"]


def rows():
    out = []
    for s in SITES:
        out.append(("BMD %s" % s, "Qian et al. 2025 [16]", "31,873",
                    "31,873 (100%)", "100% European (UK Biobank)"))
    out.append(("Knee OA, radiographic (GCST90566800)", "GO Consortium 2025 [14]",
                "≈1,208,397", "includes UKB*",
                "Multi-ancestry: EUR 87.31%, EAS 7.09%, AFR 3.08%, SAS 1.09%, HIS 0.91%, ADM 0.53%"))
    out.append(("Self-reported OA (`ukb-b-14486`)", "IEU OpenGWAS [15]", "462,933",
                "462,933 (100%)", "European (UK Biobank)"))
    out.append(("Any fracture", "GEFOS 2018 [17]", "264,973",
                "22,330 (1,832 cases + 20,498 controls)", "European"))
    out.append(("Hip OA (GCST90566798)", "Hatzikotoulas 2025 [14]",
                "95,395 cases / 1,011,691 controls (EUR)",
                "not separately reported",
                "Mixed-ancestry: EUR plus EAS, AFR, SAS, HIS, admixed"))
    for i in range(1, 11):
        out.append(("Hip-shape mode HSM%d (GCST904827%02d)" % (i, 3 + i),
                    "Faber et al. 2025 [28]", "43,485 (38,175 EUR + 5,310 EAS)",
                    "not reported", "European + East Asian"))
    return out


CAPTION = ("The ten hip-shape modes are deposited as GCST90482704–GCST90482713; "
           "the mode index follows deposit order. The eleven test-only sets each "
           "enter one registered test (§4) and are not part of the 78-pair LDSC "
           "matrix or the family-2 MR panel.")


def block_inline():
    head = ("## Supplementary Table S14. Population-ancestry composition of the 24 GWAS\n\n"
            "| GWAS (phenotype) | Source | N (effective) | UK Biobank participants | "
            "Ancestry composition | LDSC reference |\n"
            "| --- | --- | --- | --- | --- | --- |\n")
    body = "".join("| %s | %s | %s | %s | %s | 1000G Phase 3 EUR |\n" % (a, b, c, d, e)
                   for a, b, c, d, e in rows())
    return head + body + "\n" + CAPTION + "\n\n"


def block_file():
    head = ("# Supplementary Table S14. Population-ancestry composition of the 24 GWAS\n\n"
            "| GWAS (phenotype) | Source | N (effective) | UK Biobank participants | Ancestry composition | LDSC reference |\n"
            "| --- | --- | --- | --- | --- | --- |\n")
    body = "".join("| %s | %s | %s | %s | %s | 1000G Phase 3 EUR |\n" % (a, b, c, d, e)
                   for a, b, c, d, e in rows())
    return head + "\n" + body + "\n" + CAPTION + "\n"


S28_OPS = [
    ("the tabulated cross-exposure F is an instrument-correlation diagnostic, not a conditional F; the correctly specified Sanderson conditional F was recomputed independently and deposited separately.",
     "two strength columns are tabulated: the cross-exposure F is an instrument-correlation diagnostic and is **not** a conditional F, while the last column is the correctly specified Sanderson conditional F for BMD given hip shape, recomputed independently from the same variants. They answer different questions and neither is interchangeable with the other."),
    ("| Mode | Outcome | n_snp | theta_BMD|HSM (SE) | p_BMD | theta_HSM|BMD (SE) | p_HSM | instr-corr. F | Egger-int p |",
     "| Mode | Outcome | n_snp | theta_BMD|HSM (SE) | p_BMD | theta_HSM|BMD (SE) | p_HSM | instr-corr. F | Sanderson cond. F (BMD&#124;HSM) | Egger-int p |"),
    ("| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
     "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"),
    ("The formal conditional MVMR corroborates the single-variable geometry arm:",
     "The formal conditional MVMR is consistent in sign but non-informative for direction, and therefore does not corroborate the single-variable geometry arm:"),
    ("the manuscript's height conditioning (9.5-33.2% attenuation)",
     "the manuscript's height conditioning (same-set shift −15.8% to +25.3%)"),
    ("the separately deposited recomputed Sanderson conditional F is below the conventional strength threshold in every estimable mode",
     "the tabulated Sanderson conditional F is below the conventional strength threshold in every estimable mode (0.59–5.97)"),
]


def add_condf(text):
    """Insert the Sanderson conditional-F cell into every Part B row."""
    d = json.load(io.open(CONDF, encoding="utf-8"))
    acc = {i: "GCST904827%02d" % (3 + i) for i in range(1, 11)}

    def cell(mode, outcome):
        rec = d["hip" if outcome == "hip" else "knee"].get(acc[mode], {})
        v = rec.get("sanderson_conditional_F_BMD_given_HSM")
        if v is None:
            return "insufficient"
        return "%.2f" % v

    out = []
    for line in text.split("\n"):
        m = re.match(r"^\| HSM(\d+) \| (hip|knee) OA \|(.*)\|\s*$", line)
        if not m:
            out.append(line)
            continue
        mode, oc, mid = int(m.group(1)), m.group(2), m.group(3)
        parts = [x for x in mid.split("|")]
        # parts: n_snp, theta_BMD, p_BMD, theta_HSM, p_HSM, instrF, egger  (7 cells)
        if len(parts) != 7:
            out.append(line)
            continue
        parts.insert(6, " %s " % cell(mode, oc))
        out.append("| HSM%d | %s OA |%s|" % (mode, oc, "|".join(parts)))
    return "\n".join(out)


def main():
    apply = "--apply" in sys.argv
    ms = io.open(MS, encoding="utf-8").read()
    mir = io.open(MIR, encoding="utf-8").read()
    if ms != mir:
        print("ABORT: source and mirror differ")
        return 1

    # ---- S14 in the manuscript
    i = ms.find("## Supplementary Table S14.")
    j = ms.find("The BMD exposure instruments are European-only")
    assert i > 0 and j > i
    ms = ms[:i] + block_inline() + ms[j:]
    ms = ms.replace("- **Table S14.** Population-ancestry composition of the 13 GWAS",
                    "- **Table S14.** Population-ancestry composition of the 24 GWAS")

    # ---- S28 Part B in the manuscript
    for old, new in S28_OPS:
        n = ms.count(old)
        assert n >= 1, old[:50]
        ms = ms.replace(old, new)
    ms = add_condf(ms)

    # ---- de-duplicate the ancestry pointer in Methods
    dup = ("All LDSC used 1000 Genomes Phase 3 European LD scores; ancestry is in Table S14. "
           "The European-only reference")
    if dup in ms:
        ms = ms.replace(dup, "All LDSC used 1000 Genomes Phase 3 European LD scores. "
                             "The European-only reference")

    outs = [(MS, ms), (MIR, ms)]
    for p in S14 + S28:
        t = io.open(p, encoding="utf-8").read()
        if p in S14:
            a = t.find("# Supplementary Table S14.")
            b = t.find("**MRlap overlap correction**")
            assert a == 0 and b > 0
            t = block_file() + "\n" + t[b:]
        for old, new in S28_OPS:
            t = t.replace(old, new)
        t = add_condf(t)
        outs.append((p, t))

    if not apply:
        for p, t in outs[:2]:
            print(p, len(t))
        print("(dry run)")
        return 0
    for p, t in outs:
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(p))
        os.close(fd)
        io.open(tmp, "w", encoding="utf-8", newline="\n").write(t)
        os.replace(tmp, p)
    print("WROTE %d files" % len(outs))
    return 0


if __name__ == "__main__":
    sys.exit(main())
