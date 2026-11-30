#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
452_n8n11_remediation.py -- Study-design defects N8-N11 (docs/151 section 3).

N8: no individual-level independent replication; FinnGen is re-labelled
    within-ancestry direction consistency, not replication; the fracture
    positive control (70% BMD overlap) is down-weighted as a calibrator.
N9: conditional MVMR F2 under conditional F<4 is non-informative for
    direction, not merely "direction-indicative".
N10: abstract Results now carries the +/-20% absolute-scale caveat.
N11: the "1,980 GW-significant SNPs" are LD-correlated; after PLINK
    clumping only 116 independent loci remain and the sign concordance on
    the 115 matchable independent leads is 107/115 = 93.0% (new Table S36).

Word budget (148): body +4 (3992 -> 3996), abstract +3 (346 -> 349).
No reported beta/SE/p/OR/CI is changed. Idempotent.
"""
import os
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs", "08_投稿稿_OA_BMD_fracture.md")
MIRROR = os.path.join(ROOT, "Manuscript_Ready", "01_Manuscript.md")


def words(s):
    return len([x for x in s.split() if re.search(r"[^\W_]", x, re.U)])


# ---------------------------------------------------------------- BODY (counted)
BODY = [
    ("N8-L49-replication",
     "is independently reproduced in a fully European knee-OA GWAS (FinnGen, S35), so",
     "is direction-consistent in a fully European knee-OA GWAS (FinnGen, S35; not replication), so"),
    ("N8-L69-replication",
     "A EUR-only knee-OA MR (FinnGen) replicated the positive direction at all five sites (OR/SD 1.06–1.12; S35).",
     "A EUR-only knee-OA MR (FinnGen) showed the direction at all five sites (OR/SD 1.06–1.12; S35, within-ancestry consistency, not replication)."),
    ("N9-L412-direction",
     "The conditional BMD coefficients are therefore direction-indicative, not magnitude-precise;",
     "The conditional BMD coefficients are therefore non-informative for direction;"),
    ("N11-L65-independent",
     "across 1,980 genome-wide-significant knee-OA SNPs (LD-correlated, not independent), 94.4% had concordant signed Z with self-reported OA.",
     "among 1,980 genome-wide-significant knee-OA SNPs (LD-correlated), 94.4% had concordant signed Z; 116 independent loci gave 93.0% (S36)."),
]

# ------------------------------------------------------------ ABSTRACT (counted)
ABSTRACT = [
    ("N10-abstract-scale",
     "The joint effect is modest per SD (OR 1.06–1.10 areal BMD) at a ubiquitous exposure.",
     "The joint effect is modest per SD (OR 1.06–1.10 areal BMD, ±20% scale uncertainty) at a ubiquitous exposure."),
]

# ------------------------------------------------------- SUPPLEMENT (uncounted)
# S14: reinforce N8 fracture-overlap down-weighting (already present; add a
# concise explicit down-weight statement tied to the positive control).
S14_OLD = ("under 70% sharing of the BMD sample the positive control is not a strictly "
           "two-sample comparison, and MRlap moves it toward, not away from, GEFOS.")
S14_NEW = ("under 70% sharing of the BMD sample the positive control is not a strictly "
           "two-sample comparison, and MRlap moves it toward, not away from, GEFOS. "
           "(N8) Because the fracture control shares 70% of the BMD sample, its 3.6–5.8-fold "
           "log-odds contrast with the one-sample estimate is down-weighted as a calibration "
           "anchor rather than treated as an independent replication; the EUR-only FinnGen "
           "check (S35) shares the BMD instruments and is likewise a within-ancestry "
           "direction-consistency check, not individual-level replication of the causal claim.")

# S28: N9 wording alignment with the main-text conclusion (non-informative).
S28_OLD = "The conditional BMD coefficients are therefore direction-indicative, not magnitude-precise;"
S28_NEW = ("The conditional BMD coefficients are therefore non-informative for direction under "
           "conditional F<4 (and not magnitude-precise);")

# S35: N8 interpretation -- replace the sentence that calls it "replication".
S35_OLD = "The replication argues against ancestry mismatch as the source of the positive BMD→knee-OA signal."
S35_NEW = ("This within-ancestry direction consistency argues against ancestry mismatch as the "
           "source of the positive BMD→knee-OA signal, but is not an independent replication: "
           "the BMD instruments are shared with the primary analysis and the residual UK "
           "Biobank overlap (Table S14) remains (N8).")

# index line for S35 -- add scope qualifier without changing the formal title.
IDX_S35_OLD = "- **Table S35.** European-only knee-osteoarthritis MR replication of BMD→knee OA: the same European BMD instruments against an independent EUR-only knee-OA GWAS (FinnGen), IVW/MR-Egger/weighted-median; all five sites positive and nominally significant (OR/SD 1.06–1.12), matching the multi-ancestry GO result (code/run_eur_only_mr.py)."
IDX_S35_NEW = "- **Table S35.** European-only knee-osteoarthritis MR of BMD→knee OA: the same European BMD instruments against an independent EUR-only knee-OA GWAS (FinnGen), IVW/MR-Egger/weighted-median; all five sites positive and nominally significant (OR/SD 1.06–1.12), matching the multi-ancestry GO result. This is a within-ancestry direction-consistency check sharing the BMD instruments, not an independent replication of the causal claim, and does not resolve cross-ancestry transfer (F10; code/run_eur_only_mr.py)."

# new index entry S36 (insert after S35 line)
S36_IDX = "- **Table S36.** Independent-locus audit of the 1,980 GW-significant knee-OA SNPs (N11): PLINK clumping (r²<0.001, 10 Mb, p<5×10⁻⁸) yields 116 independent lead loci; the OA_selfrep sign concordance on the 115 matchable independent leads is 107/115 = 93.0%, close to the 94.4% SNP-level rate and confirming the direction is not an LD-counting artefact."

S36_BLOCK = """## Supplementary Table S36. Independent-locus audit of GW-significant knee-OA SNPs (N11)

