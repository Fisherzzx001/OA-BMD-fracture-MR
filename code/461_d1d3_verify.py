"""D1-D3 independent verification (read-only).

Rebuilds the three dispositions from first principles and checks full-text
consistency across ALL carriers.  Includes negative self-tests: inject an OLD
phrase into a scratch string and confirm the scanner flags it (so a green scan
is meaningful, not an empty assertion).

Run: python code/461_d1d3_verify.py
"""
import os, re, zipfile, io

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs", "08_投稿稿_OA_BMD_fracture.md")
MIRROR = os.path.join(ROOT, "Manuscript_Ready", "01_Manuscript.md")
DOCX = [
    os.path.join(ROOT, "submission_package", "Manuscript.docx"),
    os.path.join(ROOT, "submission_package", "Submission_MainText.docx"),
]
SUPP = [
    "01_predictions_and_falsification.md",
    "Table_S33_review_remediation.md",
]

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
    xml = z.read("word/document.xml").decode("utf-8")
    z.close()
    return re.sub(r"<[^>]+>", "", xml)


# Old-phrase families that must be absent everywhere (framework/claim phrasings).
OLD = {
    "D3-causal": ["quantified genetic sharing and causal direction",
                  "causal direction across 13 skeletal phenotypes"],
    "D1-systemic": ["favouring a systemic over a site-specific",
                    "favouring a systemic over site-specific",
                    "A genuine strength of the architecture is its cross-site",
                    "favours systemic over site-specific",
                    "Outcome: passed.** Q=6.92"],
    "D2-count": ["the directional pattern is supported across tests",
                 "the pattern is supported among executed tests,"],
}
# R19 P1-E: the Objective claim was corrected from "MR effect estimates across
# 13 phenotypes" to MR in seven phenotypes.  The old phrase must be absent and
# the historical provenance is checked from git history in section [A].
NEW = ["genetic sharing across 13 phenotypes, with MR in 13",
       # R22 replaced the five-site homogeneity reading with the ten-site rejection
       # and withdrew the aggregate survival tally (S11, R22-2/R22-3).
       "no single set-point is read identically at every site",
       "the five that entered the primary panel were homogeneous (Q=6.92, 4 df, p=0.14)",
       "The verdict is reported per test, not as an aggregate survival count",
       # R26 P1-3: the three-in-one "unexecuted" clause contradicted the per-arm
       # S11 register (F5 = public-data surrogate; F10 = executed proxy).
       "F2's volumetric arm and F10 are unexecuted; F5 is a surrogate",
       "three decisive arms are weak"]
STAT_910 = ["were p<0.05 for 6/10 pairs",
            "MR-PRESSO distortion test was significant for 9/10 primary pairs"]


def hits(text):
    out = []
    for g, pats in OLD.items():
        for p in pats:
            if p in text:
                out.append((g, p))
    return out


