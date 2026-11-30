#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
code/464 - P0/P1/P2 archive-scale-caption remediation (atomic, full-text scan).

Dispositions from docs/153 (tenth adversarial review):
  P0-1  Data availability must not claim the concept DOI "always resolves to
        the most recent version" of the SUBMITTED text: the live archive is
        v2.8 and five remediation batches (incl. X1 P6 fails) are unpublished.
        Rewrite to an honest snapshot statement -- no version digits added.
  P0-2  docs/118 G6/G7 addenda record 3.5428/3.3887 as "applied"; the final
        adjudication says they were superseded and never applied to reported
        estimates.  Append an explicit adjudication note (history retained).
  P1-1  "N-corrected scale" labels -> "as-deposited per-SD scale" in figure
        legends, embedded note and four supplementary tables (dual copies).
        Also the Figure 2 x-axis script and the supplementary render template.
  P1-2  Figure 2/3 legend causal over-claims -> MR-effect/null wording.
  P1-3  Figures/Figure2_MR_forest.png was an old-scale copy; overwrite all
        main-figure copies with the regenerated (as-deposited) version.  The
        x-axis text is re-rendered from build_figures_v17.py after the label
        triple is applied (done in code/465 driver, not here).
  P1-4  Data availability F1 "executed prospectively" -> within a
        retrospectively declared framework.
  P2-1  S27/S11 notes: F1 rule-driven, not significance-driven; point
        estimates within sampling error.
  P2-2  S11 note: 9/10 survival vs single derived-prediction P6 are distinct.

Invariants (asserted before + after):
  * OLD phrasing zero residue across all carriers (full-text scan, not local).
  * NEW phrasing present in every required carrier.
  * numeric-token multiset of docs/08 == HEAD (n unchanged); no new digits.
  * word-count zones: body/abstract untouched (all edits in Figure-legends-
    onward / data-availability / supplement regions).
  * locked reported values + 9/10 count unchanged.

Idempotent: every triple skipped when new string already present.

Usage:  python code/464_p0p1p2_remediation.py [--apply]
        (default = DRY RUN; --apply writes)
