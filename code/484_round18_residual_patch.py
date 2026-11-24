# -*- coding: utf-8 -*-
"""
code/484_round18_residual_patch.py — Round-18 full-scan residual patch.

Default: DRY-RUN. APPLY=1 writes atomically, regenerates the S31 conditional-F
deposit (code/483), rebuilds docx/cover docx, then re-scans all carriers.

Residuals found by the post-482 full-text scan (not by the report checklist):
  * P1-B  abstract: BMI clause still omits the random-effects 2-of-5 bound;
          body L81 still names only arms as losing random-effects significance.
  * P1-A  Table S31 index still says "confirming BMD is not a confounder".
  * P1-C  cover translational sentence still asserts action through a set-point;
          Data availability still calls F6-F9 "fixed before execution".
  * P1-A  code/483 deposit conclusion wrongly says ALL conditional F < threshold
          although OA|BMD = 37.31 > 10 (BMD|OA = 1.94 < 10).

Hard invariants: numeric multiset of docs/08 unchanged (n=3776); abstract/body
word zones net <= 0 vs HEAD; md == byte mirror; cover dual identical;
all OLD strings zero-residue after APPLY.
"""
import ast, io, json, os, re, subprocess, sys, zipfile
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(rel): return os.path.join(ROOT, rel)
APPLY = os.environ.get("APPLY") == "1"

MD    = P("docs/08_投稿稿_OA_BMD_fracture.md")
MIR   = P("Manuscript_Ready/01_Manuscript.md")
COVER = P("docs/cover_letter_OAC.md")
COVERM= P("Manuscript_Ready/02_Cover_letter.md")
C483  = P("code/483_s31_conditional_f_deposit.py")
DEP   = P("code/output/genetics/L8_S31_conditional_F_recomputed.json")
DOCX  = [P("submission_package/Manuscript.docx"),
         P("submission_package/Submission_MainText.docx")]
CDOCX = P("submission_package/Cover_letter.docx")

PASS = FAIL = 0
def ck(cond, label, extra=""):
    global PASS, FAIL
    if cond: PASS += 1; print("  PASS ", label)
    else: FAIL += 1; print("  FAIL ", label, " ", extra)

def read(p): return io.open(p, encoding="utf-8").read()
def write(p, s):
    tmp = p + ".tmp484"
    io.open(tmp, "w", encoding="utf-8", newline="").write(s)
    os.replace(tmp, p)

def docx_text(p):
    z = zipfile.ZipFile(p)
    xml = z.read("word/document.xml").decode("utf-8", "replace")
    z.close()
    return re.sub(r"<[^>]+>", "", xml)

