# -*- coding: utf-8 -*-
"""R32 carrier remediation — five-layer parity (docs/174).

Implements the full P0/P1/P2 set without changing any reported beta/SE/p/OR/CI:
  P0-1  embedded S9 block == standalone ten-site S9 (10 rows, no positive ctrl)
  P1-1  S16 conditional-F note uses deposit values 22.2 / 102.8
  P1-2  S9 single attenuation convention (no "two columns" residue)
  P1-3  Table S22 generated from r27_pca_null.json and listed in checklist
  P1-4  Figure S16 checklist name == caption (Design sensitivity)
  P2-1  Figure S16 legend drops the dangling 0.09 aside
  P2-2  standalone S14 regains the UK Biobank column (6 cols like embedded)
  P2-3  S16 shipped CSV gains the five extension rows
  P2-4  S38/S39 added to the itemised checklist
  P2-5  two body cross-references stop citing Table 3 for per-SNP F
  P2-6  four named source files copied into Table_Source_Data (zip layer)

Run:  python code/547_r32_carrier_remediation.py [APPLY]
All writes are atomic; the two manuscript carriers are written from one text.
"""
import io
import json
import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "APPLY" in sys.argv
MD = "docs/08_投稿稿_OA_BMD_fracture.md"
MIR = "Manuscript_Ready/01_Manuscript.md"
S9 = "docs/Supplementary/Table_S9_mvmr_height.md"
S16 = "docs/Supplementary/Table_S16_mvmr_bmi.md"
S14 = "docs/Supplementary/Table_S14_ancestry.md"
S16C = "docs/Supplementary/Table_S16_mvmr_bmi.csv"
PAIR = [(r, r.replace("docs/", "Manuscript_Ready/", 1)) for r in (S9, S16, S14, S16C)]

# manuscript carriers have different basenames
MIRROR_OF = {MD: MIR, MIR: MD}


def mirror(rel):
    if rel in MIRROR_OF:
        return MIRROR_OF[rel]
    return rel.replace("docs/", "Manuscript_Ready/", 1)


OPS = []


def op(rel, old, new, want=1):
    OPS.append((rel, old, new, want))


# ---------------------------------------------------------------- P0 / P0-1
# The embedded block is replaced wholesale by the standalone text (heading
# demoted one level); done as a dedicated transform below, not a string op.

# ---------------------------------------------------------------- P1 / P1-1
_cond_old = ("Conditional F (primary configuration): Fcond_BMD=22.47, "
             "Fcond_BMI=103.80 (deposit mvmr_bmi_main.csv).")
_cond_new = ("Conditional F (primary configuration): Fcond_BMD=22.2, "
             "Fcond_BMI=102.8 (deposit mvmr_bmi_main.csv; distinct from the "
             "marginal F tabulated below).")
op(S16, _cond_old, _cond_new)

# P1-2
op(S9,
   "Two attenuation conventions are shown: the published Table 2 baseline and the same-instrument-set (union) baseline. Only the same-set convention is used for inference; the two are not interchangeable because the instrument sets differ.",
   "One attenuation convention is tabulated (published Table 2 baseline); the same-instrument-set recomputation is deposited and summarised below. Only the tabulated column is used for the reported attenuation; the recomputation is a sensitivity diagnostic because the instrument sets differ.")
op(S9,
   "so either attenuation column is a sensitivity bound, not an identified stature-attributable share; neither bounds total skeletal size",
   "so the tabulated attenuation is a sensitivity bound, not an identified stature-attributable share; it does not bound total skeletal size")

# P1-4 / P2-1 / P2-4 / P2-5 (manuscript carriers)
op(MD, "- **Figure S16.** Statistical power of the two-sample MR design.",
   "- **Figure S16.** Design sensitivity of the two-sample MR design (MDE and confidence-interval bounds).")
op(MD, "orange filled bars are the three null pairs (0.09 is MDE, not the exclusion bound).",
   "orange filled bars are the three null pairs (the MDE is a design-sensitivity quantity, not an exclusion bound).")
op(MD, "Tables 3/S13", "Table S13", 3)


