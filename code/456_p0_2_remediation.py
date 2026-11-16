#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
456_p0_2_remediation.py -- P0-2 (adversarial design re-review) remediation.

Defect
------
The manuscript asserted that five BMD sites were deferred from MR because
"1000G EUR panel unavailable". That assertion is FALSE and falsifiable from
the manuscript's own deposited data:

  * code/output/genetics/strict_clump_summary.csv: the five sites that DID
    enter MR (arms/femur_neck/leg/lumbar/total) plus OA_knee were all clumped
    successfully against the SAME 1000G EUR reference
    (n_in_panel ~= n_gws, kept=20/28/26/23/35/116).
  * code/output/genetics/OA_knee_plink.log: "116 clumps formed from 1970 top
    variants" with --clump-r2 0.001 --clump-kb 10000 against 1000G EUR.
  * Table S36 already reports that same successful clumping.
  * Timeline: code/17 was written when the panel was not yet mounted; code/18
    and S36 later used H:/data/1kg.v3/EUR / the local panel.  The five
    deferred sites were simply never clumped in the primary pass -- an
    analysis-scope decision, NOT data unavailability, NOT a significance
    selection.

Remediation (text/scope only; zero reported-value change, zero re-run)
----------------------------------------------------------------------
  * Body L53 and L99: delete the false "panel unavailable" assertion and
    replace with a self-consistent statement that the panel is public and was
    used for S36 / the entered sites, so deferral reflects scope, not data
    availability or signal selection.  Word-neutral / word-reducing under
    BOTH the 148 narrow and the 336 word-like tokenisers.
  * Supplementary Table S12 (dual copies): rewrite the note and the five
    "reason" cells, and add a short provenance paragraph citing the two
    deposited data files.
  * variant_selection_table.csv (source of S12): rewrite the same five
    reason cells.
  * Four carriers: docs/08 source + byte mirror + two docx (run-level).

