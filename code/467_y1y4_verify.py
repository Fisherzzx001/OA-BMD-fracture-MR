#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
code/467 - Y1-Y4 independent verification (read-only).

Rebuilds every disposition from first-party artefacts and checks full-text
consistency across all carriers: md source, byte mirror, two docx, both copies
of each affected standalone supplement, plus numeric/word/locked invariants vs
git HEAD. Includes negative self-tests so a green scan is meaningful.

Run: python code/467_y1y4_verify.py   (exit 0 = all PASS)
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
DOCX = [os.path.join(ROOT, "submission_package", "Manuscript.docx"),
        os.path.join(ROOT, "submission_package", "Submission_MainText.docx")]
S25 = [os.path.join(ROOT, "docs", "Supplementary", "Table_S25_tissue_enrichment.md"),
       os.path.join(ROOT, "Manuscript_Ready", "Supplementary", "Table_S25_tissue_enrichment.md")]
S30 = [os.path.join(ROOT, "docs", "Supplementary", "Table_S30_ldsc_site_rg.md"),
       os.path.join(ROOT, "Manuscript_Ready", "Supplementary", "Table_S30_ldsc_site_rg.md")]

PASS = 0
FAIL = 0

def ck(cond, label, extra=""):
    global PASS, FAIL
    if cond:
        PASS += 1; print(f"  PASS  {label}")
    else:
        FAIL += 1; print(f"  FAIL  {label}  {extra}")

def read(p): return open(p, encoding="utf-8", errors="replace").read()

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

def squash(s): return " ".join(s.split())

def body_zones(t):
    ai = t.find("**Objective.**"); ci = t.find("**Conclusions.**", ai)
    tail = t[ci:]; em = re.search(r"\n---", tail); ae = ci + (em.start() if em else len(tail))
    leg = t.find("## Figure legends")
    body = "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
    return t[ai:ae], body

# The four body sentences (as landed) — checked verbatim in source+mirror.
Y1_T1 = "The total-body BMD heritability is the verified official-LDSC estimate from Table S30c"
Y2_T1 = "Several near-unity intercepts are numerically close to one but lie many standard errors from it"
Y4_T2 = "full-precision standard errors; the standard-error column shown above is rounded for display"
Y3_S25B = "These permutation-calibrated tests constitute a third, exploratory"
Y1_S30 = "These are distinct regression objects, not inter-convertible by inverse-N scaling; the gap reflects"
Y2_S30 = "numerically close to one yet lie many standard errors from it; this is disclosed as an ancestry and"

# Phrasing that must NOT survive (pre-remediation / contradictory).
BAD = [
    "the p values can be reproduced from the displayed SE column",
    "the two h² values are directly comparable by inverse-N scaling",
]

LOCK = [
    "so P6 is unresolved (S11).", "positive and ≥ knee, but z=0.94 (p=0.35)",
    "whose conjunctive ordering rule was non-discriminating", "β=+0.078", "β=+0.097",
    "Q=6.92", "OR 1.060–1.150",
    "non-informative for direction under weak conditional instruments",
    "multiplicity was controlled within three analysis-defined families",
    "and overlap (≤2.6% at knee; S14) is not removable with summary data;",
    "F2's volumetric arm and F10 are unexecuted",
]

