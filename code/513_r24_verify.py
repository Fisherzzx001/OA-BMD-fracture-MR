#!/usr/bin/env python3
"""Independent R24 verification (read-only, with negative self-tests).

Covers the delivery-layer blind spots that the 26 text gates do not reach:
zip-embedded supplements, public Zenodo metadata, cross-carrier family-2 and
P6 verdicts, corrected CI/Egger attribution, and the locked counts.
"""
import hashlib
import json
import os
import re
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda rel: os.path.join(ROOT, rel)
READ = lambda rel: open(P(rel), encoding="utf-8").read()

PASS = FAIL = 0


def ck(cond, label, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print("  PASS ", label)
    else:
        FAIL += 1
        print("  FAIL ", label, detail)


ZIP = "Submission_Package_2026-10-17.zip"
MD = "docs/08_投稿稿_OA_BMD_fracture.md"
MIR = "Manuscript_Ready/01_Manuscript.md"
SUPPS = [
    "Table_S33_review_remediation.md",
    "01_predictions_and_falsification.md",
    "02_mvmr_height_grid.md",
    "Table_S12_variant_selection.md",
    "Table_S14_ancestry.md",
    "Table_S17_sensitivity.md",
    "Table_S37_extended_bmd_sites.md",
]

TRAIL = ["revised R22", "R22-2", "R22-4", "round-22 review", "Q1-level", "code/346", "code/347",
         "code/494", "Label correction", "Interpretive note (", "audit trail",
         "this revision", "superseded by R22", "OSF预注册", "remediation"]

print("[A] zip delivery layer")
z = zipfile.ZipFile(P(ZIP))
names = z.namelist()
ck(any("S37" in n for n in names), "A1 zip carries Table S37")
ck(not any("Governance" in n for n in names), "A2 zip has no Governance/")
ck(hashlib.md5(z.read("01_Manuscript.md")).hexdigest()
   == hashlib.md5(open(P(MD), "rb").read()).hexdigest(), "A3 zip manuscript == truth source")
for fn in SUPPS:
    member = "Supplementary/" + fn
    ck(member in names, f"A4 zip member present: {fn}")
    if member not in names:
        continue
    txt = z.read(member).decode("utf-8")
    hits = [t for t in TRAIL if t in txt]
    ck(not hits, f"A5 no audit trail in zip {fn}", f"hits={hits}")
    # R34: compare RAW bytes, not universal-newline-decoded text. With
    # core.autocrlf=true the working tree carries CRLF while a text read
    # silently normalises to LF, producing a false byte-mismatch after a
    # legitimate rebuild. Raw comparison is checkout-invariant.
    src = open(P("docs/Supplementary/" + fn), "rb").read()
    ck(hashlib.md5(z.read(member)).hexdigest() == hashlib.md5(src).hexdigest(),
       f"A6 zip supplement byte-identical to docs: {fn}")

manifest = z.read("MANIFEST.txt").decode("utf-8")
zreadme = z.read("README.md").decode("utf-8")
for tok in ("P0-", "Reviewer-2", "remediation", "code/", "门禁", "audit"):
    ck(tok not in manifest and tok not in zreadme, f"A7 no internal token {tok!r} in zip docs")
ck("4000" in manifest and "324" in manifest, "A8 MANIFEST locked counts")

print("\n[B] public Zenodo metadata")
zj = json.loads(READ(".zenodo.json"))
blob = json.dumps(zj, ensure_ascii=False)
for tok in ("Reviewer-2", "MAJOR statistical defects", "SHA256", "code/448", "code/450",
            "Nine verification checks", "d745824", "4537d4c", "3997", "remediation"):
    ck(tok not in blob, f"B1 public metadata free of {tok!r}")
ck(zj["version"] == "v2.9", "B2 version pinned to authorised v2.9", zj["version"])
ck("Osteoarthritis and Cartilage" in zj["description"], "B3 scientific description retained")
ck("23400860" in zj["notes"], "B4 concept DOI retained")
ck("Submission v2.9 (2026-11-30)" in zj["notes"] and
   zj["publication_date"] == "2026-11-30", "B5 v2.9 date and notes aligned")
ck("SOURCE_VERSION.txt" in zj["notes"], "B6 source-version pin disclosed publicly")

print("\n[C] cross-carrier science")
md, mir = READ(MD), READ(MIR)
ck(md == mir, "C1 manuscript mirror byte-identical")
for fn in SUPPS:
    ck(READ("docs/Supplementary/" + fn) == READ("Manuscript_Ready/Supplementary/" + fn),
       f"C2 supplement dual carrier identical: {fn}")
ck("MR in 13" in md and "MR ran in 13 phenotypes" in md,
   "C3 thirteen-phenotype scope in both abstract sentences")
ck("seven phenotypes" not in md, "C4 no stale seven-phenotype scope")
ck("site-specific 95% CIs" in md and "1.025–1.188" not in md,
   "C5 per-site CI qualification in counted zones (R27 supersedes the pooled envelope)")
ck("its null Egger intercept (p=0.558) supports balanced pleiotropy" in md,
   "C6 positive-control Egger attribution corrected")
ck("higher BMD associates with higher knee-OA risk" not in md.lower()
   or "Higher BMD associates with higher knee-OA risk" in md,
   "C7 Highlights association wording")
ck("no height-independent share is claimed" in md
   and "genome-wide significance at the strongest locus needs ~4×10⁶ participants (S8)" in md,
   "C8 uncertainty pointers landed")
reg = READ("docs/Supplementary/01_predictions_and_falsification.md")
ck("P6 is therefore *unresolved*" in reg, "C9 register X1 verdict unresolved")
ck("**X1 - F1 met its registered falsification condition; P6 fails (2026-11-17).**" not in reg,
   "C10 stale P6 FAILED verdict gone")
ck("No aggregate survival tally is quoted" in reg, "C11 no aggregate tally in register")
s37 = READ("docs/Supplementary/Table_S37_extended_bmd_sites.md")
ck("All ten pairs are evaluated within the prespecified family-2 panel" in s37,
   "C12 family-2 canonical in S37")
ck("do not enter the prespecified family-2" not in s37, "C13 retired family-2 exclusion gone")
ck("1.025–1.135" in s37 and "1.025–1.188" in s37, "C14 both CI envelopes disclosed in S37")

print("\n[D] locked counts")
aw = len([x for x in md.split("**Objective.**")[1].split("**Conclusions.**")[0].split()
          if re.search(r"[^\W_]", x)])
ck(aw <= 350, "D1 abstract within OAC cap", str(aw))
nums = re.sub(r"\bS\d+[A-Za-z]?\b", "", md)
nums = re.sub(r"\b1000G\b", "", nums)
nums = re.sub(r"\bF\d+\b", "", nums)
total = len(re.findall(r"\d+\.?\d*", nums))
ck(total == 4254, "D2 numeric multiset locked", str(total))
ck(md.count("[43]") >= 1 and md.count("[50]") >= 1, "D3 references present")

print("\n[E] negative self-tests (detectors must fire)")
probe = md + "\n**Decision (revised R22).**"
ck(any(t in probe for t in TRAIL), "E1 trail detector fires on injected tag")
probe2 = dict(zj, notes=zj["notes"] + " Reviewer-2 mandatory items")
ck("Reviewer-2" in json.dumps(probe2, ensure_ascii=False), "E2 metadata detector fires")
probe3 = s37 + "\nThe extension sites do not enter the prespecified family-2 multiplicity panel."
ck("do not enter the prespecified family-2" in probe3, "E3 family-2 detector fires")
probe4 = reg + "\nP6 is now scored FAILED at the prediction level."
ck("scored FAILED at the prediction" in probe4, "E4 P6 detector fires")

print("\n" + "=" * 56)
print(f"TOTAL: {PASS} PASS / {FAIL} FAIL")
raise SystemExit(1 if FAIL else 0)