def nums(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    return Counter(re.findall(r"\d+\.?\d*", s))

def words(s): return len([x for x in s.split() if any(ch.isalnum() for ch in x)])

def zones(t):
    ci = t.find("**Conclusions.**")
    tail = t[ci:]
    em = re.search(r"\n---", tail)
    ae = ci + (em.start() if em else len(tail))
    leg = t.find("## Figure legends")
    body = "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
    return t[t.find("**Objective.**"):ae], body

def apply_ops(text, ops, label):
    for name, old, new, exp in ops:
        c = text.count(old)
        if c == exp:
            text = text.replace(old, new)
        elif c == 0 and text.count(new) == exp:
            pass
        else:
            ck(False, "%s/%s exact-count" % (label, name),
               "old=%d new=%d exp=%d" % (c, text.count(new), exp))
    return text

# ----------------------- replacement definitions -----------------------

MD_OPS = [
    # abstract: -4 words here, +4 words in BMI clause (ABS2) => net 0
    ("ABS1",
     "Reverse estimates were non-significant and underpowered (power 0.14–0.26), so the bidirectional MR provided no directional evidence.",
     "Reverse estimates were non-significant and underpowered (power 0.14–0.26), giving no directional evidence.", 1),
    ("ABS2",
     "BMI conditioning left it positive and fixed-effect-significant at all five sites (−3.7% to 46.0% attenuation), so 67–91%",
     "BMI conditioning left it positive and fixed-effect-significant at all five sites but random-effects-significant at two (−3.7% to 46.0% attenuation), so 67–91%", 1),
    # body L81: -5 words in BODY1/BODY2, +5 words in BODY3 => net 0
    ("BODY1",
     "The positive control survived the same conditioning: BMD→fracture moved only −1.7% to −3.0% across the same baselines (−2.8% vs MVMR-set), insensitive to baseline choice.",
     "The positive control survived height conditioning: BMD→fracture moved −1.7% to −3.0% across baselines (−2.8% vs MVMR-set), insensitive to baseline choice.", 1),
    ("BODY2",
     "Height conditioning captured a genuine direct OA-raising effect",
     "Height conditioning captured a direct OA-raising effect", 1),
    ("BODY3",
     "only the non-weight-bearing arms site exceeded it (46.0% vs 13.5%), losing significance under random effects.",
     "only the non-weight-bearing arms site exceeded it (46.0% vs 13.5%); under random effects arms, legs and femoral neck lost significance.", 1),
    # P1-A residual in the supplementary index (outside word zones)
    ("IDX",
     "- **Table S31.** Multivariable MR of OA_knee and BMD_total on any-fracture, conditioning on BMD: the OA→fracture effect is unchanged after conditioning on BMD, confirming BMD is not a confounder of the null.",
     "- **Table S31.** Multivariable MR of OA_knee and BMD_total on any-fracture, conditioning on BMD: the OA→fracture effect is unchanged after conditioning on BMD, without establishing BMD as a non-confounder of the null; the BMD coefficient is not credibly instrumented (conditional-F diagnostic).", 1),
    # P1-C residual in Data availability (outside word zones)
    ("DA",
     "F4 cross-trait and eQTLGen arms, and F6–F9, executed with decision rules fixed before execution; F1 was executed against a pre-registered conjunctive criterion within a retrospectively declared framework, whose falsification condition was met",
     "F4 cross-trait and eQTLGen arms, and F6–F9, with decision rules fixed within a retrospectively declared framework; F1 was executed within that framework against a fixed conjunctive criterion, whose falsification condition was met", 1),
]

COVER_OPS = [
    ("C3",
     "and quantifies a potential OA cost of bone-targeted (anti-resorptive or anabolic) therapy acting through a systemic bone-forming set-point, motivating joint-specific safety monitoring in trials and pharmacogenetic designs.",
     "and quantifies a potential OA cost of bone-targeted (anti-resorptive or anabolic) therapy, motivating joint-specific safety monitoring in trials and pharmacogenetic designs in which a shared systemic bone-forming set-point remains an untested hypothesis.", 1),
]

C483_OPS = [
    ("C483-thr",
     "r = float(np.corrcoef(bj, bj2)[0, 1])\n\nobj = {",
     "r = float(np.corrcoef(bj, bj2)[0, 1])\nthresh = 10\nbmd_ok = bool(f_bmd_given_oa >= thresh)\noa_ok = bool(f_oa_given_bmd >= thresh)\n\nobj = {", 1),
    ("C483-thresh-key",
     '"conventional_strength_threshold": 10,',
     '"conventional_strength_threshold": thresh,', 1),
    ("C483-bmd-key",
     '"BMD_credibly_instrumented": bool(f_bmd_given_oa >= 10),',
     '"BMD_credibly_instrumented": bmd_ok,', 1),
    ("C483-concl",
     '''    "conclusion": "The BMD exposure in S31 is not credibly instrumented; the θ_BMD|OA estimate is reported but not read causally. All recomputed conditional F values are below the conventional strength threshold.",''',
     '''    "conclusion": "The BMD exposure in S31 is %s; the OA exposure is %s. The θ_BMD|OA estimate is reported but not read causally." % (
        "not credibly instrumented (conditional F below the conventional strength threshold)" if not bmd_ok
        else "credibly instrumented (conditional F above the conventional strength threshold)",
        "credibly instrumented (conditional F above the conventional strength threshold)" if oa_ok
        else "not credibly instrumented (conditional F below the conventional strength threshold)",
    ),''', 1),
]

ALL_OPS = MD_OPS + COVER_OPS + C483_OPS
ALL_OLD = [op[1] for op in ALL_OPS]


def main():
    print("=" * 78)
    print("code/484 — ROUND-18 RESIDUAL PATCH  [%s]" % ("APPLY" if APPLY else "DRY-RUN"))
    print("=" * 78)

    head_md = subprocess.check_output(
        ["git", "show", "HEAD:docs/08_投稿稿_OA_BMD_fracture.md"],
        cwd=ROOT).decode("utf-8")
    raw_md = read(MD)
    ck(raw_md == read(MIR), "baseline md == mirror")
    ck(read(COVER) == read(COVERM), "baseline cover dual identical")

    print("\n[SCAN] OLD-string distribution across carriers (single full-text pass)")
    scan_carriers = [("md", raw_md), ("mirror", read(MIR)),
                     ("cover", read(COVER)), ("cover_mirror", read(COVERM)),
                     ("code483", read(C483)),
                     ("deposit", read(DEP))]
    scan_carriers += [("docx:%s" % os.path.basename(p), docx_text(p)) for p in DOCX]
    scan_carriers += [("cover_docx", docx_text(CDOCX))]
    for s in ALL_OLD:
        hits = []
        for name, txt in scan_carriers:
            c = txt.count(s)
            if c: hits.append("%s:%d" % (name, c))
        print("   ", repr(s[:46]), "->", ",".join(hits) if hits else "none")

    # ---- staged replacements ----
    st = {}
    st[MD] = apply_ops(raw_md, MD_OPS, "MD")
    st[MIR] = st[MD]
    for p in (COVER, COVERM):
        st[p] = apply_ops(read(p), COVER_OPS, "COVER")
    st[C483] = apply_ops(read(C483), C483_OPS, "C483")

    print("\n[INVARIANTS]")
    try:
        ast.parse(st[C483]); ck(True, "staged code/483 parses")
    except SyntaxError as e:
        ck(False, "staged code/483 parses", str(e))
    ck(nums(st[MD]) == nums(head_md),
       "numeric multiset unchanged vs HEAD (n=%d)" % sum(nums(st[MD]).values()))
    ha, hb = zones(head_md); ca, cb = zones(st[MD])
    ck(words(ca) <= words(ha), "abstract words net <= 0 (%d -> %d)" % (words(ha), words(ca)))
    ck(words(cb) <= words(hb), "body words net <= 0 (%d -> %d)" % (words(hb), words(cb)))
    ck(st[MD] == st[MIR], "staged md == mirror")
    ck(st[COVER] == st[COVERM], "staged cover dual identical")

    print("\n[RESCAN] OLD zero-residue / NEW present in staged carriers")
    for s in ALL_OLD:
        for p in (MD, MIR, COVER, COVERM, C483):
            ck(s not in st[p], "zero %s in %s" % (repr(s[:38]), os.path.basename(p)))
    new_markers = [
        ("ABS2-new", "random-effects-significant at two"),
        ("BODY3-new", "arms, legs and femoral neck lost significance"),
        ("IDX-new", "the BMD coefficient is not credibly instrumented"),
        ("DA-new", "decision rules fixed within a retrospectively declared framework"),
        ("C3-new", "remains an untested hypothesis"),
        ("C483-new", "the OA exposure is %s"),
    ]
    for label, s in new_markers:
        carriers = [p for p in st if s in st[p]]
        ck(bool(carriers), "%s present (%s)" % (label, ",".join(os.path.basename(x) for x in carriers)))

    if FAIL:
        print("\nABORT: %d failures in dry-run; no files written." % FAIL)
        return 1

    if not APPLY:
        print("\nVERDICT: DRY-RUN OK (%d checks) — set APPLY=1 to write" % PASS)
        return 0

    print("\n[WRITE] atomic落盘")
    for p, s in st.items():
        if read(p) != s:
            write(p, s)
            print("   wrote", os.path.relpath(p, ROOT))

    print("\n[REGEN] S31 conditional-F deposit")
    r = subprocess.run([sys.executable, C483], cwd=ROOT, capture_output=True, text=True)
    ck(r.returncode == 0, "regen code/483", (r.stdout + r.stderr)[-300:])
    ck(os.path.exists(DEP), "deposit exists after regen")
    if os.path.exists(DEP):
        d = json.load(io.open(DEP, encoding="utf-8"))
        ck(d.get("conditional_F_BMD_given_OA", 0) < 10, "BMD cond.F < 10", str(d.get("conditional_F_BMD_given_OA")))
        ck(d.get("conditional_F_OA_given_BMD", 0) >= 10, "OA cond.F >= 10", str(d.get("conditional_F_OA_given_BMD")))
        ck(d.get("BMD_credibly_instrumented") is False, "BMD_credibly_instrumented False")
        ck("All recomputed conditional F values are below" not in d.get("conclusion", ""),
           "deposit conclusion no longer over-generalises")
        ck("the OA exposure is credibly instrumented" in d.get("conclusion", ""),
           "deposit conclusion states OA exposure strong")

    print("\n[REBUILD] derived formats")
    for script in ("build_submission.py", "build_maintext.py", "code/180_cover_letter_md_to_docx.py"):
        r = subprocess.run([sys.executable, P(script)], cwd=ROOT, capture_output=True, text=True)
        ck(r.returncode == 0, "rebuild %s" % script, (r.stdout + r.stderr)[-250:])

    print("\n[POST] re-read verification")
    ck(read(MD) == read(MIR), "post md == mirror")
    ck(nums(read(MD)) == nums(head_md), "post numeric multiset unchanged")
    ck(read(COVER) == read(COVERM), "post cover dual identical")
    for s in ALL_OLD:
        for p, label in [(MD, "md"), (COVER, "cover"), (C483, "code483")]:
            ck(s not in read(p), "post zero %s in %s" % (repr(s[:38]), label))
    for p in DOCX:
        t = docx_text(p)
        ck("executed with decision rules fixed before execution" not in t,
           "post docx no old prereg wording @ %s" % os.path.basename(p))
        ck("random-effects-significant at two" in t,
           "post docx abstract bound @ %s" % os.path.basename(p))
    ct = docx_text(CDOCX)
    ck("therapy acting through a systemic bone-forming set-point" not in ct,
       "post cover docx no set-point overreach")
    ck("remains an untested hypothesis" in ct, "post cover docx new wording")

    print("\n" + "=" * 78)
    print("VERDICT: ROUND-18 RESIDUAL PATCH %s (%d PASS / %d FAIL)" %
          ("LANDED AND VERIFIED" if FAIL == 0 else "FAILED", PASS, FAIL))
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
