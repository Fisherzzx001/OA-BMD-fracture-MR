#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
458_m1m4_remediation.py -- M1-M4 (method-conclusion misalignment) remediation.

Four MAJOR findings from the design-dimension adversarial re-review:

  M1  The MVMR collider caveat lived only in Methods (L61: "conditioning on
      them can act as collider conditioning ... read MVMR attenuation as a
      sensitivity bound, not a deconfounded effect"), but the Abstract
      conclusion (L29) and the Discussion conclusion (L101) still presented
      "67-91% independent of height and not BMI-mediated" as a clean finding.
      => Put the collider/sensitivity-bound qualification INTO both conclusions.

  M2  The Abstract Results (L27) called the 9.5-33.2% height attenuation "a
      lower bound for size", but height indexes stature, not bone width or
      geometry (L81/S28), so the "lower bound" has no design guarantee.
      => Relabel as a stature proxy in the abstract; full argument in S9 note.

  M3  The positive control was described as "anchored by" (L57) and having
      "behaved as expected" (L67) and the "external anchor" (S34), while the
      same paragraph says it "bounds rather than certifies" and L67 itself
      reports a non-null femoral-neck Egger intercept (p=0.018). The GEFOS
      1.55 comparator is heel-eBMD, not the DXA areal-BMD exposure (different
      measurement / cohort / munge pipeline): a circular, cross-phenotype anchor.
      => Use "bounded by" / "directionally concordant"; full argument in S34 note.

  M4  L99 called the multiplicity families "analysis-defined", but the
      independent preregistration (docs/118 section 8) prospectively fixed both
      families and alpha=0.005 for the ten pairwise contrasts. Calling them
      analyst-defined was a self-inflicted multiplicity-gateway accusation.
      => "preregistered families"; evidence in S33 note.

All changes are wording/scope ONLY: zero reported beta/SE/p/OR/CI changes, zero
statistical re-runs. Word budget: body is at 3994/4000 (only 6 words headroom)
and docx at 3999/4000 (1 word). All body edits are net word-DECREASING under
BOTH tokenisers (148 Word-like and 336 narrow); the guard aborts before any
write otherwise. Detailed arguments go into supplementary notes (not counted by
the body word gates).

Four carriers: docs/08 source + byte mirror + two docx (run-level).
Supplement notes are injected into both docs/ and Manuscript_Ready/ copies.
Idempotent: applying twice is a no-op.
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

# --- body edits (word-counted) ---
BODY = [
    # M1 - abstract conclusion
    ("M1-abs-concl",
     "67–91% of the joint effect independent of height and not BMI-mediated.",
     "67–91% survives height/BMI conditioning as a collider-prone sensitivity bound."),
    # M2 - abstract results
    ("M2-abs-results",
     "(a lower bound for size)",
     "(a stature proxy only)"),
    # M3 - effect-scale paragraph
    ("M3-L57",
     "The absolute per-SD scale is anchored by the BMD",
     "The absolute per-SD scale is bounded by the BMD"),
    # M3 - positive-control results paragraph
    ("M3-L67",
     "The positive control behaved as expected:",
     "The positive control was directionally concordant:"),
    # M4 - limitations
    ("M4-L99",
     "within two analysis-defined families",
     "within two preregistered families"),
    # M1 - discussion conclusion
    ("M1-L101",
     "67–91% is height- and BMI-independent, with conditional F2 analysis non-informative",
     "67–91% is height-/BMI-independent (collider-prone sensitivity bound); F2 non-informative"),
    # M4 - LDSC methods (word-neutral)
    ("M4-L51", "correction family 1 of two analysis-defined multiplicity families",
     "correction family 1 of two preregistered multiplicity families"),
]

# --- embedded figure-legend / table-note region in docs/08 (NOT word-counted;
#     L105 onward is after '## Figure legends', so 148/336 body gates exclude it) ---
EMBEDDED = [
    ("M2-L210", "a lower bound for total size", "a stature-proxy-attributable share"),
    ("M3-L650", "remains the external anchor of the absolute per-SD scale",
     "only partly bounds the absolute per-SD scale"),
]

# --- supplementary notes (NOT word-counted; dual copies) ---
S9_NOTE_OLD = ""  # append to EOF (S9 ends with a table row, no trailing note)
S9_NOTE_NEW = (
    "\n\n## Interpretive note (M1-M2): collider caveat and the stature-proxy limit\n"
    "Height indexes stature, not bone width or "
    "geometric arrangement, so the 9.5-33.2% attenuation bounds only the "
    "stature-attributable share; it does not bound total skeletal size, and the "
    "67-91% residual is not identified as bone mass (F2 geometry in Table S28 "
    "is non-informative: conditional F below 4 in all but one mode). Because "
    "height and BMI are themselves skeletal-system traits, conditioning on them "
    "can be collider conditioning on the BMD-to-OA path; the attenuation and the "
    "residual are therefore read as sensitivity bounds, not deconfounded effect "
    "partitioning. This is the caveat stated in Methods section 2 and now carried "
    "into both conclusions. No reported beta/SE/p/OR/CI depends on this wording.\n\n"
    "Generated by `code/163_mvmr_height.py`"
)

S34_ANCHOR_OLD = "remains the external anchor of the absolute per-SD scale"
S34_ANCHOR_NEW = "only partly bounds the absolute per-SD scale"

S34_NOTE = (
    "\n\n## Interpretive note (M3): why the positive control bounds, not certifies\n"
    "The BMD-to-fracture positive control (OR 1.40; femoral-neck 1.42) is compared "
    "with the external GEFOS fracture estimate (OR 1.55), but these are not the same "
    "phenotype measured the same way: the exposure here is DXA areal BMD in UK "
    "Biobank, whereas GEFOS 1.55 is a femoral-neck DXA-BMD estimate from a different "
    "consortium and pipeline; the comparator is site-/cohort-mismatched, not "
    "modality-mismatched. The 8-23% log-odds gap "
    "therefore confounds a true cross-phenotype difference with any scale error and "
    "cannot be attributed to scale alone, but is quantitatively consistent with exposure-side inflation; the control provides a cross-site "
    "approximation that bounds the absolute magnitude rather than certifying it. "
    "The comparator is further weakened by the control's own directional pleiotropy: "
    "the femoral-neck-to-fracture MR-Egger intercept is non-null (p=0.018; main-text "
    "Table S14), so a nominally 'successful' positive control does not "
    "establish absence of horizontal pleiotropy for the pipeline. These limits are "
    "why the scale claim is limited to 'bounded by' / 'partly bounds' rather than "
    "'bounded by' / 'partly bounds'. The variant-level per-SD validation (Section B) "
    "and the +/-20% sensitivity remain the substantive scale evidence and are "
    "unchanged; no reported estimate is altered by this wording."
)

S33_NOTE = (
    "\n\n## Interpretive note (M4): multiplicity families were preregistered\n"
    "The main text previously described family 1 (78 r_g pairs) and family 2 (ten "
    "primary MR pairs, Bonferroni alpha=0.005) as 'analysis-defined'. This understated "
    "the design: the independent preregistration (`docs/118_OSF预注册_OA_BMD_fracture.md`, "
    "section 8 'Statistical thresholds') prospectively specified 'FDR < 0.05, with "
    "Bonferroni reported for pairwise contrasts' and 'nominal p reported with "
    "Bonferroni alpha = 0.005 for the ten pairwise contrasts'. Section 2 of that "
    "register further fixes LDSC across 78 pairs and MR across ten pairs as the "
    "confirmatory analyses, with P1-P6/F1-F10 declared as derived predictions and "
    "registered tests. The two correction families are therefore preregistered, "
    "not selected after seeing the results. Colocalisation (31 tests), the PRESSO "
    "distortion tests and the MVMR grids remain explicitly exploratory / sensitivity "
    "diagnostics in the same register and are not absorbed into either confirmatory "
    "family; the '2/5 under random effects' figure is reported for both families "
    "rather than presented as a family-2 pass. No reported beta/SE/p/OR/CI is changed."
)

SUPPLEMENTS = [
    # (filename, list of (name, old, new)); new == "" means append note to EOF
    ("Table_S9_mvmr_height.md", [("S9-note", S9_NOTE_OLD, S9_NOTE_NEW)]),
    ("Table_S34_m1_scale_reconstruction_validation.md", [
        ("S34-anchor", S34_ANCHOR_OLD, S34_ANCHOR_NEW),
        ("S34-note", "", S34_NOTE),  # append if marker absent
    ]),
    ("Table_S33_review_remediation.md", [
        ("S33-note", "", S33_NOTE),  # append if marker absent
    ]),
]


def words_wl(s):
    return [t for t in s.split() if re.search(r"[^\W_]", t, re.UNICODE)]


def words_narrow(s):
    return re.findall(r"[A-Za-z][A-Za-z0-9'\-]*", s)


def apply_triples(text, triples, label):
    changed = 0
    for name, old, new in triples:
        if old == "":
            marker = new.strip()[:40]
            if marker in text:
                print(f"  [{label}] {name}: already present")
                continue
            text = text.rstrip("\n") + new
            changed += 1
            print(f"  [{label}] {name}: APPLIED (appended)")
            continue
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

    # --- word-budget guard (both tokenisers, body edits must not increase) ---
    dwl = sum(len(words_wl(n)) - len(words_wl(o)) for _, o, n in BODY)
    dna = sum(len(words_narrow(n)) - len(words_narrow(o)) for _, o, n in BODY)
    print(f"[budget] body word-like delta={dwl:+d}, narrow delta={dna:+d}")
    if dwl > 0 or dna > 0:
        raise SystemExit("ABORT: body edits would increase word count")

    # --- docs/08 source + byte mirror ---
    print("[docs/08] body")
    text, _ = apply_triples(text, BODY, "body")
    print("[docs/08] embedded legends/notes (not word-counted)")
    text, _ = apply_triples(text, EMBEDDED, "embedded")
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

    # --- supplementary notes (dual copies) ---
    for fn, triples in SUPPLEMENTS:
        for sub in ("docs", "Manuscript_Ready"):
            p = os.path.join(ROOT, sub, "Supplementary", fn)
            if not os.path.exists(p):
                print(f"  [{sub}/{fn}] MISSING")
                continue
            t = open(p, encoding="utf-8").read()
            t, _ = apply_triples(t, triples, f"{sub}/{fn}")
            open(p, "w", encoding="utf-8", newline="\n").write(t)
        a = open(os.path.join(ROOT, "docs", "Supplementary", fn), "rb").read()
        b = open(os.path.join(ROOT, "Manuscript_Ready", "Supplementary", fn), "rb").read()
        assert a == b, f"dual copy mismatch: {fn}"
        print(f"[check] {fn} dual copies identical: True")

    print("458 DONE")


if __name__ == "__main__":
    main()
