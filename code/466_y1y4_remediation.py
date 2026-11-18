#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
code/466 - Y1-Y4 cross-table self-consistency remediation (第十一轮 docs/154).

Scope (all zero numeric change to docs/08; no beta/SE/p/OR/CI touched):
  Y1  Table 1 footnote + S30c note  : cross-reference the two LDSC chains
      (internal compute_h2 @ rounded N vs official CLI @ true N) as distinct
      regression objects, not inter-convertible by inverse-N scaling.
  Y2  Table 1 footnote + S30c note  : disclose that near-unity intercepts are
      numerically close but statistically off one (SEs in S30c); ancestry/
      overlap diagnostic, not a claim of clean stratification.
  Y3  S25 footnote                  : declare the permutation tests a third,
      exploratory family with multiplicity context (counts in standalone S25).
  Y4  Table 2 footnote              : state p and power-table abs-z use
      full-precision SE; displayed SE column is rounded.

Hard constraints:
  * numeric multiset of docs/08 (stats_nums, n=3776) is byte-identical to HEAD
    -> all four footnote sentences use ZERO Arabic-numeral literals; only
      word-numbers and S-table labels (stripped by stats_nums) appear.
  * body word-count zone (Objective..Figure legends, table rows excluded)
    is byte-identical -> all anchors sit AFTER '## Figure legends'.
  * mirror == source; docx run-level sync; dual supplements byte-identical.
  * locked strings (so P6 fails, Q=6.92, beta=+0.078, ...) preserved.

Usage: python code/466_y1y4_remediation.py          # DRY RUN
       python code/466_y1y4_remediation.py --apply  # write