def embedded_s9_block(t):
    """Return (new_text, rows_count) with embedded S9 == standalone S9."""
    standalone = io.open(os.path.join(ROOT, S9), encoding="utf-8", newline="").read()
    # P1-2 is applied to the standalone text first, so the embedded copy inherits it.
    standalone = standalone.replace(
        "Two attenuation conventions are shown: the published Table 2 baseline and the same-instrument-set (union) baseline. Only the same-set convention is used for inference; the two are not interchangeable because the instrument sets differ.",
        "One attenuation convention is tabulated (published Table 2 baseline); the same-instrument-set recomputation is deposited and summarised below. Only the tabulated column is used for the reported attenuation; the recomputation is a sensitivity diagnostic because the instrument sets differ.")
    standalone = standalone.replace(
        "so either attenuation column is a sensitivity bound, not an identified stature-attributable share; neither bounds total skeletal size",
        "so the tabulated attenuation is a sensitivity bound, not an identified stature-attributable share; it does not bound total skeletal size")
    i = t.index("## Supplementary Table S9.")
    j = t.index("## Supplementary Table S14.")
    block = "## " + standalone[2:].rstrip("\n") + "\n\n\n"
    n = sum(1 for ln in block.splitlines() if ln.startswith("| BMD "))
    return t[:i] + block + t[j:], n


def checklist_add(t):
    """Insert Table S22 and S38/S39 entries into the itemised checklist."""
    anchor = "- **Table S8.** Colocalisation of total-body BMD with knee OA at all 31 instrument loci."
    assert t.count(anchor) == 1
    s22 = ("- **Table S22.** Spectral decomposition of the 13×13 genetic-correlation "
           "matrix against a permutation null: eigenvalues, variance share, null "
           "quantiles and the two exceedance calls.\n")
    t = t.replace(anchor, s22 + anchor)
    anchor2 = "- **Table S37.** Complete ten-site BMD→knee-OA panel:"
    assert t.count(anchor2) == 1
    k = t.index(anchor2)
    eol = t.index("\n", k)
    add = ("\n- **Table S38.** The second (self-reported) OA definition at all ten BMD "
           "sites: per-site estimates, direction counts and outlier diagnostics, "
           "reported as an exploratory extension.\n"
           "- **Table S39.** Attenuation-budget triangulation between the published "
           "Table 2 baseline and the deposited same-set recomputation, with the "
           "bounded-inflation cross-check and its comparator limits.")
    return t[:eol + 1] + add + t[eol + 1:]


def s14_six_cols(t):
    """Standalone S14: add UK Biobank participant column, mirroring the embedded copy."""
    old_head = ("| GWAS (phenotype) | Source | N (effective) | Ancestry composition | LDSC reference |\n"
                "| --- | --- | --- | --- | --- |")
    new_head = ("| GWAS (phenotype) | Source | N (effective) | UK Biobank participants | Ancestry composition | LDSC reference |\n"
                "| --- | --- | --- | --- | --- | --- |")
    assert t.count(old_head) == 1
    t = t.replace(old_head, new_head)
    embedded = io.open(os.path.join(ROOT, MD), encoding="utf-8", newline="").read()
    i = embedded.index("## Supplementary Table S14.")
    j = embedded.index("\n## ", i + 5)
    block = embedded[i:j]
    rows = [ln for ln in block.splitlines() if ln.startswith("| ") and "GWAS (phenotype)" not in ln and "---" not in ln]
    assert len(rows) == 24, len(rows)
    # Map from the 5-column standalone rows to the 6-column embedded rows by first cell.
    emap = {}
    for ln in rows:
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) == 6:
            emap[cells[0]] = cells[3]
    out = []
    for ln in t.splitlines():
        if ln.startswith("| ") and "GWAS (phenotype)" not in ln and "---" not in ln:
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if len(cells) == 5 and cells[0] in emap:
                cells.insert(3, emap[cells[0]])
                out.append("| " + " | ".join(cells) + " |")
                continue
        out.append(ln)
    return "\n".join(out) + ("\n" if t.endswith("\n") else ""), len(emap)


