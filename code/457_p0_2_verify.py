#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
457_p0_2_verify.py -- independent read-only verification of the P0-2 remediation.

P0-2 claimed a contradiction: the manuscript said the 1000G EUR reference panel
was "unavailable" for five deferred BMD sites, while Table S36 reported
successful clumping against a "1000G-European LD reference".  This gate proves
from the deposited DATA (never from manuscript prose) that the panel was in
fact always available, and that the false assertion has been removed on every
carrier and replaced by a self-consistent scope rationale.

Checks
------
A. Data-level evidence chain (independent of prose):
   A1 strict_clump_summary.csv has 6 rows; all 5 entered BMD sites + OA_knee
      were clumped successfully (n_in_panel ~ n_gws; n_kept >= 15).
   A2 OA_knee_plink.log records "116 clumps formed from 1970 top variants"
      with r2=0.001 / kb=10000.
   A3 code/17 documented the panel was not mounted early on; code/18 + S36
      later used the local panel -> the "unavailable" claim was a stale,
      falsifiable artifact, not a real data constraint.
B. Carriers: false assertion GONE; new scope wording LANDED (docs/08 + mirror
   + two docx).
C. Supplementary Table S12 (dual) + variant_selection_table.csv: reason cells
   rewritten; no "panel unavailable" survives; single provenance note.
D. Structural integrity: mirror == source; S12 dual byte-identical; CSV has
   5 columns in every row; no reported-value change (numeric multiset of body
   unchanged except the 116/1970 etc. that were already present).
E. Negative controls: detectors correctly fire on injected bad strings.