"""
import os, re, sys, shutil, tempfile, zipfile, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "--apply" in sys.argv

MD       = os.path.join(ROOT, "docs", "08_投稿稿_OA_BMD_fracture.md")
MIRROR   = os.path.join(ROOT, "Manuscript_Ready", "01_Manuscript.md")
DOCX = [os.path.join(ROOT, "submission_package", "Manuscript.docx"),
        os.path.join(ROOT, "submission_package", "Submission_MainText.docx")]
SUP_ROOTS = [os.path.join(ROOT, "docs", "Supplementary"),
             os.path.join(ROOT, "Manuscript_Ready", "Supplementary")]

PASS = 0
FAIL = 0
LOG = []

def ck(cond, label, extra=""):
    global PASS, FAIL
    if cond: PASS += 1; print(f"  PASS  {label}")
    else: FAIL += 1; print(f"  FAIL  {label}  {extra}")

def read(p): return open(p, encoding="utf-8", errors="replace").read()
def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f: f.write(t)

def stats_nums(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    from collections import Counter
    return Counter(re.findall(r"\d+\.?\d*", s))

# ---------------------------------------------------------------------------
# Footnote additions — appended to an existing unique anchor sentence.
# ALL new text is numeric-literal-free (Arabic digits). S-table labels are OK
# because stats_nums strips \bS\d+[A-Za-z]?\b tokens.
# ---------------------------------------------------------------------------
Y1_TABLE1 = (
    " The total-body BMD heritability in this table was obtained with an "
    "internal LDSC implementation on the shared HapMap reference SNP set at "
    "a rounded representative N; the verified estimate in Table S30c uses "
    "the official LDSC command-line program on a re-munged SNP set at the "
    "true N. These are distinct regression objects and are not "
    "inter-convertible by inverse-N scaling; their difference reflects "
    "method and SNP-set choice, not a data inconsistency."
)
Y2_TABLE1 = (
    " Several near-unity intercepts are numerically close to one but lie "
    "many standard errors from it; their standard errors are given in Table "
    "S30c. These deviations are disclosed as ancestry and sample-overlap "
    "diagnostics and are not claimed as evidence of a clean, unstratified "
    "analysis."
)
Y4_TABLE2 = (
    " Reported p values and the absolute z column of the power table use "
    "full-precision standard errors; the standard-error column shown above "
    "is rounded for display and is not by itself sufficient to reproduce the "
    "p values by recomputation."
)
Y1_S30C = (
    " The verified heritability reported here was obtained with the official "
    "LDSC command-line program on a re-munged SNP set at the true N, whereas "
    "the rounded-N estimate in the principal heritability table uses an "
    "internal LDSC implementation on the shared HapMap reference SNP set. "
    "These are distinct regression objects, not inter-convertible by "
    "inverse-N scaling; the gap reflects method and SNP-set choice rather "
    "than a data inconsistency."
)
Y2_S30C = (
    " Several intercepts in this table are numerically close to one yet lie "
    "many standard errors from it; this is disclosed as an ancestry and "
    "sample-overlap diagnostic, not as evidence of clean stratification."
)
Y3_S25 = (
    " These permutation-calibrated tests constitute a third, exploratory "
    "family distinct from the two confirmatory multiplicity families; the "
    "family size and multiplicity-adjusted counts are recorded in the "
    "standalone version of this table. The inference rests on the "
    "permutation p column."
)

# (name, old-anchor-sentence, appended-sentence)
BODY_TRIPLES = [
    ("Y1-Y2 Table1 footnote",
     "LDSC intercepts are near 1.0 (1.01–1.07) for 12 phenotypes; the fracture intercept is 0.96.",
     Y1_TABLE1 + Y2_TABLE1),
    ("Y4 Table2 footnote",
     "an additive DerSimonian–Laird τ² convention would additionally retain the arms exposure under random effects (p=0.033, §3).",
     Y4_TABLE2),
    ("Y3 S25 footnote",
     "MWW columns are retained unchanged for audit continuity; perm p supersedes them for inference.",
     Y3_S25),
    ("Y1-Y2 S30c note",
     "For binary OA outcomes, observed-scale h² is diagnostic; a liability-scale h² would additionally require population prevalence.",
     Y1_S30C + Y2_S30C),
]

# docx carries only Table1/Table2 footnotes (not embedded S25/S30c)
DOCX_TRIPLES = [BODY_TRIPLES[0], BODY_TRIPLES[1]]

# ---------------------------------------------------------------------------
# Standalone supplements: numeric detail notes (NOT in multiset scope).
# Each note appended once by marker.
# ---------------------------------------------------------------------------
S25_NOTE = (
    "\n\n## Interpretive note (Y3): multiplicity context for permutation tests\n"
    "The competitive gene-set permutation tests form a third, exploratory "
    "family and are not part of the two confirmatory multiplicity families "
    "declared in the main text. Across the 23 permutation-calibrated tests, "
    "Benjamini-Hochberg FDR q<0.05 holds for 14 and Bonferroni correction "
    "for 6; the central cartilage-minus-bone contrast for knee OA "
    "(permutation p=0.0013) survives both (BH q≈0.005). These counts are "
    "context for an exploratory diagnostic, not a new confirmatory claim; "
    "no reported p value is changed.\n"
)
S30_NOTE = (
    "\n\n## Interpretive note (Y1-Y2): two LDSC chains and intercept diagnostics\n"
    "The total-body BMD h² in Table 1 (0.391 at a rounded representative "
    "N=32,000) comes from an internal LDSC implementation on the shared "
    "HapMap3 reference SNP set; the verified value here (0.3479 at true "
    "N=31,986) comes from the official LDSC command-line program after re-"
    "munge. They are distinct regression objects on different SNP sets and "
    "software and are not inter-convertible by inverse-N scaling: the "
    "implied slopes differ by about 12%, reflecting method and SNP-set "
    "choice rather than a data inconsistency. Separately, although the "
    "LDSC intercepts are numerically near one, several lie far from it in "
    "standard-error units (e.g. OA knee z≈8, self-reported OA z≈7, "
    "fracture z≈−7, using the SEs in this table and in rg_h2_trueN.csv). "
    "They are disclosed as ancestry and sample-overlap diagnostics, not "
    "claimed as clean. No reported h², intercept or MR estimate is changed "
    "by this note.\n"
)
NOTES = {
    "Table_S25_tissue_enrichment.md": ("Interpretive note (Y3)", S25_NOTE),
    "Table_S30_ldsc_site_rg.md": ("Interpretive note (Y1-Y2)", S30_NOTE),
}
SUPP_FILES = list(NOTES.keys())

# ---------------------------------------------------------------------------
# OLD_PATTERNS = state before remediation (note markers absent). Used for
# baseline scan and post-scan zero-residue assertion.
# ---------------------------------------------------------------------------
ALL_MARKERS = [
    "their difference reflects\n    \"method and SNP-set choice",  # will be simplified below
]
# We detect landed-ness by the short, stable note markers instead.
NEW_MARKERS = [
    "These are distinct regression objects and are not",  # Y1 Table1
    "Several near-unity intercepts are numerically close to one",  # Y2 Table1
    "full-precision standard errors; the standard-error column",  # Y4 Table2
    "These permutation-calibrated tests constitute a third, exploratory",  # Y3 S25 body
    "The verified heritability reported here was obtained with the official",  # Y1 S30c
]
OLD_MARKERS = [  # old_phrasing that must NOT reappear
    "the p values can be reproduced from the displayed SE column",
]

CARRIERS = [MD, MIRROR] + DOCX

def docx_text(p):
    z = zipfile.ZipFile(p); xml = z.read("word/document.xml").decode("utf-8", "replace"); z.close()
    return re.sub(r"<[^>]+>", "", xml)

def carrier_text(p):
    return docx_text(p) if p.endswith(".docx") else read(p)

def apply_triples(text, triples, label, strict=True):
    changed = 0
    for name, old, add in triples:
        new = old + add
        if new in text:
            LOG.append(("SKIP", label, name)); continue
        hits = text.count(old)
        if not hits:
            if strict: LOG.append(("MISS", label, name))
            continue
        text = text.replace(old, new)
        changed += hits
        LOG.append(("APPLY", label, name, hits))
    return text, changed

def edit_docx(path, triples, label):
    zin = zipfile.ZipFile(path, "r")
    items = [(n, zin.read(n)) for n in zin.namelist()]
    zin.close()
    changed = 0
    new_items = []
    para_re = re.compile(r"(<w:p[ >].*?</w:p>)", re.S)
    t_re = re.compile(r"(<w:t(?:\s[^>]*)?>)(.*?)(</w:t>)", re.S)
    for name, data in items:
        if name != "word/document.xml":
            new_items.append((name, data)); continue
        xml = data.decode("utf-8")
        def fix_para(m):
            nonlocal changed
            pxml = m.group(1)
            ts = list(t_re.finditer(pxml))
            if not ts: return pxml
            full = "".join(x.group(2) for x in ts)
            if not full.strip(): return pxml
            new_full = full
            for tname, old, add in triples:
                new = old + add
                if old in new_full and new not in new_full:
                    new_full = new_full.replace(old, new, 1)
                    changed += 1
                    LOG.append(("DOCX", label, tname))
            if new_full == full: return pxml
            out, pos, first = [], 0, True
            for x in ts:
                out.append(pxml[pos:x.start()])
                if first:
                    out.append(x.group(1) + new_full + x.group(3)); first = False
                else:
                    out.append(x.group(1) + x.group(3))
                pos = x.end()
            out.append(pxml[pos:])
            return "".join(out)
        newxml = para_re.sub(fix_para, xml)
        new_items.append((name, newxml.encode("utf-8")))
    fd, tmp = tempfile.mkstemp(suffix=".docx"); os.close(fd)
    zout = zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED)
    for name, data in new_items: zout.writestr(name, data)
    zout.close()
    return tmp, changed

def main():
    print("=" * 68)
    print("code/466 Y1-Y4 remediation", "APPLY" if APPLY else "DRY RUN")
    print("=" * 68)

    head = subprocess.check_output(
        ["git", "show", "HEAD:docs/08_投稿稿_OA_BMD_fracture.md"],
        cwd=ROOT).decode("utf-8")
    base_nums = stats_nums(head)
    # body-zone bytes (Objective..Figure legends, table rows excluded)
    def body_zone(t):
        ai = t.find("**Objective.**"); ci = t.find("**Conclusions.**", ai)
        tail = t[ci:]; em = re.search(r"\n---", tail); ae = ci + (em.start() if em else len(tail))
        leg = t.find("## Figure legends")
        body = "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
        return t[ai:ae], body
    base_abs, base_body = body_zone(head)
    src0 = read(MD)
    print(f"\n[BASELINE] numeric tokens HEAD={sum(base_nums.values())} worktree={sum(stats_nums(src0).values())}")
    ck(stats_nums(src0) == base_nums, "baseline numeric multiset == HEAD")

    # ---- apply to md + mirror -------------------------------------------
    md_new, c1 = apply_triples(src0, BODY_TRIPLES, "MD")
    mir_new, _ = apply_triples(read(MIRROR), BODY_TRIPLES, "MIRROR")
    ck(mir_new == md_new, "mirror byte-identical to md after triples")

    # ---- apply to docx ---------------------------------------------------
    docx_tmp = []
    for p in DOCX:
        tmp, c = edit_docx(p, DOCX_TRIPLES, os.path.basename(p))
        docx_tmp.append(tmp)

    # ---- apply to standalone supplements --------------------------------
    supp_new = {}
    for sr in SUP_ROOTS:
        for fn in SUPP_FILES:
            p = os.path.join(sr, fn)
            t = read(p)
            marker, note = NOTES[fn]
            if marker not in t:
                t = t.rstrip("\n") + note
                LOG.append(("APPEND", os.path.basename(sr) + "/" + fn, marker))
            supp_new[(sr, fn)] = t

    # ---- invariants ------------------------------------------------------
    print("\n[LOG]")
    for row in LOG: print("  ", row)
    miss = [r for r in LOG if r[0] == "MISS"]
    ck(not miss, "no MISSING anchor in any triple", str(miss))

    # numeric multiset untouched (the decisive guard)
    ck(stats_nums(md_new) == base_nums,
       "numeric multiset unchanged vs HEAD (n=3776)",
       f"symdiff={sorted(set(stats_nums(md_new)) ^ set(base_nums))}")
    # word-count zone untouched
    na, nb = body_zone(md_new)
    ck(na == base_abs and nb == base_body, "abstract+body count zone byte-identical")
    # locked strings
    for s in ["so P6 fails.", "whose falsification condition was met", "Q=6.92",
              "β=+0.078", "β=+0.097", "OR 1.060–1.099",
              "multiplicity was controlled within two analysis-defined families"]:
        ck(s in md_new, f"locked string kept: {s[:48]}")
    # new markers present in md
    for mk in NEW_MARKERS[:6]:
        ck(mk in md_new, f"Y-marker landed in md: {mk[:44]}")
    # old phrasing gone
    for op in OLD_MARKERS:
        ck(op not in md_new, f"old phrasing gone: {op[:44]}")
    # objective: all four items landed somewhere
    ck("Interpretive note (Y3)" in supp_new[(SUP_ROOTS[0], "Table_S25_tissue_enrichment.md")],
       "Y3 standalone note landed")
    ck("Interpretive note (Y1-Y2)" in supp_new[(SUP_ROOTS[0], "Table_S30_ldsc_site_rg.md")],
       "Y1-Y2 standalone note landed")
    # dual byte-identical
    for fn in SUPP_FILES:
        ck(supp_new[(SUP_ROOTS[0], fn)] == supp_new[(SUP_ROOTS[1], fn)],
           f"dual supplement byte-identical: {fn}")

    # docx carry Table1/Table2 additions
    for tmp in docx_tmp:
        txt = docx_text(tmp)
        ck("These are distinct regression objects and are not" in txt,
           "docx Y1 footnote landed")
        ck("full-precision standard errors" in txt, "docx Y4 footnote landed")

    if APPLY:
        print("\n[WRITE] applying atomically ...")
        write(MD, md_new); write(MIRROR, mir_new)
        for tmp, dest in zip(docx_tmp, DOCX): shutil.move(tmp, dest)
        for (sr, fn), t in supp_new.items(): write(os.path.join(sr, fn), t)
        print("[WRITE] done.")
    else:
        for tmp in docx_tmp: os.unlink(tmp)
        print("\n[DRY RUN] no files written.")

    print(f"\nTOTAL: {PASS} PASS / {FAIL} FAIL")
    sys.exit(0 if FAIL == 0 else 1)

if __name__ == "__main__":
    main()