def s16_csv_extend(t):
    """Ship the five extension rows in the S16 CSV, from the standalone md table."""
    md = io.open(os.path.join(ROOT, S16), encoding="utf-8", newline="").read()
    header = ("exposure_outcome,n_bmd,n_bmi_used,n_bmd_primary,beta_uni_table2,"
              "mvmr_beta_bmd,atten_pct_vs_table2,p_bmd_fe,p_bmd_re,theta_bmi,"
              "p_bmi_fe,Fcond_bmd,Fcond_bmi,egger_int_p")
    assert t.startswith(header)
    name_map = {
        "BMD femoral total → OA knee": "BMD femoral total->OA knee",
        "BMD spine (total) → OA knee": "BMD spine (total)->OA knee",
        "BMD pelvis → OA knee": "BMD pelvis->OA knee",
        "BMD rib → OA knee": "BMD rib->OA knee",
        "BMD trunk → OA knee": "BMD trunk->OA knee",
    }
    sup = str.maketrans("⁻⁰¹²³⁴⁵⁶⁷⁸⁹", "-0123456789")
    def sci(s):
        s = s.replace("**", "").strip()
        if "×10" in s:
            m, e = s.split("×10", 1)
            return ("%se%s" % (m.strip(), e.translate(sup)))
        return s
    added = []
    for ln in md.splitlines():
        if not ln.startswith("| BMD "):
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) != 14 or cells[1] != "extension":
            continue
        exposure = name_map[cells[0]]
        # cells: exposure,panel,n_BMD,n_BMI,buni,betaFE,atten,pFE,pRE,theta,p,F,F,egger
        buni = cells[4].replace("+", "")
        beta = cells[5].replace("+", "")
        theta = cells[9].replace("+", "")
        fm, fmi, eg = cells[11], cells[12], cells[13]
        # primary n_BMD from Table 2 (published counts, unchanged).
        prim = {"femoral total": 30, "spine (total)": 20, "pelvis": 26, "rib": 13, "trunk": 25}
        key = exposure.split("BMD ")[1].split("->")[0]
        added.append("%s,%s,%s,%d,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s" % (
            exposure, cells[2], cells[3], prim[key], buni, beta, cells[6],
            sci(cells[7]), sci(cells[8]), theta, sci(cells[10]), fm, fmi, eg))
    assert len(added) == 5, added
    base = t.rstrip("\n")
    return base + "\n" + "\n".join(added) + "\n", len(added)


def table_s22():
    """Build Table S22 from the deposited permutation-null JSON."""
    d = json.load(io.open(os.path.join(ROOT, "code/output/genetics/r27_pca_null.json"), encoding="utf-8"))
    lines = ["# Supplementary Table S22. Spectral decomposition of the 13×13 r_g matrix against a permutation null",
             "",
             "The 13×13 genetic-correlation matrix was decomposed by eigendecomposition. "
             "The permutation null was generated by re-sampling independent phenotypes under "
             "the same matrix dimension; q95 is the 95th percentile of the null eigenvalue "
             "for each component. The two exceedance calls below are descriptive diagnostics "
             "of the block algebra, not evidence of separate genetic dimensions.",
             "",
             "| Component | Eigenvalue | Variance share (%) | Null q95 | Exceeds permutation q95 | Exceeds random-sample q95 |",
             "| --- | --- | --- | --- | --- | --- |"]
    for k, (ev, sh, q95, qrs) in enumerate(zip(d["eigenvalues"], d["share_pct"],
                                               d["null_permutation_q95"],
                                               d["null_random_sample_q95"]), 1):
        lines.append("| PC%d | %.4f | %.2f | %.4f | %s | %s |" % (
            k, ev, sh, q95,
            "yes" if ev > q95 else "no",
            "yes" if ev > qrs else "no"))
    lines += ["",
              "PC1 exceeds the permutation null (%.4f > %.4f); PC2 does not (%.4f < %.4f), "
              "while both exceed the independent random-sample null. PC2 is numerically "
              "equal to the two-OA-definition block eigenvalue (%.4f), and its variance "
              "share (%.2f%%) matches the block-algebra prediction (%.2f%%). These calls "
              "therefore reproduce the block structure rather than establishing latent "
              "genetic dimensions." % (
                  d["eigenvalues"][0], d["null_permutation_q95"][0],
                  d["eigenvalues"][1], d["null_permutation_q95"][1],
                  d["block_arithmetic"]["lambda_oa_block"],
                  d["share_pct"][1], d["block_arithmetic"]["pc2_share_predicted_pct"]),
              ""]
    return "\n".join(lines)


