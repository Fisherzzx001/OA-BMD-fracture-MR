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
EXPECT_MD5 = "053ec2c44b508078a87e1d8cdd748ada"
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
ck(len(names) == 109, "A2 109 members", len(names))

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
]
for s in GOOD:
    ck(s in zmd, "C1 zip manuscript carries " + s[:44])
BAD = [
    "per SD higher BMD; p=3.7",
    "62\u201387% height-independent",
    "13.5\u201338.5%",
    "achieved power 0.14",
    "under-powered (power 0.14",
    "9/10 family-wise",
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

print("\n" + "=" * 62)
print("RESULT: %d PASS / %d FAIL" % (PASS, FAIL))
print("VERDICT: " + ("R29 ZIP VERIFIED" if FAIL == 0 else "DO NOT SUBMIT"))
sys.exit(0 if FAIL == 0 else 1)