**Motivation.** The main text reports that 94.4% of 1,980 genome-wide-significant knee-OA SNPs have a concordant signed Z with self-reported OA. A trait with h²≈0.035 showing ~1,980 "significant loci" invites the concern that these are LD-correlated SNPs counted repeatedly rather than independent signals; if so, the 94.4% concordance would be inflated by LD duplication and would not be independent evidence that the two OA definitions agree at variant level.

**Independent clumping.** The 1,980 GW-significant knee-OA SNPs were clumped with PLINK (`code/output/genetics/OA_knee_plink.log`): `--clump-p1 5e-8 --clump-p2 5e-8 --clump-r2 0.001 --clump-kb 10000`, using 1000G-European LD reference. The log records "116 clumps formed from 1970 top variants". Thus the 1,980 SNPs collapse to **116 independent lead loci** (a ~17-fold reduction), confirming that the raw count is LD-duplicated and should be read as a SNP-level, not independent-locus, statistic.

**Concordance on independent loci.** For each of the 116 lead SNPs we compared the OA_knee and OA_selfrep Z signs in the LDSC-munged summary statistics (`sumstats_oa_knee.sumstats.gz`, `sumstats_oa_selfrep.sumstats.gz`), harmonising alleles to OA_knee. 115 leads were present in both files (all A1 concordant). The raw (unflipped) sign concordance was **107/115 = 93.0%**; the globally flipped concordance was 8/115 = 7.0%. The independent-locus estimate therefore agrees with the 94.4% SNP-level rate to within 1.4 percentage points and preserves the same conclusion — the OA definitions share direction at the variant level and no global Z flip is warranted — while removing the LD-duplication concern.

**Interpretation.** The 94.4% figure remains valid as a description of all GW-significant SNPs; the 93.0% figure is the LD-independent counterpart. Neither is used as an MR instrument-selection or causal claim. Because 116 independent loci for a low-h² trait at N≈1.2M is plausible, the earlier locus-count tension is resolved by LD structure rather than by a discordance between OA definitions. No reported β/SE/p/OR/CI was changed by this audit.

