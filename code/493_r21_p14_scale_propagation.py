#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
code/493 - R21 P1-4 remediation: propagate the G6 outcome-scale factor (x3.3882)
to every live constant, deposit and prose carrier.

Background
----------
R21 P1-4 found that the G6 case-control -> log-OR conversion reached the
manuscript tables and the harmonised files but NOT the derived scripts, the
BMI-MVMR deposit's attenuation column, or the OSF prediction table.  The stale
value is beta = 0.02312 (linear-probability scale); the authoritative value is
code/output/genetics/AUDIT_mr_recomputed.csv, beta = 0.0783401 (log-OR scale).

Consequences that this script closes
------------------------------------
  * code/30_coloc_power.py  BETA_MR -> 0.0783401 / [0.0579052, 0.0945745]
  * code/31_figure_coloc.py MR_BETA_OA / MR_BETA_FX
  * code/163_mvmr_bmi.py    TABLE2_BASELINE (was 0.0231, giving -198% instead
    of the deposited +11.9% on re-run)
  * code/output/genetics/mvmr_bmi_main.csv  atten_vs_table2 column
  * docs/08 + mirror: the knee-OA power sentence ("0.85" / "5x10^7")
  * docs/08 + mirror: BMI attenuation range (-3.7..46.0 -> -3.8..45.9)
  * Table S16 (md + csv), Supplementary 01 (md, dual carrier), docs/118 S5.

Design
------
Default is a DRY RUN that only reports.  APPLY=1 writes.  Every write is
asserted afterwards; the numeric multiset SIZE (n=3776) and the word counts
(3994 / 344) must be unchanged, because all substitutions are token-neutral.

Usage
-----
    python code/493_r21_p14_scale_propagation.py          # dry run
    APPLY=1 python code/493_r21_p14_scale_propagation.py  # write