Idempotent: applying twice is a no-op.  Hard word-budget guard aborts before
any write if the body edits would increase the word count under either
tokeniser.
"""
import os
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs", "08_投稿稿_OA_BMD_fracture.md")
MIRROR = os.path.join(ROOT, "Manuscript_Ready", "01_Manuscript.md")
DOCX = [
    os.path.join(ROOT, "submission_package", "Manuscript.docx"),
    os.path.join(ROOT, "submission_package", "Submission_MainText.docx"),
]
S12 = [
    os.path.join(ROOT, "docs", "Supplementary", "Table_S12_variant_selection.md"),
    os.path.join(ROOT, "Manuscript_Ready", "Supplementary", "Table_S12_variant_selection.md"),
]
CSV = os.path.join(ROOT, "code", "output", "genetics", "variant_selection_table.csv")


def words_wl(s):
    return [t for t in s.split() if re.search(r"[A-Za-z0-9]", t)]


def words_narrow(s):
    return re.findall(r"[A-Za-z][A-Za-z0-9'\-]*", s)


# ---------------------------------------------------------------- BODY (counted)
# L53: word-neutral (WL +0 / narrow +0).  Removes the false assertion, adds
#      the public-panel / scope rationale and points to S36 as the evidence.
L53_OLD = ("but strict clumping was not completed (1000G EUR panel unavailable) "
           "and were deferred rather than analysed with a non-prespecified set "
           "(Table S12); the five-site subset is therefore not a selection on "
           "significance, and causal claims are scoped to the entered sites.")
L53_NEW = ("but strict clumping was not completed for them (Table S12); the panel "
           "is public and was used for S36 and the entered sites, so this reflects "
           "scope, not data availability or signal selection; causal claims are "
           "scoped to the entered sites.")

# L99: word-reducing (WL -1 / narrow -1).  Same rationale in the Limitations.
L99_OLD = ("Five of ten prespecified sites entered MR; the deferred five showed "
           "comparable discovery signal (Table S12), so the subset is not a "
           "selection on significance and causal claims are scoped to the entered sites.")
L99_NEW = ("Five of ten prespecified sites entered MR; the deferred five showed "
           "comparable discovery signal with panel available (S12/S36), so this is "
           "scope, not signal selection; causal claims are scoped to the entered sites.")

BODY = [("L53-panel", L53_OLD, L53_NEW), ("L99-panel", L99_OLD, L99_NEW)]

# ------------------------------------------------------------ SUPPLEMENT (free)
S12_NOTE_OLD = ("`n_strict_instruments` is the count after strict PLINK-equivalent "
                "clumping (r²<0.001/10 Mb, 1000G EUR); 'NA' = strict clumping not "
                "completed at submission.")
S12_NOTE_NEW = ("`n_strict_instruments` is the count after strict PLINK-equivalent "
                "clumping (r²<0.001/10 Mb, 1000G EUR); 'NA' = strict clumping not "
                "completed in the primary analysis pass (an analysis-scope decision, "
                "not data unavailability; see Provenance note below).")

REASON_OLD = ("Strong GWS signal present but strict PLINK-equivalent clumping not "
              "completed at submission (1000G EUR panel unavailable in compute "
              "environment); deferred to avoid non-prespecified ad hoc instrument set")
REASON_NEW = ("Strong GWS signal present but strict clumping was not completed in "
              "the primary analysis pass; the 1000G EUR reference is public and was "
              "used for the entered sites and independent-locus audit (S36) so "
              "deferral reflects analysis scope not data unavailability or signal; "
              "retained in discovery only; not analysed with a non-prespecified set")

PROVENANCE_OLD = ("Because the head site was never clumped, its signal is reported "
                  "as genome-wide-significant SNPs from the deposited top-hits file "
                  "(20 at p<5×10⁻⁸), documenting that the exclusion is principled "
                  "rather than instrument-driven.")
PROV_MARK = "**Provenance note (P0-2).**"
PROV_BLOCK = """**Provenance note (P0-2).** The five deferred sites were not excluded because
the 1000G EUR reference panel was unavailable. That panel is a public resource and
was used throughout this study: `code/output/genetics/strict_clump_summary.csv`
records successful strict clumping for the five BMD sites entering MR
(arms/femur_neck/leg/lumbar/total; n_in_panel ≈ n_gws; 20/28/26/23/35 retained
instruments) and for OA_knee (116 retained loci), and
`code/output/genetics/OA_knee_plink.log` records "116 clumps formed from 1970 top
variants" (--clump-r2 0.001, --clump-kb 10000) against that same reference. The
five deferred sites (femoral total, spine total, pelvis, rib, trunk) showed
comparable discovery signal (229–345 GWS loci) but were not carried through the
strict-clumping step in the primary analysis pass; they were retained in the LDSC
discovery analysis (all 78 r_g pairs include them) and not advanced to
confirmatory MR, so causal claims remain scoped to the entered sites. An earlier
draft attributed this to an "unavailable panel"; that phrasing was inaccurate and
has been removed. No reported β/SE/p/OR/CI depends on this wording."""


def normalize_provenance(t):
    """Ensure exactly one PROV_BLOCK, placed right after PROVENANCE_OLD.

    Robust to 0, 1 or N pre-existing copies (repairs the duplicate-injection
    bug from the first run of this script).
    """
    # strip every existing block (and the blank line that follows it)
    while PROV_MARK in t:
        i = t.index(PROV_MARK)
        j = t.find(PROV_BLOCK, i)
        if j == i:
            end = i + len(PROV_BLOCK)
        else:
            # marker present but body differs: cut to next double newline
            end = t.find("\n\n", i)
            end = len(t) if end == -1 else end + 2
        # absorb one trailing '\n' too
        if end < len(t) and t[end] == "\n":
            end += 1
        t = t[:i] + t[end:]
    # insert exactly one after PROVENANCE_OLD
    if PROVENANCE_OLD not in t:
        print("  [S12 provenance] MISSING anchor PROVENANCE_OLD")
        return t
    t = t.replace(PROVENANCE_OLD, PROVENANCE_OLD + "\n\n" + PROV_BLOCK, 1)
    print("  [S12 provenance] normalized to exactly 1 copy")
    return t


def apply_triples(text, triples, label):
    changed = 0
    for name, old, new in triples:
        if new in text and old not in text:
            print(f"  [{label}] {name}: already applied")
            continue
        hits = text.count(old)
        if hits == 0:
            print(f"  [{label}] {name}: MISSING anchor ({hits})")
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


def main():
    text = open(SRC, encoding="utf-8").read()

    # --- word-budget guard (both tokenisers) ---
    dwl = sum(len(words_wl(n)) - len(words_wl(o)) for _, o, n in BODY)
    dna = sum(len(words_narrow(n)) - len(words_narrow(o)) for _, o, n in BODY)
    print(f"[budget] word-like delta={dwl:+d}, narrow delta={dna:+d}")
    if dwl > 0 or dna > 0:
        raise SystemExit("ABORT: body edits would increase word count")

    # --- docs/08 source ---
    print("[docs/08] body")
    text, _ = apply_triples(text, BODY, "body")
    open(SRC, "w", encoding="utf-8", newline="\n").write(text)
    shutil.copyfile(SRC, MIRROR)
    assert open(SRC, "rb").read() == open(MIRROR, "rb").read()
    print("[check] mirror == source: True")

    # --- docx (run-level) ---
    for p in DOCX:
        if not os.path.exists(p):
            print(f"  [{os.path.basename(p)}] MISSING FILE")
            continue
        edit_docx(p, BODY, os.path.basename(p))

    # --- S12 dual supplements ---
    for p in S12:
        t = open(p, encoding="utf-8").read()
        t = normalize_provenance(t)
        t, _ = apply_triples(t, [
            ("S12-note", S12_NOTE_OLD, S12_NOTE_NEW),
        ], os.path.basename(os.path.dirname(p)) + "/S12")
        n = t.count(REASON_OLD)
        if n:
            t = t.replace(REASON_OLD, REASON_NEW)
            print(f"  [S12 reason] APPLIED ({n} rows)")
        else:
            print(f"  [S12 reason] {'already applied' if REASON_NEW in t else 'MISSING'}")
        # tidy any runs of >2 blank lines left by provenance (de)duplication
        t = re.sub(r"\n{3,}", "\n\n", t)
        open(p, "w", encoding="utf-8", newline="\n").write(t)
    assert open(S12[0], "rb").read() == open(S12[1], "rb").read()
    print("[check] S12 dual copies byte-identical: True")

    # --- CSV source of S12 ---
    t = open(CSV, encoding="utf-8").read()
    n = t.count(REASON_OLD)
    if n:
        t = t.replace(REASON_OLD, REASON_NEW)
        open(CSV, "w", encoding="utf-8", newline="").write(t)
        print(f"  [CSV reason] APPLIED ({n} rows)")
    else:
        print(f"  [CSV reason] {'already applied' if REASON_NEW in t else 'MISSING'}")
    print("456 DONE")


if __name__ == "__main__":
    main()