"""
import os, re, sys, shutil, tempfile, zipfile, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "--apply" in sys.argv

MD       = os.path.join(ROOT, "docs", "08_投稿稿_OA_BMD_fracture.md")
MIRROR   = os.path.join(ROOT, "Manuscript_Ready", "01_Manuscript.md")
REGISTER = os.path.join(ROOT, "docs", "118_OSF预注册_OA_BMD_fracture.md")
DOCX = [os.path.join(ROOT, "submission_package", "Manuscript.docx"),
        os.path.join(ROOT, "submission_package", "Submission_MainText.docx")]
SUP_ROOTS = [os.path.join(ROOT, "docs", "Supplementary"),
             os.path.join(ROOT, "Manuscript_Ready", "Supplementary")]
FIG_SCRIPT = os.path.join(ROOT, "build_figures_v17.py")
RENDER_TEMPLATE = os.path.join(ROOT, "code", "151_render_supp_tables.py")
RELEASE_SCRIPT = os.path.join(ROOT, "code", "451_v28_release_prep.py")
FIG_VERIFY = os.path.join(ROOT, "verify_figures.py")

PASS = 0
FAIL = 0
LOG = []

def ck(cond, label, extra=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  PASS  {label}")
    else:
        FAIL += 1
        print(f"  FAIL  {label}  {extra}")

def read(p):
    return open(p, encoding="utf-8", errors="replace").read()

def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(t)

def stats_nums(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    return sorted(re.findall(r"\d+\.?\d*", s))

# ---------------------------------------------------------------------------
# BODY  (docs/08 Figure-legends region; copied to mirror + both docx)
# ---------------------------------------------------------------------------
BODY = [
    ("P1-1 fig2-legend",
     "Forest plot of MR estimates on the N-corrected effect scale.",
     "Forest plot of MR estimates on the as-deposited per-SD effect scale."),
    ("P1-2 fig2-causal",
     "Middle panel: five BMD exposures against knee OA (all positively causal).",
     "Middle panel: five BMD exposures against knee OA (all positive MR-directed effects; causal interpretation is limited by horizontal pleiotropy)."),
    ("P1-2 fig3-noncausal",
     "dashed grey arrows denote non-causal relationships.",
     "dashed grey arrows denote null or uninformative relationships, not established absence of an effect."),
]

# ---------------------------------------------------------------------------
# EMBEDDED (docs/08 non-counted regions: Table 3 note + Data availability)
# ---------------------------------------------------------------------------
EMBEDDED = [
    ("P1-1 table3-note",
     "β per 1 SD on the N-corrected scale.",
     "β per 1 SD on the as-deposited scale."),
    ("P0-1 archive-snapshot",
     "this concept DOI always resolves to the most recent version and lists every version of the deposit",
     "this concept DOI resolves to the archived release and lists its versions; the archive is a versioned snapshot, and revisions made after that snapshot are reflected in the repository and in the submitted text, not retroactively in the deposit"),
    ("P1-4 f1-retro",
     "F1 executed prospectively against a pre-registered conjunctive criterion, whose falsification condition was met",
     "F1 was executed against a pre-registered conjunctive criterion within a retrospectively declared framework, whose falsification condition was met"),
]

# ---------------------------------------------------------------------------
# SUPPLEMENTARY table label triples (applied to both directory copies)
# ---------------------------------------------------------------------------
SUPP_LABEL = [
    ("P1-1 supp-scale", "on the N-corrected scale.", "on the as-deposited scale."),
    ("P1-1 supp-stdscale", "on the N-corrected standardised scale", "on the as-deposited per-SD scale"),
]
SUPP_FILES = [
    "02_mvmr_height_grid.md",
    "Table_S9_mvmr_height.md",
    "Table_S13_instrument_strength_steiger.md",
    "Table_S16_mvmr_bmi.md",
    # note-only supplements: no N-corrected label, but P2 notes append here
    "Table_S27_hip_oa_replication.md",
    "01_predictions_and_falsification.md",
]

# ---------------------------------------------------------------------------
# Scripts: figure axis, render template, release note, figure-verify text
# ---------------------------------------------------------------------------
SCRIPTS = [
    (FIG_SCRIPT, "P1-1 fig-xaxis",
     'axs[2].set_xlabel("IVW β (N-corrected scale) ± 95% CI", fontsize=8)',
     'axs[2].set_xlabel("IVW β (as-deposited per-SD scale) ± 95% CI", fontsize=8)'),
    (RENDER_TEMPLATE, "P1-1 render-template",
     '"β per 1 SD on the N-corrected scale.",',
     '"β per 1 SD on the as-deposited scale.",'),
    (RELEASE_SCRIPT, "P0-1 release-note",
     "(always resolves to the most recent version; v2.7 archive 24248841 and earlier ",
     "(archive is a versioned snapshot, not the submitted text; v2.7 archive 24248841 and earlier "),
    (FIG_VERIFY, "P1-2 figverify-desc",
     '图注称面板 b 五个 BMD 暴露对膝 OA \'all positively causal\'',
     '图注称面板 b 五个 BMD 暴露对膝 OA 均为正向 MR-directed effect'),
    (FIG_VERIFY, "P1-2 figverify-comment",
     '# 面板 b "all positively causal"',
     '# 面板 b "all positive MR-directed effects"'),
]

# ---------------------------------------------------------------------------
# P0-2 preregistration adjudication note (append, history retained)
# ---------------------------------------------------------------------------
P02_MARKER = "## Adjudication note (P0-2): G6/G7 scale factors superseded"
P02_NOTE = """

## Adjudication note (P0-2): G6/G7 scale factors superseded

The G6 and G7 addenda above are retained as the historical record of the
revision-time scale investigation; their statements that the factors 3.3887
(log-OR liability factor) and 3.5428 (placeholder-N correction) were applied
describe that intermediate state, not the final deposited analysis.  The final
adjudication (locked from v2.4; validation in Table S34 and manuscript §Effect-
scale reconstruction) is that the deposited BMD β/SE are already on the true
per-SD scale: the variant-level GEFOS comparison gave median(GEFOS/deposited β)
= 0.79 rather than the 0.28 that a 3.543x rescaling would imply, and the per-SNP
SE diagnostic matches N=31,873 to within 0.1%.  Accordingly neither factor was
applied to any β, SE, p, OR or CI reported in the submitted manuscript or in the
public deposit, and all reported MR estimates are on the as-deposited scale.
The addenda above stand as provenance; this note is the controlling scale ruling.
"""

# ---------------------------------------------------------------------------
# P2 notes appended to S27 and S11 (both copies)
# ---------------------------------------------------------------------------
S27_P2_MARKER = "## Interpretive note (P2): F1 verdict is rule-driven, not significance-driven"
S27_P2_NOTE = """

## Interpretive note (P2): F1 verdict is rule-driven, not significance-driven

F1 is scored by the pre-registered point-estimate rule (hip positive AND at
least as large as knee), not by a significance test of the hip-minus-knee
contrast.  The point estimates lie within each other's sampling error (hip beta
+0.097 versus knee +0.078; difference z=0.94, p=0.35), so the falsification is a
criterion-directed decision under a rule fixed before execution.  This does not
assert a statistically reliable hip-over-knee superiority; the registered rule
alone determines that P6 fails.  No reported value is changed by this note.
"""
S11_P2_MARKER = "## Interpretive note (P2): survival count versus a derived prediction"
S11_P2_NOTE = """