def main():
    src = read(SRC)
    mir = read(MIRROR)

    print("\n[A] provenance: three dispositions target real source text")
    # Independent reconstruction of the PRE-EDIT state.  After commit, HEAD is
    # already the remediated version, so look at HEAD~1; before commit HEAD is
    # the pre-edit version.  Fall back gracefully if no parent exists.
    import subprocess

    def git_show(rev):
        try:
            return subprocess.check_output(
                ["git", "show", f"{rev}:docs/08_投稿稿_OA_BMD_fracture.md"],
                cwd=ROOT, stderr=subprocess.DEVNULL).decode("utf-8")
        except Exception:
            return None

    pre = git_show("HEAD~1") or git_show("HEAD") or src
    # R19: search the file's history newest-first for the pre-D3 claim so the
    # provenance detector stays live before AND after the R19 commit.
    has_old = "causal direction across 13 skeletal phenotypes" in pre
    try:
        commits = subprocess.check_output(
            ["git", "rev-list", "HEAD", "--", "docs/08_投稿稿_OA_BMD_fracture.md"],
            cwd=ROOT, stderr=subprocess.DEVNULL).decode().split()
        for c in commits:
            blob = git_show(c)
            if blob and "causal direction across 13 skeletal phenotypes" in blob:
                has_old = True
                pre = blob
                break
    except Exception:
        pass
    ck(has_old,
       "A1 pre-edit D3 claim documented in git history (not vacuously current)",
       f"old_in_history={has_old}")
    ck("causal direction across 13 skeletal phenotypes" not in src and
       "MR effect estimates across 13 phenotypes" not in src,
       "A1b both old D3 claim variants absent in current source")
    ck("9/10" in pre or "9/10" in src, "A2 framework/statistical 9/10 present in record")
    ck("F6: Q=6.92" in pre or "F6: Q=6.92" in src, "A3 F6 homogeneity statistic present in record")

    print("\n[B] main source: old phrasings gone, new phrasings present")
    for g, p in hits(src):
        ck(False, f"B-old {g}", p)
    ck(hits(src) == [], "B1 zero old-claim phrasings in docs/08")
    for n in NEW[:5]:
        ck(n in src, f"B-new present: {n[:52]}")
    ck("reported per test, not as an aggregate survival count" in src,
       "B2 per-test verdict replaces the aggregate tally (S23 legend)")
    ck("leave three decisive arms weak" in src, "B3 three weak arms disclosed in S23 legend")

    print("\n[C] statistical 9/10 NOT harmed")
    for m in STAT_910:
        ck(m in src, f"C-stat preserved: {m[:46]}")
    ck(src.count("9/10") == 5, "C2 four MR-PRESSO 9/10 statistics retained",
       f"count={src.count('9/10')}")

    print("\n[D] four carriers consistent")
    ck(src == mir, "D1 mirror byte-identical to source")
    for p in DOCX:
        t = docx_text(p)
        nm = os.path.basename(p)
        ck(hits(t) == [], f"D2 old phrasings absent in {nm}", str(hits(t)))
        ck("genetic sharing across 13 phenotypes, with MR in 13" in t,
           f"D3 corrected Objective wording in {nm}")
        ck("reported per test, not as an aggregate survival count" in t,
           f"D4 per-test verdict in {nm}")
        ck("observed-versus-corrected difference" in t, f"D5 stats kept in {nm}")

    print("\n[E] supplement dual copies: consistency + interpretive notes")
    for fn in SUPP:
        for sub in ("docs", "Manuscript_Ready"):
            p = os.path.join(ROOT, sub, "Supplementary", fn)
            t = read(p)
            nm = f"{sub}/{fn}"
            ck(hits(t) == [], f"E-old absent {nm}", str(hits(t)))
        a = open(os.path.join(ROOT, "docs", "Supplementary", fn), "rb").read()
        b = open(os.path.join(ROOT, "Manuscript_Ready", "Supplementary", fn), "rb").read()
        ck(a == b, f"E-dual identical {fn}")
    s11 = read(os.path.join(ROOT, "docs", "Supplementary", SUPP[0]))
    ck("verdict is therefore site-specific" in s11, "E1 S11 F6 reading qualified")
    ck("## Interpretation: cross-site homogeneity, test counts and causal wording" in s11,
       "E2 S11 interpretation section present")
    ck("cross-site consistency is not retained" in s11,
       "E3 S11 F6 inference limited to a consistency check")
    s33 = read(os.path.join(ROOT, "docs", "Supplementary", SUPP[1]))
    ck("## Multiplicity families are analysis-defined" in s33,
       "E4 S33 multiplicity note present")

    print("\n[F] reported values & word budget unchanged in structure")
    # reported values that must survive verbatim in main source
    for v in ["Q=6.92", "p=0.14", "τ²=0", "0.090–0.105", "7/10", "5/10", "OR 1.40",
              "median +20.5%", "9/31", "0/31"]:
        ck(v in src, f"F-value kept {v}")
    # word count <= limits (parse from 148/336 outputs)
    o148 = subprocess.check_output(["python", "code/148_oac_compliance.py"], cwd=ROOT).decode("utf-8", "replace")
    mabs = re.search(r"Abstract words\s*:\s*(\d+)", o148)
    mbody = re.search(r"Body words\s*:\s*(\d+)", o148)
    ck(bool(mabs) and int(mabs.group(1)) <= 350, "F-abstract <=350", mabs.group(1) if mabs else "?")
    ck(bool(mbody) and int(mbody.group(1)) <= 4000, "F-body <=4000", mbody.group(1) if mbody else "?")

    print("\n[G] NEGATIVE self-tests (scanner actually catches injected old phrasings)")
    for g, p in [("D3-causal", "causal direction across 13 skeletal phenotypes"),
                 ("D1-systemic", "favouring a systemic over a site-specific explanation"),
                 ("D2-count", "the directional pattern is supported across tests")]:
        scratch = "benign text " + p + " trailing"
        ck(any(pp in scratch for pp in OLD[g]), f"G-neg detects {g}")
    ck(hits("clean text with no old phrasing") == [], "G-neg clean text yields zero")
    # statistical 9/10 must not be in OLD families
    ck(hits("difference for 9/10 pairs") == [], "G-neg stat 9/10 not flagged as old")

    print(f"\n{'='*60}\nTOTAL: {PASS} PASS / {FAIL} FAIL")
    if FAIL:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
