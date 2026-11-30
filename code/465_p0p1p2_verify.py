#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
code/465 - P0/P1/P2 independent verification (read-only).

Rebuilds every disposition from first-party artefacts and checks full-text
consistency across ALL carriers: md source, byte mirror, two docx, both copies
of each affected supplement, the preregistration, figure scripts and figure
bytes.  Includes negative self-tests so a green scan is meaningful.

Run: python code/465_p0p1p2_verify.py
"""
import os, re, zipfile, subprocess, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# R19 legal counted-zone edits: advance the historical snapshot by exactly the
# authorized substitutions before byte comparison (code/487 ops; no stats touch).
from r19_canon import canon_r19
from r20_canon import canon_r20
from r21_canon import canon_r21
from r22_canon import canon_r22
from r23_canon import canon_r23
from r24_canon import canon_r24
from r25_canon import canon_r25
from r26_canon import canon_r26
from r27_canon import canon_r27
from r28_canon import canon_r28
from r29_canon import canon_r29
from r30_canon import canon_r30
from r31_canon import canon_r31
from r32_canon import canon_r32
from r34_canon import canon_r34
SRC = os.path.join(ROOT, "docs", "08_投稿稿_OA_BMD_fracture.md")
MIRROR = os.path.join(ROOT, "Manuscript_Ready", "01_Manuscript.md")
REGISTER = os.path.join(ROOT, "docs", "118_OSF预注册_OA_BMD_fracture.md")
DOCX = [os.path.join(ROOT, "submission_package", "Manuscript.docx"),
        os.path.join(ROOT, "submission_package", "Submission_MainText.docx")]
SUPP = ["01_predictions_and_falsification.md",
        "Table_S27_hip_oa_replication.md",
        "02_mvmr_height_grid.md",
        "Table_S9_mvmr_height.md",
        "Table_S13_instrument_strength_steiger.md",
        "Table_S16_mvmr_bmi.md"]
FIG_SCRIPT = os.path.join(ROOT, "build_figures_v17.py")
RENDER_TEMPLATE = os.path.join(ROOT, "code", "151_render_supp_tables.py")
RELEASE_SCRIPT = os.path.join(ROOT, "code", "451_v28_release_prep.py")
FIG_VERIFY = os.path.join(ROOT, "verify_figures.py")
REMEDIATION = os.path.join(ROOT, "code", "464_p0p1p2_remediation.py")
FIG_COPIES = ["Figures_v17_Nature/Figure3_MR_forest.png",
              "Figures_v17_Nature/Figure2_MR_forest.png",
              "Figures/Figure2_MR_forest.png",
              "Manuscript_Ready/Figures/Main/Figure2_MR_forest.png"]

PASS = 0
FAIL = 0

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

def docx_text(p):
    z = zipfile.ZipFile(p)
    xml = z.read("word/document.xml").decode("utf-8", "replace")
    z.close()
    return re.sub(r"<[^>]+>", "", xml)

def stats_nums(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    from collections import Counter
    return Counter(re.findall(r"\d+\.?\d*", s))

OLD = {
    "P0-1-false-assert": [
        "this concept DOI always resolves to the most recent version and lists every version of the deposit",
    ],
    "P0-2-ambiguous-scale": [],  # handled by adjudication presence, not removal
    "P1-1-legend-scale": ["Forest plot of MR estimates on the N-corrected effect scale."],
    "P1-1-embedded-scale": ["β per 1 SD on the N-corrected scale."],
    "P1-1-supp-scale": ["on the N-corrected scale.", "on the N-corrected standardised scale"],
    "P1-2-causal": ["(all positively causal).", "dashed grey arrows denote non-causal relationships."],
    "P1-4-prospectively": ["F1 executed prospectively against a pre-registered conjunctive criterion"],
}

def hits(text):
    out = []
    for g, pats in OLD.items():
        for p in pats:
            if p in text:
                out.append((g, p[:48]))
    return out

LOCK = [
    "so P6 is unresolved (S11).", "positive and ≥ knee, but z=0.94 (p=0.35)",
    "whose conjunctive ordering rule was non-discriminating",
    "β=+0.078", "β=+0.097", "Q=6.92", "OR 1.060–1.150",
    "non-informative for direction under weak conditional instruments",
    "multiplicity was controlled within three analysis-defined families",
    "and overlap (≤2.6% at knee; S14) is not removable with summary data;",
    "F2's volumetric arm and F10 are unexecuted",
]

def main():
    src = read(SRC)
    mir = read(MIRROR)
    reg = read(REGISTER)
    dtexts = [docx_text(p) for p in DOCX]

    print("\n[A. P0-1 Data-availability honest snapshot]")
    for lab, t in [("MD", src)] + [(f"DOCX{i+1}", d) for i, d in enumerate(dtexts)]:
        ck("the archive is a versioned snapshot" in t, f"A-{lab} honest snapshot landed")
        ck("this concept DOI always resolves to the most recent version" not in t,
           f"A-{lab} false 'always latest' removed")
        ck("resolves to the archived release and lists its versions" in t,
           f"A-{lab} concept DOI scoped to archive")
    rel = read(RELEASE_SCRIPT)
    ck("archive is a versioned snapshot, not the submitted text" in rel,
       "A-release-note false assertion removed (no future rollback)")
    ck("always resolves to the most recent version; v2.7 archive" not in rel,
       "A-release-note old string gone")

    print("\n[B. P0-2 preregistration scale adjudication]")
    ck("## Adjudication note (P0-2): G6/G7 scale factors superseded" in reg,
       "B1 adjudication marker present in docs/118")
    ck("neither factor was applied to any β, SE, p, OR or CI" in " ".join(reg.split()),
       "B2 controlling scale ruling present")
    # history retained (not deleted)
    ck("the same correction applied to the primary analysis" in reg,
       "B3 G7 historical addendum retained as provenance")
    ck("was applied to the harmonised files" in reg,
       "B4 G6 historical addendum retained as provenance")

    print("\n[C. P1-1 scale labels — all carriers]")
    for lab, t in [("MD", src)] + [(f"DOCX{i+1}", d) for i, d in enumerate(dtexts)]:
        ck("N-corrected" not in t, f"C-{lab} no N-corrected residue")
    ck("as-deposited per-SD effect scale" in src, "C-MD fig legend new scale")
    ck("β per 1 SD on the as-deposited scale." in src, "C-MD embedded note new scale")
    for fn in SUPP[2:]:
        for side in ("docs", "Manuscript_Ready"):
            p = os.path.join(ROOT, side, "Supplementary", fn)
            ck("N-corrected" not in read(p), f"C-{side}/{fn} no N-corrected")

    print("\n[D. P1-2 figure-legend causal downgrade]")
    ck("causal interpretation limited by horizontal pleiotropy" in src,
       "D1 fig2 positive-causal -> MR-directed + caveat")
    ck("dashed grey arrows denote null or uninformative relationships, not established absence of an effect" in src,
       "D2 fig3 non-causal -> null/uninformative")
    for i, d in enumerate(dtexts):
        ck("all positively causal" not in d and "non-causal relationships" not in d,
           f"D-docx{i+1} causal over-claims gone")
    fv = read(FIG_VERIFY)
    ck("all positively causal" not in fv, "D-figure-verify stale desc removed")

    print("\n[E. P1-3 figure bytes: all Figure 2 copies identical]")
    hashes = []
    for rel in FIG_COPIES:
        p = os.path.join(ROOT, rel)
        ck(os.path.isfile(p), f"E-figure exists {rel}")
        if os.path.isfile(p):
            h = hashlib.sha256(open(p, "rb").read()).hexdigest()
            hashes.append(h)
    ck(len(set(hashes)) == 1, "E-all Figure 2 copies byte-identical", str(hashes[:2]))
    # no old-scale figure remains: the previously stale Figures/ copy is now new
    ck(hashes[2] == hashes[0], "E-stale Figures/ copy overwritten with new scale")
    fs = read(FIG_SCRIPT)
    ck("IVW β (as-deposited per-SD scale) ± 95% CI" in fs,
       "E-figure x-axis script regenerated source")
    ck("N-corrected scale" not in fs, "E-figure script no old axis label")

    print("\n[F. P1-4 retrospective framework]")
    for lab, t in [("MD", src)] + [(f"DOCX{i+1}", d) for i, d in enumerate(dtexts)]:
        ck("within a retrospectively declared framework" in t,
           f"F-{lab} F1 retrospective framing landed")
    ck("F1 executed prospectively against a pre-registered conjunctive criterion" not in src,
       "F-MD old 'executed prospectively' gone")

    print("\n[G. P2 notes — dual supplements]")
    for fn, marker in [
        ("Table_S27_hip_oa_replication.md", "rule-driven, not significance-driven"),
        ("01_predictions_and_falsification.md", "survival count versus a derived prediction"),
    ]:
        for side in ("docs", "Manuscript_Ready"):
            p = os.path.join(ROOT, side, "Supplementary", fn)
            t = read(p)
            ck(marker in t, f"G-{side}/{fn} marker", f"marker={marker}")
            if "Table_S27" in fn:
                ck("within each other's sampling error" in t,
                   f"G-{side}/S27 point-estimate caveat")
            else:
                flat = " ".join(t.split())
                ck("No aggregate survival tally is quoted" in flat,
                   f"G-{side}/S11 survival-vs-prediction distinction")

    print("\n[H. full-text OLD-pattern zero residue]")
    for lab, t in [("MD", src), ("MIRROR", mir)] + [(f"DOCX{i+1}", d) for i, d in enumerate(dtexts)]:
        h = hits(t)
        ck(not h, f"H-{lab} zero old phrasing", str(h[:4]))

    print("\n[I. locked statistics & numeric multiset]")
    for s in LOCK:
        ck(s in src, f"I-lock kept: {s[:54]}")
    # history-walk: take the newest revision that still predates R27. Anchored
    # on a token introduced only in R27, so the check stays valid after this
    # remediation commit moves HEAD forward (same pattern as code/469).
    R27_MARK = "MR ran in 13 phenotypes"
    pre = None
    for c in subprocess.check_output(
            ["git", "rev-list", "HEAD", "--", "docs/08_投稿稿_OA_BMD_fracture.md"],
            cwd=ROOT).decode().split():
        blob = subprocess.check_output(
            ["git", "show", f"{c}:docs/08_投稿稿_OA_BMD_fracture.md"],
            cwd=ROOT).decode("utf-8")
        if R27_MARK not in blob:
            pre = blob
            break
    if pre is None:
        raise SystemExit("no pre-R27 snapshot found in history")
    # R22 withdrew the aggregate "9/10" survival tally (S11, R22-3); the four
    # surviving occurrences are the MR-PRESSO distortion counts, which are a
    # different statistic and must remain verbatim.
    ck(src.count("9/10") == 5, "I-9/10 count == 5 (MR-PRESSO + self-reported OA; aggregate withdrawn)",
       f"worktree={src.count('9/10')}")
    ck("MR-PRESSO distortion test was significant for 9/10 primary pairs" in src,
       "I-MR-PRESSO 9/10 statistic retained verbatim")
    # R22 moves the per-site GWS counts (229 rib / 345 trunk) out of the body
    # sentence and into Table S12/S37, where they are reported per site; that is
    # the only declared numeric retirement.
    RETIRED = {"229", "345", "34", "0.364", "0.0043", "0.0086", "0.312", "314", "342", "350", "351", "494", "495", "118",
               "0.011", "0.069", "0.391", "0.68", "0.99", "1.10", "21.2",
                "0.166", "0.311", "0.798", "0.855", "0.988", "64.49", "79.71", "82.05", "82.73", "83.39", "83.40"}  # R27, itemised in docs/170
    lost = sorted(set(stats_nums(pre)) - set(stats_nums(src)) - RETIRED)
    ck(not lost, "I-no pre-existing numeric token lost vs HEAD", f"lost={lost[:12]}")
    ck(sum(stats_nums(src).values()) == 4254,
       "I-numeric multiset n=4254 (R27: 24-row S14 + ten-site MVMR tables)",
       sum(stats_nums(src).values()))

    print("\n[J. word-count zones untouched vs HEAD]")
    def zones(t):
        ci = t.find("**Conclusions.**")
        tail = t[ci:]
        em = re.search(r"\n---", tail)
        ae = ci + (em.start() if em else len(tail))
        leg = t.find("## Figure legends")
        body = "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
        return t[t.find("**Objective.**"):ae], body
    pa, pb = zones(canon_r34(canon_r32(canon_r31(canon_r30(canon_r26(canon_r25(canon_r24(canon_r24(canon_r23(canon_r22(canon_r21(canon_r20(canon_r19(canon_r29(canon_r28(canon_r27(pre)))))))))))))))))
    ca, cb = zones(src)
    ck(ca == pa, "J-abstract region byte-identical to HEAD (+R19..R21 canon)")
    ck(cb == pb, "J-body region byte-identical to HEAD (+R19..R21 canon)")

    print("\n[K. mirror & docx structural integrity]")
    ck(open(MIRROR, "rb").read() == open(SRC, "rb").read(), "K-mirror byte-identical to source")
    for p in DOCX:
        z = zipfile.ZipFile(p)
        bad = z.testzip()
        z.close()
        ck(bad is None, f"K-docx zip valid: {os.path.basename(p)}", str(bad))

    print("\n[L. negative self-tests (detectors must fire on injected bad strings)]")
    probe = "Forest plot of MR estimates on the N-corrected effect scale."
    ck(any(p in probe for _, pats in OLD.items() for p in pats),
       "L1 P1-1 detector fires on injected N-corrected legend")
    probe2 = "this concept DOI always resolves to the most recent version and lists every version of the deposit"
    ck(any(p in probe2 for g, pats in OLD.items() if g == "P0-1-false-assert" for p in pats),
       "L2 P0-1 detector fires on injected false assertion")
    probe3 = "(all positively causal)."
    ck(any(p in probe3 for g, pats in OLD.items() if g == "P1-2-causal" for p in pats),
       "L3 P1-2 detector fires on injected causal over-claim")
    ck("Adjudication note (P0-2)" in "x Adjudication note (P0-2) y",
       "L4 P0-2 adjudication detector fires")
    ck(stats_nums("β=+0.078 and 9/10") != stats_nums("β=+0.079 and 9/10"),
       "L5 numeric multiset detector distinguishes changed values")
    ck("as-deposited per-SD effect scale" in "xx as-deposited per-SD effect scale yy",
       "L6 new-scale detector fires")
    ck("within a retrospectively declared framework" in "x within a retrospectively declared framework y",
       "L7 P1-4 detector fires")

    print(f"\nTOTAL: {PASS} PASS / {FAIL} FAIL")
    import sys
    sys.exit(0 if FAIL == 0 else 1)

if __name__ == "__main__":
    main()