def atomic(path, text):
    d = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".r32-", suffix=".tmp")
    os.close(fd)
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, path)


def read(rel):
    return io.open(os.path.join(ROOT, rel), encoding="utf-8", newline="").read()


def main():
    # Pre-scan all string ops with exact counts.
    texts = {}
    bad = []
    for rel, old, new, want in OPS:
        for r in (rel, mirror(rel)):
            t = texts.get(r, read(r))
            texts[r] = t
            c = t.count(old)
            if c != want:
                bad.append((r, old[:60], c, want))
    if bad:
        for r, old, c, want in bad:
            print("MISMATCH %-55s count=%d want=%d :: %s" % (r, c, want, old))
        raise SystemExit("pre-scan FAILED: %d" % len(bad))

    # Apply with per-file accumulation (multiple ops can hit one carrier).
    touched = {}
    for rel, old, new, want in OPS:
        for r in (rel, mirror(rel)):
            touched[r] = touched.get(r, texts[r]).replace(old, new)

    # Embedded S9 upgrade + checklist additions on both manuscript carriers.
    for r in (MD, MIR):
        t = touched.get(r, read(r))
        t, nrows = embedded_s9_block(t)
        assert nrows == 10, nrows
        t = checklist_add(t)
        touched[r] = t

    # Standalone S14 gains the UKB column.
    for r in ("docs/Supplementary/Table_S14_ancestry.md",
              "Manuscript_Ready/Supplementary/Table_S14_ancestry.md"):
        t, n = s14_six_cols(touched.get(r, read(r)))
        assert n == 24, n
        touched[r] = t

    # S16 shipped CSV gains the five extension rows.
    for r in ("docs/Supplementary/Table_S16_mvmr_bmi.csv",
              "Manuscript_Ready/Supplementary/Table_S16_mvmr_bmi.csv"):
        t, n = s16_csv_extend(touched.get(r, read(r)))
        assert n == 5
        touched[r] = t

    # Table S22 standalone (both carriers).
    t22 = table_s22()
    for side in ("docs", "Manuscript_Ready"):
        touched[side + "/Supplementary/Table_S22_pca_null.md"] = t22

    if not APPLY:
        print("DRY-RUN OK: %d string ops, %d touched files, S22 %d bytes" % (
            len(OPS), len(touched), len(t22)))
        for r in sorted(touched):
            print("  %-62s %d bytes" % (r, len(touched[r])))
        return 0

    for rel, text in touched.items():
        atomic(os.path.join(ROOT, rel), text)
    print("APPLIED: wrote %d files" % len(touched))

    # P2-6: copy the four named source files into Table_Source_Data staging
    # (the zip layer is rebuilt separately by the package builder).
    srcmap = {
        "code/output/genetics/mvmr_ten_site_height.csv": "Table_Source_Data/mvmr_ten_site_height.csv",
        "code/output/genetics/mvmr_bmi_main.csv": "Table_Source_Data/mvmr_bmi_main.csv",
        "code/output/genetics/instrument_strength_steiger.csv": "Table_Source_Data/instrument_strength_steiger.csv",
        "code/output/genetics/r27_pca_null.json": "Table_Source_Data/r27_pca_null.json",
    }
    stage = os.path.join(ROOT, "build", "pkg_stage")
    if os.path.isdir(stage):
        for s, d in srcmap.items():
            dst = os.path.join(stage, d)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(os.path.join(ROOT, s), "rb") as fi, open(dst, "wb") as fo:
                fo.write(fi.read())
            print("  staged", d)
    else:
        print("  NOTE: build/pkg_stage absent; source files will be staged at zip rebuild")
    return 0


if __name__ == "__main__":
    sys.exit(main())