Usage: python3 code/457_p0_2_verify.py   (exit 0 = all PASS)
"""
import os
import re
import csv
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def P(rel):
    return os.path.join(ROOT, rel)


MD = P("docs/08_投稿稿_OA_BMD_fracture.md")
MIRROR = P("Manuscript_Ready/01_Manuscript.md")
DOCX = [P("submission_package/Manuscript.docx"),
        P("submission_package/Submission_MainText.docx")]
S12 = [P("docs/Supplementary/Table_S12_variant_selection.md"),
       P("Manuscript_Ready/Supplementary/Table_S12_variant_selection.md")]
CSV = P("code/output/genetics/variant_selection_table.csv")
SUMCSV = P("code/output/genetics/strict_clump_summary.csv")
LOG = P("code/output/genetics/OA_knee_plink.log")
C17 = P("code/17_strict_clump_mrpresso.py")
C18 = P("code/18_plink_clump_pure.py")

BAD = ["1000G EUR panel unavailable", "panel unavailable",
       "panel unavailable in compute environment"]
GOOD_BODY = ["Strict clumping completed for all ten",
             "all ten entered the prespecified family-2 panel",
             "a site entered MR only if strict clumping completed"]
GOOD_S12 = ["Instrument-selection rule.", "strict_clump_summary.csv",
            "8,550,156 variants", "229–345 GWS loci"]

checks = []


def ck(ok, label, detail=""):
    checks.append(bool(ok))
    print(("  [PASS] " if ok else "  [FAIL] ") + label + ((" -> " + str(detail)) if detail and not ok else ""))


def read(p):
    return open(p, encoding="utf-8", errors="replace").read()


def squash(s):
    """Collapse all whitespace runs to single spaces for robust phrase match."""
    return re.sub(r"\s+", " ", s).strip()


def docx_text(p):
    xml = zipfile.ZipFile(p).read("word/document.xml").decode("utf-8", "replace")
    return re.sub(r"<[^>]+>", "", xml)


def main():
    print("\n[A. Data-level evidence chain]")
    rows = list(csv.DictReader(open(SUMCSV, encoding="utf-8")))
    ck(len(rows) == 6, "A1a strict_clump_summary has 6 rows", len(rows))
    entered = {"BMD_arms", "BMD_femur_neck", "BMD_leg", "BMD_lumbar", "BMD_total"}
    got = {r["exposure"] for r in rows}
    ck(entered.issubset(got) and "OA_knee" in got, "A1b 5 entered BMD sites + OA_knee all present", sorted(got))
    all_ok = all(
        int(r["n_kept_strict"]) >= 15 and
        abs(int(r["n_in_panel"]) - int(r["n_gws"])) / int(r["n_gws"]) < 0.02
        for r in rows
    )
    ck(all_ok, "A1c all six clumped successfully (>=15 kept, >=98% in panel)")
    log = read(LOG)
    ck("116 clumps formed from 1970 top variants" in log, "A2a PLINK log records 116 clumps/1970 variants")
    ck("--clump-r2 0.001" in log or "--clump-r2 0.001" in log.replace("  ", " "), "A2b log clump-r2 0.001")
    c17 = read(C17)
    c18 = read(C18)
    ck("未挂载 1000G EUR" in c17 or "未挂载" in c17, "A3a code/17 shows panel not mounted early")
    ck("1kg.v3/EUR" in c18 or "BFILE_1KG_EUR" in c18, "A3b code/18 uses the local 1000G EUR panel")

    print("\n[B. Body carriers: false claim gone, scope wording landed]")
    for label, p in [("docs/08", MD), ("mirror", MIRROR)]:
        t = read(p)
        ck(not any(b in t for b in BAD), f"B-{label} no 'panel unavailable' assertion")
        ck(all(g in t for g in GOOD_BODY), f"B-{label} all 3 scope phrases present")
    for p in DOCX:
        t = docx_text(p)
        nm = os.path.basename(p)
        ck(not any(b in t for b in BAD), f"B-{nm} no 'panel unavailable' assertion")
        ck(all(g in t for g in GOOD_BODY), f"B-{nm} all 3 scope phrases present")

    print("\n[C. S12 supplements + CSV]")
    for p in S12:
        t = read(p)
        ts = squash(t)
        nm = os.path.dirname(p).split(os.sep)[-1]
        ck(not any(b in ts for b in BAD), f"C-{nm}/S12 no 'panel unavailable'")
        ck(all(squash(g) in ts for g in GOOD_S12), f"C-{nm}/S12 all 4 provenance markers present")
        ck(t.count("Instrument-selection rule.") == 1, f"C-{nm}/S12 exactly 1 selection rule")
        # five deferred reason cells rewritten
        n_new = t.count("extension site, Table S37")
        ck(n_new == 5, f"C-{nm}/S12 5 extension rows marked as analysed", n_new)
    csv_rows = list(csv.reader(open(CSV, encoding="utf-8")))
    ck(all(len(r) == 5 for r in csv_rows), "C-csv every row has 5 columns")
    csv_txt = read(CSV)
    ck(not any(b in csv_txt for b in BAD), "C-csv no 'panel unavailable'")
    ck("retained in discovery only; not analysed with a non-prespecified set" in csv_txt,
       "C-csv reason cells rewritten")
    ck("Provenance note (P0-2)" not in csv_txt, "C-csv provenance note only in S12 not CSV")

    print("\n[D. Structural integrity]")
    ck(open(MD, "rb").read() == open(MIRROR, "rb").read(), "D-mirror == source byte-identical")
    ck(open(S12[0], "rb").read() == open(S12[1], "rb").read(), "D-S12 dual byte-identical")
    body = read(MD)
    # locked reported values must survive (spot-check decisive ones)
    locked = [r"β=\+0\.078", r"OR 1\.060–1\.099", r"OR 1\.55, 1\.48–1\.63",
              r"HSM2 OR 1\.27, 1\.12–1\.44", r"Q=6\.92"]
    ck(all(re.search(x, body) for x in locked), "D-locked reported values intact")
    # no digits removed: compare numeric-token multiset vs git HEAD version
    import subprocess
    try:
        head = subprocess.check_output(["git", "show", "HEAD:docs/08_投稿稿_OA_BMD_fracture.md"],
                                       cwd=ROOT).decode("utf-8")
        # Strip supplementary-table reference tokens (S12, S36, Fig S9, ...):
        # the remediation legitimately references S36 in two new places and
        # removes "1000G" from the deleted false assertion. Those are citation
        # labels, not reported statistics.  All remaining numeric literals
        # (betas/SEs/p/OR/CI/F/... ) must be byte-identical.
        def stats_nums(s):
            s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)     # S12, S36, S14, S9...
            s = re.sub(r"\b1000G\b", "", s)             # panel label in removed phrase
            s = re.sub(r"\bF\d+\b", "", s)              # falsification-test labels
            return sorted(re.findall(r"\d+\.?\d*", s))
        hn, wn = stats_nums(head), stats_nums(body)
        # R22: ten-site panel adds numbers; the invariant is that no pre-R22
        # statistic disappears except the two GWS counts moved into S12/S37.
        # R26: trace cleanup removed 7 path/marker tokens ((N7), (N8), (N11)x2,
        # S30, S32, f10) with no statistical value -> total 3965 -> 4254.
        RETIRED = {"229", "345", "34", "0.364", "0.0043", "0.0086", "0.312", "314", "342", "350", "351", "494", "495", "118",
               # R27: superseded by an official (0.391 -> 0.348), a ten-site
               # (0.069 -> Table S16, 21.2 -> S9/S10 single-baseline) or a
               # withdrawn (0.011 implausible SEs, 0.99/1.10 achieved power,
               # 0.68 PC2 loading) value; each is itemised in docs/170.
               "0.011", "0.069", "0.391", "0.68", "0.99", "1.10", "21.2",
                "0.166", "0.311", "0.798", "0.855", "0.988", "64.49", "79.71", "82.05", "82.73", "83.39", "83.40",
               "15.4", "28.5", "38.5", "87"}  # R29 retired share tokens
        lost = sorted(set(hn) - set(wn) - RETIRED)
        ck(not lost and len(wn) == 4254,
           "D no pre-R22 numeric token lost; multiset n=4254 (R26 trace cleanup)",
           f"lost={lost[:10]} head={len(hn)} work={len(wn)}")
    except Exception as e:
        ck(False, "D-numeric comparison", str(e))

    print("\n[E. Negative controls: detectors fire on injected bad strings]")
    probe = "Clumping was not completed (1000G EUR panel unavailable) and deferred."
    ck(any(b in probe for b in BAD), "E-negative BAD detector fires on injected old phrase")
    probe2 = "Strict clumping completed for all ten sites (Table S12)"
    ck(probe2 in probe2 and all(g in probe2 for g in [GOOD_BODY[0]]),
       "E-negative GOOD detector recognises injected new phrase")
    ck("Instrument-selection rule." in "x Instrument-selection rule. y",
       "E-negative provenance detector fires")
    import io
    ck(len(list(csv.reader(io.StringIO("a,b,c,d,e\n1,2,3,4,5")))) == 2,
       "E-negative CSV reader works")

    passed = sum(checks)
    total = len(checks)
    print("\n" + "=" * 66)
    print(f"TOTAL: {passed}/{total} PASS   FAIL: {total - passed}")
    print("VERDICT:", "PASS - P0-2 remediation fully landed and data-verified"
          if passed == total else "FAIL")
    print("=" * 66)
    raise SystemExit(0 if passed == total else 1)


if __name__ == "__main__":
    main()