"""


def apply_triples(text, triples, label):
    changed = 0
    for name, old, new in triples:
        if new in text and old not in text:
            print(f"  [{label}] {name}: already applied")
            continue
        hits = text.count(old)
        if hits == 0:
            print(f"  [{label}] {name}: MISSING anchor")
            continue
        text = text.replace(old, new)
        changed += hits
        print(f"  [{label}] {name}: APPLIED ({hits} match)")
    return text, changed


def edit_docx(path, triples, label):
    from docx import Document
    d = Document(path)
    changed = 0
    for para in d.paragraphs:
        full = para.text
        if not full.strip():
            continue
        new_full = full
        for name, old, new in triples:
            if old in new_full:
                new_full = new_full.replace(old, new)
                changed += 1
                print(f"  [{label}] {name}: APPLIED (1 para)")
        if new_full != full and para.runs:
            para.runs[0].text = new_full
            for r in para.runs[1:]:
                r.text = ""
    if changed:
        d.save(path)
    return changed


def mirror_check(src, mirror):
    shutil.copyfile(src, mirror)
    assert open(src, "rb").read() == open(mirror, "rb").read()
    print("[check] mirror == source: True")


def main():
    text = open(SRC, encoding="utf-8").read()
    orig = text

    delta_body = sum(words(n) - words(o) for _, o, n in BODY)
    delta_abs = sum(words(n) - words(o) for _, o, n in ABSTRACT)
    print(f"[budget] body delta = {delta_body:+d}, abstract delta = {delta_abs:+d}")
    if delta_body > 8 or delta_abs > 4:
        raise SystemExit("ABORT: word budget exceeded")

    print("[docs/08] body")
    text, _ = apply_triples(text, BODY, "body")
    print("[docs/08] abstract")
    text, _ = apply_triples(text, ABSTRACT, "abstract")
    print("[docs/08] supplement/index")
    text, _ = apply_triples(text, [
        ("S35-index-scope", IDX_S35_OLD, IDX_S35_NEW),
    ], "index")
    # add S36 index entry after S35 line
    if S36_IDX not in text:
        text = text.replace(IDX_S35_NEW, IDX_S35_NEW + "\n" + S36_IDX)
        print("  [index] S36 entry: APPLIED")
    else:
        print("  [index] S36 entry: already applied")
    # add S36 block before "**Graphical Abstract.**" index line or at end of supp tables
    if "## Supplementary Table S36." not in text:
        anchor = "## Supplementary Table S35."
        i = text.index(anchor)
        # find end of S35 block (next "## Supplementary" or "## STROBE" or Supplementary index heading)
        m = re.search(r"\n(## (?:Supplementary (?:Material|Table)|STROBE|[^S]|S(?!35)))", text[i+len(anchor):])
        # simpler: insert the S36 block right before the "Supplementary Material" index section
        idx_pos = text.find("## Supplementary Material")
        if idx_pos == -1:
            idx_pos = text.find("**Table S8.**")
        if idx_pos == -1:
            raise SystemExit("cannot locate insertion point for S36")
        text = text[:idx_pos] + S36_BLOCK + "\n" + text[idx_pos:]
        print("  [docs/08] S36 block: APPLIED")
    else:
        print("  [docs/08] S36 block: already applied")

    open(SRC, "w", encoding="utf-8", newline="\n").write(text)
    mirror_check(SRC, MIRROR)

    # supplementary dual copies
    for rel in [
        "docs/Supplementary/Table_S14_ancestry.md",
        "Manuscript_Ready/Supplementary/Table_S14_ancestry.md",
    ]:
        p = os.path.join(ROOT, rel)
        t = open(p, encoding="utf-8").read()
        if S14_NEW in t and S14_OLD not in t:
            print(f"  [{rel}] S14-N8: already applied")
            continue
        if S14_OLD in t:
            t = t.replace(S14_OLD, S14_NEW)
            open(p, "w", encoding="utf-8", newline="\n").write(t)
            print(f"  [{rel}] S14-N8: APPLIED")
        else:
            print(f"  [{rel}] S14-N8: MISSING anchor")

    for rel in [
        "docs/Supplementary/Table_S28_geometry_arm.md",
        "Manuscript_Ready/Supplementary/Table_S28_geometry_arm.md",
    ]:
        p = os.path.join(ROOT, rel)
        t = open(p, encoding="utf-8").read()
        if S28_NEW in t and S28_OLD not in t:
            print(f"  [{rel}] S28-N9: already applied")
            continue
        if S28_OLD in t:
            t = t.replace(S28_OLD, S28_NEW)
            open(p, "w", encoding="utf-8", newline="\n").write(t)
            print(f"  [{rel}] S28-N9: APPLIED")
        else:
            print(f"  [{rel}] S28-N9: MISSING anchor")

    for rel in [
        "docs/Supplementary/Table_S35_eur_only_mr.md",
        "Manuscript_Ready/Supplementary/Table_S35_eur_only_mr.md",
    ]:
        p = os.path.join(ROOT, rel)
        t = open(p, encoding="utf-8").read()
        if S35_NEW in t and S35_OLD not in t:
            print(f"  [{rel}] S35-N8: already applied")
            continue
        if S35_OLD in t:
            t = t.replace(S35_OLD, S35_NEW)
            open(p, "w", encoding="utf-8", newline="\n").write(t)
            print(f"  [{rel}] S35-N8: APPLIED")
        else:
            print(f"  [{rel}] S35-N8: MISSING anchor")

    # create S36 dual copies
    for rel in [
        "docs/Supplementary/Table_S36_independent_loci_audit.md",
        "Manuscript_Ready/Supplementary/Table_S36_independent_loci_audit.md",
    ]:
        p = os.path.join(ROOT, rel)
        if os.path.exists(p) and "## Supplementary Table S36." in open(p, encoding="utf-8").read():
            print(f"  [{rel}] S36: exists")
            continue
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8", newline="\n").write(S36_BLOCK)
        print(f"  [{rel}] S36: CREATED")

    # dual-copy identity for the tables touched
    for name in ["Table_S14_ancestry.md", "Table_S28_geometry_arm.md",
                 "Table_S35_eur_only_mr.md", "Table_S36_independent_loci_audit.md"]:
        a = open(os.path.join(ROOT, "docs", "Supplementary", name), "rb").read()
        b = open(os.path.join(ROOT, "Manuscript_Ready", "Supplementary", name), "rb").read()
        print(f"[check] {name} dual identical: {a == b}")

    # docx: body + abstract only (supplement blocks are stripped by builder)
    docx_body = [(n, o, nw) for n, o, nw in BODY]
    docx_all = docx_body + ABSTRACT
    for p in ["submission_package/Manuscript.docx",
              "submission_package/Submission_MainText.docx"]:
        fp = os.path.join(ROOT, p)
        edit_docx(fp, docx_all, p)

    # 149b numeric sanity: no reported value anchors removed
    for anchor in ["OR 1.060–1.099 per SD", "β=+0.078", "94.4%", "1,980"]:
        if anchor not in open(SRC, encoding="utf-8").read():
            print(f"[warn] anchor not found after edit: {anchor}")
    print("DONE")


if __name__ == "__main__":
    main()