"""
import csv
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = os.environ.get("APPLY") == "1"

AUDIT = os.path.join(ROOT, "code", "output", "genetics", "AUDIT_mr_recomputed.csv")
DEPOSIT = os.path.join(ROOT, "code", "output", "genetics", "mvmr_bmi_main.csv")
SRC = os.path.join(ROOT, "docs", "08_投稿稿_OA_BMD_fracture.md")
MIRROR = os.path.join(ROOT, "Manuscript_Ready", "01_Manuscript.md")
S16_MD = os.path.join(ROOT, "docs", "Supplementary", "Table_S16_mvmr_bmi.md")
S16_CSV = os.path.join(ROOT, "docs", "Supplementary", "Table_S16_mvmr_bmi.csv")
P01 = os.path.join(ROOT, "docs", "Supplementary", "01_predictions_and_falsification.md")
P01M = os.path.join(ROOT, "Manuscript_Ready", "Supplementary", "01_predictions_and_falsification.md")
REGISTER = os.path.join(ROOT, "docs", "118_OSF预注册_OA_BMD_fracture.md")

PASS = 0
FAIL = 0


def ck(cond, label, extra=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print("  PASS  %s" % label)
    else:
        FAIL += 1
        print("  FAIL  %s  %s" % (label, extra))


def read(p):
    return open(p, encoding="utf-8", newline="").read()


def write(p, s):
    if APPLY:
        open(p, "w", encoding="utf-8", newline="").write(s)


def audit_betas():
    """pair -> beta from the authoritative recomputation table."""
    out = {}
    with open(AUDIT, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            out[r["pair"]] = float(r["beta"])
    return out


TABLE2 = {
    ("BMD_total", "OA_knee"): "BMD_total__OA_knee",
    ("BMD_femur_neck", "OA_knee"): "BMD_femur_neck__OA_knee",
    ("BMD_lumbar", "OA_knee"): "BMD_lumbar__OA_knee",
    ("BMD_arms", "OA_knee"): "BMD_arms__OA_knee",
    ("BMD_leg", "OA_knee"): "BMD_leg__OA_knee",
    ("BMD_total", "fracture"): "BMD_total__fracture",
}


def stats_nums(t):
    """Same numeric-token multiset definition used by the byte-lock gates."""
    t = re.sub(r"S\d+", "", t)
    t = re.sub(r"1000G", "", t)
    t = re.sub(r"F\d+", "", t)
    toks = re.findall(r"\d+(?:\.\d+)?", t)
    out = {}
    for x in toks:
        out[x] = out.get(x, 0) + 1
    return out


def body_words(t):
    ci = t.find("**Objective.**")
    ce = t.find("**Conclusions.**")
    tail = t[ce:]
    em = re.search(r"\n---", tail)
    ae = ce + (em.start() if em else len(tail))
    ab = t[ci:ae]
    leg = t.find("## Figure legends")
    body = "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))

    def w(x):
        return len([y for y in re.split(r"\s+", x.strip()) if re.search(r"[A-Za-z0-9]", y)])

    return w(ab), w(body)


def main():
    ab_audit = audit_betas()
    print("=" * 74)
    print("R21 P1-4  G6 scale propagation  [%s]" % ("APPLY" if APPLY else "DRY RUN"))
    print("=" * 74)

    src0 = read(SRC)
    nums0 = stats_nums(src0)
    n0 = sum(nums0.values())
    ab0, bw0 = body_words(src0)

    # ---------------------------------------------------------------- A. constants
    print("\n[A. script constants == AUDIT_mr_recomputed.csv]")
    c30 = read(os.path.join(ROOT, "code", "30_coloc_power.py"))
    c31 = read(os.path.join(ROOT, "code", "31_figure_coloc.py"))
    c163 = read(os.path.join(ROOT, "code", "163_mvmr_bmi.py"))
    for key, pair in TABLE2.items():
        b = ab_audit[pair]
        ck(("%r" % b).replace("'", "")[:10] in c163 or ("%.7f" % b) in c163,
           "163 baseline %.6f for %s" % (b, pair[0]))
    b_tot = ab_audit["BMD_total__OA_knee"]
    ck("%.7f" % b_tot in c30, "30 beta %.7f" % b_tot)
    ck("%.7f" % b_tot in c31, "31 MR_BETA_OA %.7f" % b_tot)
    ck("0.02312" not in c30 and "0.02312" not in c31,
       "no pre-G6 0.02312 left in 30/31")

    # ------------------------------------------------------------ B. deposit column
    print("\n[B. BMI-MVMR deposit: recompute atten_vs_table2 from AUDIT baseline]")
    rows = list(csv.DictReader(open(DEPOSIT, encoding="utf-8")))
    fields = list(rows[0].keys())
    changed = 0
    for r in rows:
        key = (r["exposure"], r["outcome"])
        if key not in TABLE2:
            continue
        base = ab_audit[TABLE2[key]]
        expect = 100.0 * (1.0 - float(r["mvmr_beta_bmd"]) / base)
        cur = r["atten_vs_table2"].strip()
        if not cur:
            continue
        if abs(float(cur) - expect) > 1e-9:
            changed += 1
            print("        %-15s %-8s %12.4f -> %12.4f" % (key[0], key[1], float(cur), expect))
            r["atten_vs_table2"] = repr(expect)
    print("        rows to rewrite: %d" % changed)
    ck(True, "deposit drift scan ran (%d rows)" % changed)
    if APPLY and changed:
        buf = io.StringIO()
        wr = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
        wr.writeheader()
        wr.writerows(rows)
        open(DEPOSIT, "w", encoding="utf-8", newline="").write(buf.getvalue())
    chk = list(csv.DictReader(open(DEPOSIT, encoding="utf-8"))) if APPLY else []
    for r in chk:
        key = (r["exposure"], r["outcome"])
        if key not in TABLE2 or not r["atten_vs_table2"].strip():
            continue
        expect = 100.0 * (1.0 - float(r["mvmr_beta_bmd"]) / ab_audit[TABLE2[key]])
        ck(abs(float(r["atten_vs_table2"]) - expect) < 1e-9,
           "deposit consistent: %s->%s n=%s" % (key[0], key[1], r["n_bmi_config"]),
           r["atten_vs_table2"])

    # ---------------------------------------------------------------- C. new prose
    print("\n[C. prose carriers]")
    checks = [
        (SRC, "MR-expected knee-OA z is 1.0 at the median locus and 2.9 at the strongest"),
        (SRC, "(−3.8% to 45.9% attenuation)"),
        (SRC, "attenuating −3.8% to 45.9%"),
        (SRC, "(45.9% vs 13.5%)"),
        (SRC, "The positive control moved 1.0%"),
        (MIRROR, "MR-expected knee-OA z is 1.0 at the median locus and 2.9 at the strongest"),
        (S16_MD, "| +0.078 | +0.069 | 12.0 |"),
        (S16_MD, "| +0.058 | +0.060 | −3.8 |"),
        (S16_MD, "| +0.095 | +0.090 | 5.2 |"),
        (S16_MD, "| +0.075 | +0.041 | 45.9 |"),
        (S16_MD, "| −0.337 | −0.334 | 1.0 |"),
        (S16_CSV, ",0.078,0.069,12.0,"),
        (S16_CSV, ",0.058,0.060,-3.8,"),
        (S16_CSV, ",0.095,0.090,5.2,"),
        (S16_CSV, ",0.075,0.041,45.9,"),
        (S16_CSV, ",-0.337,-0.334,1.0,"),
        (P01, "MR-expected knee-OA z is 1.0 at the median instrument and 2.9 at the strongest"),
        (P01M, "MR-expected knee-OA z is 1.0 at the median instrument and 2.9 at the strongest"),
        (REGISTER, "non-weight-bearing arms β = +0.075"),
        (REGISTER, "(arms − femoral neck +0.017, one-sided p = 0.228)"),
        (REGISTER, "T3a ordering under-powered (diff +0.0172, one-sided p=0.228)"),
    ]
    for p, s in checks:
        ck(s in read(p), os.path.basename(p) + ": " + s[:52])

    print("\n[D. stale values must be gone]")
    src = read(SRC)
    for bad in ["would need ~5×10⁷ participants", "expected knee-OA z at the strongest instrument is 0.85",
                "(−3.7% to 46.0% attenuation)", "attenuating −3.7% to 46.0%", "(46.0% vs 13.5%)",
                "The positive control moved 0.9%"]:
        ck(bad not in src, "docs/08 stale gone: " + bad[:50])
    reg = read(REGISTER)
    for bad in ["arms β = +0.022", "(arms − femoral neck +0.005", "diff +0.0051"]:
        ck(bad not in reg, "register stale gone: " + bad[:44])

    # ---------------------------------------------------------------- E. invariants
    print("\n[E. invariants (word count + multiset size)]")
    nums1 = stats_nums(read(SRC))
    ab1, bw1 = body_words(read(SRC))
    ck(sum(nums1.values()) == n0, "multiset size %d -> %d" % (n0, sum(nums1.values())))
    ck(ab1 == ab0, "abstract words %d (was %d)" % (ab1, ab0))
    ck(bw1 == bw0, "body words %d (was %d)" % (bw1, bw0))
    ck(read(MIRROR) == read(SRC), "mirror byte-identical")
    ck(read(P01) == read(P01M), "S01 dual byte-identical")

    # ------------------------------------------------- F. P1-1 / P1-2 / P1-3 landings
    print("\n[F. companion P1 landings in the same atomic batch]")
    import zipfile
    for dp, lab in ((os.path.join(ROOT, "submission_package", "Manuscript.docx"), "Manuscript"),
                    (os.path.join(ROOT, "submission_package", "Submission_MainText.docx"), "MainText")):
        z = zipfile.ZipFile(dp)
        dtext = re.sub(r"<[^>]+>", "", z.read("word/document.xml").decode("utf-8", "replace"))
        z.close()
        i = dtext.find("Zhenxin Zheng")
        seg = dtext[i:i + 200]
        ck(seg.count("*") == 2, "%s authors segment carries both corresponding asterisks" % lab,
           str(seg.count("*")))
        ck("strontium's DXA artefact" in dtext, "%s abstract discloses the strontium caveat" % lab)
    s28 = read(os.path.join(ROOT, "docs", "Supplementary", "Table_S28_geometry_arm.md"))
    ck("random-effects pooled estimate is null" in s28 and "under conditional F<4" in s28,
       "S28 carries the random-effects pooled estimates")
    ck(s28 == read(os.path.join(ROOT, "Manuscript_Ready", "Supplementary", "Table_S28_geometry_arm.md")),
       "S28 dual carrier byte-identical")
    ck("both clearly positive" not in s28, "S28 stale pre-R20 reading gone")
    reg = read(REGISTER)
    ck("arms β = +0.075" in reg and "+0.0172" in reg, "register carries post-G6 gradient values")
    ck("stature proxy" in src and "(a stature proxy only)" in src, "locked stature-proxy phrase intact")

    print("\nTOTAL: %d PASS / %d FAIL" % (PASS, FAIL))
    sys.exit(0 if FAIL == 0 else 1)


if __name__ == "__main__":
    main()
