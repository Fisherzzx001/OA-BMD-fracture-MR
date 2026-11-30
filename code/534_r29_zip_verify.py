"""R29 independent zip verification — delivery-layer byte and semantic checks.

Checks the rebuilt submission archive against the R29 truth carriers: archive
md5 and membership, manuscript/cover/supplement byte equality, docx content,
MANIFEST/README stale-token absence, and negative self-checks for every R29
retired string. Read-only; exits non-zero on any failure.
"""
import hashlib
import io
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZIP = "Submission_Package_2026-10-17.zip"
EXPECT_MD5 = "32d1a07b6bcc7bbf1c1fd971a43ef973"
MD = "docs/08_投稿稿_OA_BMD_fracture.md"
MIR = "Manuscript_Ready/01_Manuscript.md"
COVER = ["docs/cover_letter_OAC.md", "Manuscript_Ready/02_Cover_letter.md"]

PASS = FAIL = 0


def ck(cond, label, extra=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print("  PASS  " + label)
    else:
        FAIL += 1
        print("  FAIL  " + label + ("  " + str(extra)[:160]))


def raw(p):
    return open(os.path.join(ROOT, p), "rb").read()


def txt(p):
    return raw(p).decode("utf-8")


def md5(b):
    return hashlib.md5(b).hexdigest()


def docx_text(b):
    z = zipfile.ZipFile(io.BytesIO(b))
    x = z.read("word/document.xml").decode("utf-8")
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", x)).strip()


z = zipfile.ZipFile(os.path.join(ROOT, ZIP))
names = set(z.namelist())

print("[A] archive identity")
ck(md5(raw(ZIP)) == EXPECT_MD5, "A1 zip md5 == R29 rebuild", md5(raw(ZIP)))
ck(len(names) == 115, "A2 115 members (R32 closure + R34 SOURCE_VERSION.txt)", len(names))
for req in ("Supplementary/Table_S22_pca_null.md",
            "Table_Source_Data/mvmr_ten_site_height.csv",
            "Table_Source_Data/mvmr_bmi_main.csv",
            "Table_Source_Data/instrument_strength_steiger.csv",
            "Table_Source_Data/r27_pca_null.json",
            "SOURCE_VERSION.txt"):
    ck(req in names, "A3 closure member " + req)

print("\n[B] byte equality against truth carriers")
ck(z.read("01_Manuscript.md") == raw(MD), "B1 zip manuscript == truth source")
ck(z.read("01_Manuscript.md") == raw(MIR), "B2 zip manuscript == mirror")
ck(z.read("02_Cover_letter.md") == raw(COVER[0]), "B3 zip cover == docs cover")
ck(z.read("02_Cover_letter.md") == raw(COVER[1]), "B4 zip cover == mirror cover")
supp_dir = "docs/Supplementary"
checked = 0
for f in sorted(os.listdir(os.path.join(ROOT, supp_dir))):
    if not f.endswith(".md") or f == "Audit_Trail.md":
        continue
    member = "Supplementary/" + f
    if member in names:
        checked += 1
        ck(z.read(member) == raw(supp_dir + "/" + f), "B5 zip supp " + f)
ck(checked >= 24, "B6 at least 24 supplementary md members checked", checked)

print("\n[C] R29 semantic layer in zip carriers")
zmd = z.read("01_Manuscript.md").decode("utf-8")
zcov = z.read("02_Cover_letter.md").decode("utf-8")
GOOD = [
    "per SD lower BMD",
    "no height-independent share is claimed",
    "\u221215.8% to +25.3%",
    "5/10 family-wise (extension-only)",
    "9/10 at \u03b1=0.005, exploratory",
    "CI bounds",
    "Table S13",
    "Table S22",
    "Design sensitivity",
]
NEW_GOOD_SUPP = {
    "Table_S9_mvmr_height.md": [
        "One attenuation convention is tabulated",
        "\u221215.8% to +25.3%",
    ],
    "Table_S16_mvmr_bmi.md": [
        "Fcond_BMD=22.2", "Fcond_BMI=102.8", "distinct from the marginal F",
    ],
    "Table_S22_pca_null.md": [
        "PC1 exceeds the permutation null", "PC2 does not",
    ],
}
for s in GOOD:
    ck(s in zmd, "C1 zip manuscript carries " + s[:44])
BAD = [
    "per SD higher BMD; p=3.7",
    "62\u201387% height-independent",
    "13.5\u201338.5%",
    "achieved power 0.14",
    "under-powered (power 0.14",
    "9/10 family-wise",
    "Statistical power of the two-sample MR design",
    "0.09 is MDE",
    "Tables 3/S13",
    "Two attenuation conventions are shown",
    "either attenuation column",
    "Fcond_BMD=22.47",
    "Fcond_BMI=103.80",
]
for s in BAD:
    ck(s not in zmd and s not in zcov, "C2 zip readers free of " + s[:44])
ck("four sites at \u03b1=0.005 (eight nominal)" in zcov, "C3 zip cover MVMR count landed")
for name in ("Table_S9_mvmr_height.md", "Table_S38_selfrep_mr.md",
             "Table_S39_attenuation_budget.md"):
    t = z.read("Supplementary/" + name).decode("utf-8")
    if name.startswith("Table_S9"):
        ck("\u221215.8% to +25.3%" in t and "DOCUMENTED_DISCREPANCY" in t,
           "C4 zip S9 same-set baseline + gate status")
    elif name.startswith("Table_S38"):
        ck("6.9% of OA_selfrep but 100% of the BMD exposure" in t and "7/10 survive" in t,
           "C5 zip S38 dual denominator + multiplicity count")
    else:
        ck("This does not exclude a sub-phenotype or pipeline contribution." in t,
           "C6 zip S39 qualified attribution")
for name, anchors in NEW_GOOD_SUPP.items():
    t = z.read("Supplementary/" + name).decode("utf-8")
    for s in anchors:
        ck(s in t, "C7 zip " + name + " carries " + s[:42])
R32_BAD = BAD[6:]
zip_text = "\n".join(z.read(n).decode("utf-8", "replace")
                     for n in names if n.endswith(".md") or n.endswith(".txt"))
for s in R32_BAD:
    ck(s not in zip_text, "C8 zip text free of R32 retired " + s[:42])

print("\n[C2] R34 version pin and evidence-language layer")
sv_bytes = z.read("SOURCE_VERSION.txt")
sv = sv_bytes.decode("utf-8")
ck(sv_bytes == raw("submission_package/SOURCE_VERSION.txt"),
   "R34-1 zip SOURCE_VERSION == package copy")
ck(sv_bytes == raw("Manuscript_Ready/SOURCE_VERSION.txt"),
   "R34-2 zip SOURCE_VERSION == mirror copy")
ck("Analysis version commit: 88190e9" in sv and "v2.9" in sv and
   "v2.8 snapshot is historical" in sv,
   "R34-3 analysis commit pinned, v2.9 archive and historical v2.8 disclosed")
ck("Working-tree HEAD" not in sv, "R34-4 no pack-time HEAD claim that ages into error")
for tok in ("88190e9", "Zenodo v2.9 archive contains the submitted version", "SOURCE_VERSION.txt"):
    ck(tok in zmd, "R34-5 manuscript carries " + tok)
ck("Zenodo v2.9 deposit: submitted version" in z.read("MANIFEST.txt").decode("utf-8"),
   "R34-6 MANIFEST records v2.9 as the submitted deposit")
R34_GOOD = [
    "no clean BMD-raising intervention has yet established slowed structural progression",
    "overlap-prone OA definition",
    "direction-concordant evidence",
    "scale-matched CI bounds",
    "no cross-ancestry replication",
    "within-ancestry consistency, not replication",
    "direction only, sex contrast",
    "Only the point estimates in this table are descriptive",
    "exploratory framework",
    "Direction held at all ten sites",
]
for s in R34_GOOD:
    ck(s in zmd, "R34-6 zip manuscript carries " + s[:50])
for name, anchors in {
        "Table_S33_review_remediation.md": ["p_floor"],
        "Table_S27_hip_oa_replication.md": ["deviation from the registered point-estimate rule"],
        "01_predictions_and_falsification.md": [
            "Deviation from the registered point-estimate rule", "sign concordance only"],
        "Table_S38_selfrep_mr.md": ["overlap-prone"]}.items():
    t = z.read("Supplementary/" + name).decode("utf-8")
    for s in anchors:
        ck(s in t, "R34-7 zip " + name + " carries " + s[:42])
R34_BAD = [
    "no trial has shown that raising BMD slows structural progression",
    "confirmed direction at all five sites",
    "reproduced direction at all ten sites",
    "pleiotropy-aware evidence links genetically higher BMD",
    "falsifiable discriminator",
    "pleiotropy-robust estimators",
    "reached PP.H4\u22650.8 (median 0.005, 0/31)",
    "both positive, sex contrast opposite by OA definition",
    "are regenerated deterministically from the public source statistics",
    "Working-tree HEAD at packaging",
]
for s in R34_BAD:
    ck(s not in zip_text, "R34-8 zip text free of " + s[:46])

print("\n[D] docx layer")
d1 = docx_text(z.read("Manuscript.docx"))
# The main-text docx is shipped alongside the archive, not inside it.
d2 = docx_text(raw("submission_package/Submission_MainText.docx"))
dc = docx_text(z.read("Cover_Letter.docx"))
for tag, dt in (("Manuscript.docx", d1), ("Submission_MainText.docx", d2)):
    ck("per SD lower BMD" in dt and "no height-independent share is claimed" in dt,
       "D1 " + tag + " carries R29 direction/share")
    ck("62\u201387%" not in dt and "13.5\u201338.5%" not in dt,
       "D2 " + tag + " free of retired share tokens")
ck("MDE" in dc and "exclusion bounds" in dc, "D3 cover docx carries MDE/exclusion language")
ck("achieved power" not in dc, "D4 cover docx free of post-hoc power")
for tag, dt in (("Manuscript.docx", d1), ("Submission_MainText.docx", d2)):
    ck("Table S13" in dt and "Tables 3/S13" not in dt,
       "D5 " + tag + " carries R32 cross-reference fix")
    ck("Design sensitivity" in dt and "Statistical power of the two-sample MR design" not in dt,
       "D6 " + tag + " carries R32 figure-name fix")
    ck("direction-concordant evidence" in dt and
       "no clean BMD-raising intervention has yet established slowed structural progression" in dt,
       "D7 " + tag + " carries R34 evidence-level language")
    ck("pleiotropy-aware evidence links" not in dt and
       "confirmed direction at all five sites" not in dt,
       "D8 " + tag + " free of R34 retired overclaims")

print("\n[E] delivery docs")
man = z.read("MANIFEST.txt").decode("utf-8")
rdd = z.read("README.md").decode("utf-8")
for tok in ("remediation", "code/", "audit trail", "R29", "\u00a72.8", "3973"):
    ck(tok not in man and tok not in rdd, "E1 delivery docs free of " + tok)

print("\n[F] negative self-check — detectors still fire")
all_carriers = zmd + zcov + d1 + d2 + dc


def retired_probe(t):
    return [s for s in BAD if s in t]


ck(not retired_probe(all_carriers), "F1 all retired strings absent across reader-facing carriers",
   retired_probe(all_carriers))
for s in BAD:
    ck(retired_probe("probe :: " + s + " :: tail") == [s],
       "F2 detector live for " + s[:40])


def r34_probe(t):
    return [s for s in R34_BAD if s in t]


ck(not r34_probe(all_carriers), "F3 R34 retired strings absent across reader-facing carriers",
   r34_probe(all_carriers))
for s in R34_BAD:
    ck(r34_probe("probe :: " + s + " :: tail") == [s],
       "F4 R34 detector live for " + s[:40])

print("\n" + "=" * 62)
print("RESULT: %d PASS / %d FAIL" % (PASS, FAIL))
print("VERDICT: " + ("R29 ZIP VERIFIED" if FAIL == 0 else "DO NOT SUBMIT"))
sys.exit(0 if FAIL == 0 else 1)
