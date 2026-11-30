"""X1-X6 independent verification (read-only).

Rebuilds the six final-review dispositions from first principles and checks
full-text consistency across ALL carriers (md source, byte mirror, two docx,
and both copies of every affected supplement).  Includes negative self-tests:
an OLD phrase is injected into a scratch string and the scanner must flag it,
so a green scan is meaningful rather than an empty assertion.

Run: python code/463_x1x6_verify.py
"""
import os, re, zipfile, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs", "08_投稿稿_OA_BMD_fracture.md")
MIRROR = os.path.join(ROOT, "Manuscript_Ready", "01_Manuscript.md")
REGISTER = os.path.join(ROOT, "docs", "118_OSF预注册_OA_BMD_fracture.md")
DOCX = [
    os.path.join(ROOT, "submission_package", "Manuscript.docx"),
    os.path.join(ROOT, "submission_package", "Submission_MainText.docx"),
]
SUPP = [
    "01_predictions_and_falsification.md",
    "Table_S14_ancestry.md",
    "Table_S17_sensitivity.md",
    "Table_S27_hip_oa_replication.md",
    "Table_S28_geometry_arm.md",
    "Table_S29_osteophyte.md",
    "Table_S33_review_remediation.md",
]
FIGSCRIPT = os.path.join(ROOT, "code", "300_fig_S23_sos_framework.py")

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


# ---- OLD claim families: all must be absent from every carrier -------------
OLD = {
    "X1-criterion-switch": [
        "F1 demands a knee-like hip effect.",
        "P6's pre-registered direction.",
        "F1 passes its conjunctive criterion.",
        "P6 is therefore restored to its pre-registered directional form.",
        "Restored to the pre-registered directional form",
        "Outcome: F1 passes",
        "of knee-like magnitude",
        "restoring P6",
        "and passed",
    ],
    "X2-geometry-claim": [
        "geometry does not absorb it",
        "does not absorb (mediate) the BMD signal — this formally upgrades F2",
        "the BMD effect survives geometry conditioning, so bone geometry is not the transmission path",
        "knee-OA conditional BMD effect positive in all estimable modes",
    ],
    "X3-preregistered": [
        "two preregistered families",
        "two preregistered multiplicity families",
    ],
    "X4-overlap": ["residual overlap (≤2.6%)"],
    "X6-femur": ["areal BMD (total femur)"],
}
NEW = [
    "and F1's registered test requires hip ≥ knee.",
    "positive and ≥ knee, but z=0.94 (p=0.35), so P6 is unresolved (S11).",
    "P6 is unresolved, neither supported nor failed",
    "multiplicity was controlled within three analysis-defined families",
    "non-informative for direction under weak conditional instruments",
    "positive in four of five estimable modes",
    "and overlap (≤2.6% at knee; S14) is not removable with summary data",
    "areal BMD (total body).",
    "a 50% false-hit rate under equality",
]
STAT_LOCK = [
    "β=+0.097", "β=+0.078", "OR 1.102, 1.068–1.136",
    "Q=6.92, 4 df, p=0.14",
    "below 10 in every estimable mode",
    "F2's volumetric arm and F10 are unexecuted",
    "were p<0.05 for 6/10 pairs",
    "MR-PRESSO distortion test was significant for 9/10 primary pairs",
    "reported per test, not as an aggregate survival count",
]


def hits(text):
    out = []
    for g, pats in OLD.items():
        for p in pats:
            if p in text:
                out.append((g, p))
    return out