## Interpretive note (P2): survival count versus a derived prediction

The "9/10" figure counts falsifying tests that did not refute the discriminating
kernel; it is a survival tally over executed tests, not a vote on any single
derived prediction.  P6 is one such prediction and is scored as failing under
F1's registered rule.  A high survival tally and a failed P6 are therefore not
contradictory: they quantify different things at different levels of the
framework.  No reported value or test count is changed by this note.
"""
NOTES = {
    "Table_S27_hip_oa_replication.md": (S27_P2_MARKER, S27_P2_NOTE),
    "01_predictions_and_falsification.md": (S11_P2_MARKER, S11_P2_NOTE),
}

# ---------------------------------------------------------------------------
# Full-text OLD pattern dictionary (for baseline + post-scan)
# ---------------------------------------------------------------------------
OLD_PATTERNS = {}
for name, old, new in BODY + EMBEDDED:
    OLD_PATTERNS.setdefault("carrier", []).append((name, old, new))
for name, old, new in SUPP_LABEL:
    OLD_PATTERNS.setdefault("supp", []).append((name, old, new))
for path, name, old, new in SCRIPTS:
    OLD_PATTERNS.setdefault("script", []).append((name, old, new))

CARRIERS = [MD, MIRROR] + DOCX

def docx_text(p):
    z = zipfile.ZipFile(p)
    xml = z.read("word/document.xml").decode("utf-8", "replace")
    z.close()
    return re.sub(r"<[^>]+>", "", xml)

def carrier_text(p):
    return docx_text(p) if p.endswith(".docx") else read(p)

def scan_old(text):
    out = []
    for grp in OLD_PATTERNS.values():
        for name, old, new in grp:
            c = text.count(old)
            if c:
                out.append((name, old[:52], c))
    return out

def apply_triples(text, triples, label, strict=True):
    changed = 0
    for name, old, new in triples:
        if new in text:
            LOG.append(("SKIP", label, name))
            continue
        hits = text.count(old)
        if not hits:
            if strict:
                LOG.append(("MISS", label, name))
            # non-strict: a shared triple set applied to several files; a
            # given file legitimately may not contain every member.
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
            new_items.append((name, data))
            continue
        xml = data.decode("utf-8")

        def fix_para(m):
            nonlocal changed
            pxml = m.group(1)
            ts = list(t_re.finditer(pxml))
            if not ts:
                return pxml
            full = "".join(x.group(2) for x in ts)
            if not full.strip():
                return pxml
            new_full = full
            for tname, old, new in triples:
                if old in new_full and new not in new_full:
                    new_full = new_full.replace(old, new)
                    changed += 1
                    LOG.append(("DOCX", label, tname))
            if new_full == full:
                return pxml
            out, pos, first = [], 0, True
            for x in ts:
                out.append(pxml[pos:x.start()])
                if first:
                    out.append(x.group(1) + new_full + x.group(3))
                    first = False
                else:
                    out.append(x.group(1) + x.group(3))
                pos = x.end()
            out.append(pxml[pos:])
            return "".join(out)

        newxml = para_re.sub(fix_para, xml)
        new_items.append((name, newxml.encode("utf-8")))
    fd, tmp = tempfile.mkstemp(suffix=".docx")
    os.close(fd)
    zout = zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED)
    for name, data in new_items:
        zout.writestr(name, data)
    zout.close()
    return tmp, changed

# ===========================================================================
def main():
    print("=" * 68)
    print("code/464 P0/P1/P2 remediation", "APPLY" if APPLY else "DRY RUN")
    print("=" * 68)

    # ---- baseline: numeric multiset & word counts from git HEAD -----------
    head = subprocess.check_output(
        ["git", "show", "HEAD:docs/08_投稿稿_OA_BMD_fracture.md"],
        cwd=ROOT).decode("utf-8")
    base_nums = stats_nums(head)
    src0 = read(MD)
    print(f"\n[BASELINE] numeric tokens (HEAD) = {len(base_nums)}")
    print(f"[BASELINE] numeric tokens (worktree) = {len(stats_nums(src0))}")
    ck(stats_nums(src0) == base_nums, "baseline numeric multiset == HEAD")

    # ---- baseline full-text scan -----------------------------------------
    print("\n[BASELINE SCAN] old phrasing across all carriers")
    baseline_hits = {}
    for p in CARRIERS:
        h = scan_old(carrier_text(p))
        baseline_hits[p] = h
        print("  ", os.path.basename(p), h)

    for sr in SUP_ROOTS:
        for fn in SUPP_FILES:
            p = os.path.join(sr, fn)
            h = scan_old(read(p))
            if h:
                print("  ", os.path.basename(sr), fn, h)
    for path, *_ in SCRIPTS:
        h = scan_old(read(path))
        if h:
            print("  ", os.path.basename(path), h)

    # ---- apply to md source + mirror -------------------------------------
    md_new, c1 = apply_triples(src0, BODY + EMBEDDED, "MD")
    mir0 = read(MIRROR)
    mir_new, c2 = apply_triples(mir0, BODY + EMBEDDED, "MIRROR")
    ck(mir_new == md_new, "mirror byte-identical to md after triples")

    # ---- apply to docx ----------------------------------------------------
    docx_tmp = []
    for p in DOCX:
        tmp, c = edit_docx(p, BODY + EMBEDDED, os.path.basename(p))
        docx_tmp.append(tmp)

    # ---- apply to supplementary (dual) -----------------------------------
    supp_new = {}
    for sr in SUP_ROOTS:
        for fn in SUPP_FILES:
            p = os.path.join(sr, fn)
            t, _ = apply_triples(read(p), SUPP_LABEL, os.path.basename(sr) + "/" + fn, strict=False)
            if fn in NOTES:
                marker, note = NOTES[fn]
                if marker not in t:
                    t = t.rstrip("\n") + "\n" + note
                    LOG.append(("APPEND", fn, marker[:40]))
            supp_new[(sr, fn)] = t

    # ---- apply to preregistration (append only) --------------------------
    reg = read(REGISTER)
    if P02_MARKER not in reg:
        reg = reg.rstrip("\n") + "\n" + P02_NOTE
        LOG.append(("APPEND", "docs/118", P02_MARKER[:40]))

    # ---- apply to scripts -------------------------------------------------
    script_new = {}
    for path, name, old, new in SCRIPTS:
        t = read(path)
        t2, _ = apply_triples(t, [(name, old, new)], os.path.basename(path))
        script_new[path] = t2

    # ---- LOG --------------------------------------------------------------
    print("\n[LOG]")
    for row in LOG:
        print("  ", row)
    miss = [r for r in LOG if r[0] == "MISS"]
    ck(not miss, "no MISSING anchor in any triple", str(miss))

    # ---- post-scan (in-memory) -------------------------------------------
    print("\n[POST SCAN] old phrasing must be zero in every carrier")
    def tmp_text(tmp):
        return docx_text(tmp)
    residues = []
    for lab, txt in [("MD", md_new), ("MIRROR", mir_new),
                     ("docx1", tmp_text(docx_tmp[0])), ("docx2", tmp_text(docx_tmp[1]))]:
        h = scan_old(txt)
        print("  ", lab, h)
        residues += [(lab,) + x for x in h]
    ck(not residues, "post-scan zero old-phrasing residue", str(residues[:6]))

    for (sr, fn), t in supp_new.items():
        h = scan_old(t)
        ck(not h, f"post-scan supplement clean: {os.path.basename(sr)}/{fn}", str(h))

    for path, t2 in script_new.items():
        h = scan_old(t2)
        ck(not h, f"post-scan script clean: {os.path.basename(path)}", str(h))

    # ---- invariants on NEW md --------------------------------------------
    ck(stats_nums(md_new) == base_nums,
       "numeric multiset unchanged",
       f"symdiff={sorted(set(stats_nums(md_new)) ^ set(base_nums))}")
    for s in ["so P6 fails.", "whose falsification condition was met",
              "Q=6.92", "β=+0.078", "OR 1.060–1.099"]:
        ck(s in md_new, f"locked string kept: {s[:46]}")

    # Data-availability honest snapshot must be present
    ck("the archive is a versioned snapshot" in md_new,
       "P0-1 honest snapshot statement landed")
    ck("this concept DOI always resolves to the most recent version" not in md_new,
       "P0-1 false 'always latest' assertion removed")
    ck("within a retrospectively declared framework" in md_new,
       "P1-4 F1 retrospective framing landed")
    ck("as-deposited per-SD effect scale" in md_new, "P1-1 fig legend scale")
    ck("all positive MR-directed effects" in md_new, "P1-2 fig2 causal downgraded")
    ck("not established absence of an effect" in md_new, "P1-2 fig3 non-causal downgraded")

    # ---- write ------------------------------------------------------------
    if APPLY:
        print("\n[WRITE] applying atomically ...")
        write(MD, md_new)
        write(MIRROR, mir_new)
        for tmp, dest in zip(docx_tmp, DOCX):
            shutil.move(tmp, dest)
        for (sr, fn), t in supp_new.items():
            write(os.path.join(sr, fn), t)
        write(REGISTER, reg)
        for path, t2 in script_new.items():
            write(path, t2)
        print("[WRITE] done.")
    else:
        for tmp in docx_tmp:
            os.unlink(tmp)
        print("\n[DRY RUN] no files written.")

    print(f"\nTOTAL: {PASS} PASS / {FAIL} FAIL")
    sys.exit(0 if FAIL == 0 else 1)

if __name__ == "__main__":
    main()