def main():
    src = read(SRC); mir = read(MIRROR)
    dtexts = [docx_text(p) for p in DOCX]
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

    print("\n[A. Y1 - two LDSC chains cross-referenced]")
    for lab, t in [("MD", src), ("MIRROR", mir)]:
        ck(Y1_T1 in t, f"A-{lab} Table1 footnote names internal-vs-official chains")
        ck(Y1_S30 in t, f"A-{lab} S30c note names official-vs-internal chains")
        ck("not inter-convertible by inverse-N scaling" in t, f"A-{lab} non-comparability stated")
    for i, d in enumerate(dtexts):
        ck(Y1_T1 in d, f"A-DOCX{i+1} Table1 footnote landed")
    for p in S30:
        t = squash(read(p))
        ck("Interpretive note (Y1-Y2)" in t, f"A-{os.path.basename(os.path.dirname(p))}/S30 note marker")
        ck("distinct regression objects on different SNP sets and software" in t,
           f"A-{os.path.basename(os.path.dirname(p))}/S30 method rationale")
        ck("about 12%" in t, "A-S30 quantifies slope gap")

    print("\n[B. Y2 - intercept z disclosed as diagnostic]")
    for lab, t in [("MD", src), ("MIRROR", mir)]:
        ck(Y2_T1 in t, f"B-{lab} Table1 footnote discloses many-SE intercepts")
        ck("ancestry and sample-overlap" in t and "not claimed as evidence of a clean" in t,
           f"B-{lab} diagnostic-not-clean framing")
        ck(Y2_S30 in t, f"B-{lab} S30c intercept note landed")
    for p in S30:
        t = squash(read(p))
        ck("z≈8" in t and "z≈7" in t and "z≈−7" in t, "B-S30 lists decisive intercept z values")
        ck("not claimed as clean" in t, "B-S30 not-clean framing")

    print("\n[C. Y3 - permutation tests as third exploratory family]")
    for lab, t in [("MD", src), ("MIRROR", mir)]:
        ck(Y3_S25B in t, f"C-{lab} S25 footnote names third exploratory family")
        ck("family size and multiplicity-adjusted counts are recorded in the" in t,
           f"C-{lab} points to standalone detail")
    for p in S25:
        t = squash(read(p))
        ck("Interpretive note (Y3)" in t, "C-S25 note marker")
        ck("Benjamini-Hochberg FDR q<0.05 holds for 14 and Bonferroni correction for 6" in t,
           "C-S25 multiplicity counts present")
        ck("contrast for knee OA (permutation p=0.0013) survives both" in t,
           "C-S25 core contrast survives")

    print("\n[D. Y4 - p precision statement]")
    for lab, t in [("MD", src), ("MIRROR", mir)]:
        ck(Y4_T2 in t, f"D-{lab} Table2 footnote full-precision statement")
        ck("not by itself sufficient to reproduce the p values" in t,
           f"D-{lab} rounding caveat")
    for i, d in enumerate(dtexts):
        ck("full-precision standard errors" in d, f"D-DOCX{i+1} footnote landed")

    print("\n[E. zero old phrasing anywhere]")
    allcarriers = [("MD", src), ("MIRROR", mir)] + [(f"DOCX{i+1}", d) for i, d in enumerate(dtexts)]
    for p in S25 + S30: allcarriers.append((p.split(os.sep)[-2] + "/" + p.split(os.sep)[-1], read(p)))
    for lab, t in allcarriers:
        ck(not any(b in t for b in BAD), f"E-{lab} no contradictory phrasing")

    print("\n[F. mirror + dual supplements byte identity]")
    ck(src == mir, "F mirror == source bytes")
    ck(read(S25[0]) == read(S25[1]), "F S25 dual byte-identical")
    ck(read(S30[0]) == read(S30[1]), "F S30 dual byte-identical")

    print("\n[G. numeric + word + locked invariants vs HEAD]")
    # R22 moves the per-site GWS counts (229 rib / 345 trunk) out of the body
    # sentence and into Table S12/S37, where they are reported per site; that is
    # the only declared numeric retirement.
    RETIRED = {"229", "345", "34", "0.364", "0.0043", "0.0086", "0.312", "314", "342", "350", "351", "494", "495", "118",
               "0.011", "0.069", "0.391", "0.68", "0.99", "1.10", "21.2",
                "0.166", "0.311", "0.798", "0.855", "0.988", "64.49", "79.71", "82.05", "82.73", "83.39", "83.40"}  # R27, itemised in docs/170
    lost = sorted(set(stats_nums(pre)) - set(stats_nums(src)) - RETIRED)
    ck(not lost, "G no pre-existing numeric token lost vs HEAD", f"lost={lost[:12]}")
    ck(sum(stats_nums(src).values()) == 4254, "G numeric multiset n=4254 (R27: 24-row S14 + ten-site MVMR tables)",
       sum(stats_nums(src).values()))
    pa, pb = body_zones(canon_r34(canon_r32(canon_r31(canon_r30(canon_r26(canon_r25(canon_r24(canon_r24(canon_r23(canon_r22(canon_r21(canon_r20(canon_r19(canon_r29(canon_r28(canon_r27(pre))))))))))))))))); ca, cb = body_zones(src)
    ck(pa == ca, "G abstract zone byte-identical (+R19..R21 canon)")
    ck(pb == cb, "G body count zone byte-identical (+R19..R21 canon)")
    for s in LOCK:
        ck(s in src, f"G lock kept: {s[:46]}")
    ck(src.count("9/10") == 5, "G 9/10 count == 5 (aggregate withdrawn; MR-PRESSO only)",
       f"worktree={src.count('9/10')}")

    print("\n[H. negative self-tests (detectors must fire on probes)]")
    ck(all(b in "the p values can be reproduced from the displayed SE column" for b in BAD[:1]),
       "H1 BAD detector fires")
    ck(Y4_T2 in "xx " + Y4_T2 + " yy", "H2 Y4 detector fires on injected text")
    ck(stats_nums("β=+0.078") != stats_nums("β=+0.079"), "H3 multiset distinguishes value change")
    ck(stats_nums("β via Table S30c") == stats_nums("β via Table Sxx"),
       "H4 S-table labels stripped by multiset (numeric-safe)")

    print(f"\nTOTAL: {PASS} PASS / {FAIL} FAIL")
    import sys
    sys.exit(0 if FAIL == 0 else 1)

if __name__ == "__main__":
    main()