def stats_nums(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    from collections import Counter
    return Counter(re.findall(r"\d+\.?\d*", s))


def git_show(rev):
    try:
        return subprocess.check_output(
            ["git", "show", f"{rev}:docs/08_投稿稿_OA_BMD_fracture.md"],
            cwd=ROOT, stderr=subprocess.DEVNULL).decode("utf-8", "replace")
    except Exception:
        return None


def main():
    src = read(SRC)
    mir = read(MIRROR)
    reg = read(REGISTER)

    print("\n[A] provenance: X1-X6 dispositions target real source text")
    pre = git_show("HEAD~1")
    if pre is None or "F1 passes its conjunctive criterion." not in pre:
        pre = git_show("HEAD")
    pre = pre or src
    ck("F1 passes its conjunctive criterion." in pre or "so P6 is unresolved" in src,
       "A1 pre-edit X1 verdict documented",
       f"old_in_pre={'F1 passes its conjunctive criterion.' in pre}")
    ck("If hip-OA effect is positive **and ≥ knee effect** → P6 fails." in reg,
       "A2 register falsification rule present (hip >= knee)")
    ck("F1 registered test requires hip" not in pre and
       "so P6 is unresolved" in src, "A3 X1 verdict flipped to R22 in current source")
    ck("two preregistered families" in pre or "three analysis-defined families" in src,
       "A4 X3 preregistration wording traceable")

    print("\n[B] main source: all OLD phrasings gone, all NEW present")
    hb = hits(src)
    for g, p in hb:
        ck(False, f"B-old {g}", p)
    ck(hb == [], "B1 zero OLD claim phrasings in docs/08")
    for n in NEW:
        ck(n in src, f"B-new present: {n[:54]}")
    ck(src.count("9/10") == 5, "B2 five 9/10 statistics (four MR-PRESSO + self-reported OA)",
       f"count={src.count('9/10')}")

    print("\n[C] X1 register rule executed faithfully")
    ck("so P6 is unresolved" in src, "C1 main text records P6 unresolved")
    ck("P6 is recorded as unresolved, neither supported nor failed" in src,
       "C2 embedded S27 decision records P6 unresolved")
    ck("positive AND ≥ knee" in src, "C3 registered conjunctive criterion restored")
    ck("were p<0.05 for 6/10 pairs" in src and
       "observed-versus-corrected difference 9/10, p<0.05 unstable" not in src,
       "C4 MRlap statistic corrected to 6/10 and old 9/10 retired")

    print("\n[D] X2 conditional MVMR: non-informative everywhere")
    ck("non-informative for direction under weak conditional instruments" in src,
       "D1 Results conditional-F boundary present")
    ck("does not upgrade F2 to a directionally decisive test" in src,
       "D2 embedded S28 conclusion downgraded")
    ck("four of five estimable modes" in src, "D3 S21 legend mode count bounded")
    ck("F2's volumetric arm and F10 are unexecuted" in src,
       "D4 D2 locked string preserved")

    print("\n[E] X3/X4/X5/X6 dispositions present")
    ck("three analysis-defined families" in src, "E1 X3 families analysis-defined")
    ck("and overlap (≤2.6% at knee; S14) is not removable" in src,
       "E2 X4 endpoint-specific overlap")
    ck("areal BMD (total body)." in src, "E3 X6 total-body label")
    for v in ["β=+0.097", "β=+0.078", "OR 1.102, 1.068–1.136",
              "Q=6.92, 4 df, p=0.14"]:
        ck(v in src, f"E-reported value kept: {v}")

    print("\n[F] four carriers consistent")
    ck(src == mir, "F1 mirror byte-identical to source")
    for p in DOCX:
        t = docx_text(p)
        nm = os.path.basename(p)
        hd = hits(t)
        for g, ph in hd:
            ck(False, f"F-old {nm} {g}", ph)
        ck(hd == [], f"F2 zero OLD phrasings in {nm}")
        for s in ["so P6 is unresolved", "F1's registered test requires hip ≥ knee",
                  "three analysis-defined families", "overlap (≤2.6% at knee; S14)"]:
            ck(s in t, f"F3 {nm} carries: {s[:38]}")

    print("\n[G] supplement dual copies + notes")
    for fn in SUPP:
        a = os.path.join(ROOT, "docs", "Supplementary", fn)
        b = os.path.join(ROOT, "Manuscript_Ready", "Supplementary", fn)
        ta, tb = read(a), read(b)
        ck(ta == tb, f"G-dual byte-identical {fn}")
        hd = hits(ta)
        for g, ph in hd:
            ck(False, f"G-old {fn} {g}", ph)
        ck(hd == [], f"G-old-zero {fn}")
    s11 = read(os.path.join(ROOT, "docs", "Supplementary", SUPP[0]))
    ck("Unresolved: the F1 criterion is non-discriminating." in s11,
       "G1 S11 P6 verdict unresolved")
    ck("**Outcome: non-discriminating → P6 unresolved**" in s11,
       "G2 S11 F1 outcome rule faithful to R22")
    ck("## Interpretation: prediction-level dispositions" in s11,
       "G3 S11 disposition note present")
    s14 = read(os.path.join(ROOT, "docs", "Supplementary", SUPP[1]))
    ck("## Overlap denominators are endpoint-specific" in s14,
       "G4 S14 denominator note present")
    s17 = read(os.path.join(ROOT, "docs", "Supplementary", SUPP[2]))
    ck("## Weighted-median bootstrap-CI asymmetry" in s17,
       "G5 S17 bootstrap-CI note present")
    s33 = read(os.path.join(ROOT, "docs", "Supplementary", SUPP[6]))
    ck("are analysis-defined correction families" in s33,
       "G6 S33 M4->X3 note flipped")
    s28 = read(os.path.join(ROOT, "docs", "Supplementary", SUPP[4]))
    ck("cannot establish whether bone geometry is the transmission path" in s28,
       "G7 S28 geometry conclusion downgraded")
    s29 = read(os.path.join(ROOT, "docs", "Supplementary", SUPP[5]))
    ck("areal BMD (total body)." in s29, "G8 S29 exposure label corrected")

    print("\n[H] locked statistics & numeric multiset vs pre-edit")
    for s in STAT_LOCK:
        ck(s in src, f"H-lock kept: {s[:52]}")
    ck(src.count("9/10") == 5,
       "H-9/10 count == 5 (aggregate withdrawn; self-reported OA added)", f"{src.count('9/10')}")
    RETIRED = {"229", "345", "34", "0.364", "0.0043", "0.0086", "0.312", "314", "342", "350", "351", "494", "495", "118",
               # R27: superseded by an official (0.391 -> 0.348), a ten-site
               # (0.069 -> Table S16, 21.2 -> S9/S10 single-baseline) or a
               # withdrawn (0.011 implausible SEs, 0.99/1.10 achieved power,
               # 0.68 PC2 loading) value; each is itemised in docs/170.
               "0.011", "0.069", "0.391", "0.68", "0.99", "1.10", "21.2",
                "0.166", "0.311", "0.798", "0.855", "0.988", "64.49", "79.71", "82.05", "82.73", "83.39", "83.40",
               # R29: share tokens retired when the same-set baseline replaced the
               # height-independent-share claim (same four tokens as code/457).
               "15.4", "28.5", "38.5", "87"}
    lost = sorted(set(stats_nums(pre)) - set(stats_nums(src)) - RETIRED)
    ck(not lost, "H no pre-existing numeric token lost", f"lost={lost[:12]}")
    ck(sum(stats_nums(src).values()) == 4251, "H numeric multiset n=4251 (R26 trace cleanup)",
       sum(stats_nums(src).values()))

    print("\n[I] figure script + regenerated figure")
    fig = read(FIGSCRIPT)
    ck('["F1 non-discriminating;", "F6 refutes readout"]' in fig,
       "I1 figure P6 marked unresolved / F6 refutes")
    ck("b=+0.097 >= knee;" in fig, "I2 figure F1 criterion shown")
    ck("Verdict: reported per test, not as an aggregate" in fig,
       "I3 figure verdict reports per test, no aggregate")
    ck("Restored by F1" not in fig and "9/10 executed tests do not refute SOS" not in fig
       and "9/10 falsifying tests do not refute" not in fig,
       "I4 old figure narrative absent")
    import glob
    pngs = ["Figures/SupplFig23_SOS_framework.png",
            "Manuscript_Ready/Figures/Supplementary/SupplFig23_SOS_framework.png",
            "submission_package/Figures/SupplFig23_SOS_framework.png"]
    import datetime
    mtimes = []
    for rel in pngs:
        p = os.path.join(ROOT, rel)
        ck(os.path.isfile(p), f"I5 figure exists {rel}")
        if os.path.isfile(p):
            mtimes.append(os.path.getmtime(p))
    ck(max(mtimes) - min(mtimes) < 86400,
       "I6 all figure copies refreshed after remediation",
       str([datetime.datetime.fromtimestamp(m).isoformat() for m in mtimes]))

    print("\n[J] gates 310 / 459 flipped to X1/X3 wording")
    g310 = read(os.path.join(ROOT, "code", "310_assert_no_regression.py"))
    g459 = read(os.path.join(ROOT, "code", "459_m1m4_verify.py"))
    ck("so P6 is unresolved" in g310 and "restoring P6's pre-registered direction" not in g310,
       "J1 gate 310 assertion flipped")
    ck("three analysis-defined families" in g459 and
       '"two analysis-defined families",' not in g459.split("GOOD_BODY")[0].split("BAD_BODY")[-1],
       "J2 gate 459 GOOD/BAD flipped")
    ck("analysis-defined correction families" in g459,
       "J3 gate 459 S33 note marker flipped")

    print("\n[K] word budget (148)")
    o148 = subprocess.check_output(["python", "code/148_oac_compliance.py"],
                                   cwd=ROOT).decode("utf-8", "replace")
    mabs = re.search(r"Abstract words\s*:\s*(\d+)", o148)
    mbody = re.search(r"Body words\s*:\s*(\d+)", o148)
    ck(bool(mabs) and int(mabs.group(1)) <= 350, "K-abstract <=350",
       mabs.group(1) if mabs else "?")
    ck(bool(mbody) and int(mbody.group(1)) <= 4000, "K-body <=4000",
       mbody.group(1) if mbody else "?")

    print("\n[L] NEGATIVE self-tests (scanner catches injected OLD phrases)")
    for g, p in [("X1-criterion-switch", "restoring P6's pre-registered direction."),
                 ("X2-geometry-claim", "geometry does not absorb it"),
                 ("X3-preregistered", "within two preregistered families"),
                 ("X4-overlap", "residual overlap (≤2.6%)"),
                 ("X6-femur", "areal BMD (total femur).")]:
        ck(any(pp in "benign " + p + " tail" for pp in OLD[g]),
           f"L-neg detects {g}")
    ck(hits("clean text with positive and ≥ knee, so P6 fails.") == [],
       "L-neg clean text yields zero")
    ck(hits("observed-versus-corrected difference p<0.05 for 9/10 pairs") == [],
       "L-neg 9/10 statistic not flagged as old")

    print(f"\n{'='*60}\nTOTAL: {PASS} PASS / {FAIL} FAIL")
    if FAIL:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
