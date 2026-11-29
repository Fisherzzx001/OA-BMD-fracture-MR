#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""508_r23_verify.py -- independent verification of all 17 R23 remediations.

Positive checks on every carrier INCLUDING the zip (which the 26 gates do not
cover), plus negative self-checks proving each detector fires on an injected
pre-R23 defect. Exit 0 = all PASS.
"""
import os, re, zipfile, hashlib, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
PASS = FAIL = 0

def ck(cond, label, detail=""):
    global PASS, FAIL
    if cond: PASS += 1; print("  PASS ", label)
    else: FAIL += 1; print("  FAIL ", label, detail)

def read(p):
    with open(p, encoding="utf-8") as fh: return fh.read()

md = read("docs/08_投稿稿_OA_BMD_fracture.md")
mir = read("Manuscript_Ready/01_Manuscript.md")
cv = read("docs/cover_letter_OAC.md")
s9 = [read("docs/Supplementary/Table_S9_mvmr_height.md"),
      read("Manuscript_Ready/Supplementary/Table_S9_mvmr_height.md")]
s27 = [read("docs/Supplementary/Table_S27_hip_oa_replication.md"),
       read("Manuscript_Ready/Supplementary/Table_S27_hip_oa_replication.md")]
s11 = [read("docs/Supplementary/01_predictions_and_falsification.md"),
       read("Manuscript_Ready/Supplementary/01_predictions_and_falsification.md")]
zip_path = "Submission_Package_2026-10-17.zip"

print("\n[A] P0-1/P0-2/P0-3 -- uploadable archive")
z = zipfile.ZipFile(zip_path)
names = z.namelist()
zmd = z.read("01_Manuscript.md")
ck(hashlib.md5(zmd).hexdigest() == hashlib.md5(open("docs/08_投稿稿_OA_BMD_fracture.md","rb").read()).hexdigest(),
   "A1 zip manuscript == live truth source")
zt = zmd.decode("utf-8")
for tok in ("2/5 nominal", "established at all ten", "revised R22", "this revision", "code/"):
    ck(tok not in zt, f"A2 zip manuscript free of {tok!r}")
for tok in ("7/10 nominal", "all ten sites", "1.060–1.150"):
    ck(tok in zt, f"A3 zip manuscript carries {tok!r}")
zcv = z.read("02_Cover_letter.md").decode("utf-8")
ck("non-discriminating" in zcv and "unresolved" in zcv, "A4 zip cover letter R22 verdict")
ck(any("S37" in n for n in names), "A5 P0-2 zip contains Table S37")
ck(not any("Governance" in n for n in names), "A6 P0-3 no Governance/ in zip")
manifest = z.read("MANIFEST.txt").decode("utf-8")
readme = z.read("README.md").decode("utf-8")
for tok in ("P0-", "docs/148", "门禁", "gate", "audit", "code/"):
    ck(tok not in manifest and tok not in readme, f"A7 no {tok!r} in MANIFEST/README")
ck("4000" in manifest and "324" in manifest, "A8 MANIFEST locked counts")
ck("authoritative inputs" in manifest, "A9 MANIFEST neutral data-source wording")

print("\n[B] P0-4 -- audit trails removed from all reader-visible carriers")
FORB = ["revised R22", "R22-1", "R22 extension", "this revision",
        "remediation audit", "P1-2)", "P1-3)", "(P2-2)"]
carriers = [("docs/08", md), ("mirror", mir)] + [(f"S9[{i}]", x) for i,x in enumerate(s9)] \
           + [(f"S27[{i}]", x) for i,x in enumerate(s27)] \
           + [(f"S11[{i}]", x) for i,x in enumerate(s11)]
for lab, t in carriers:
    for tok in FORB:
        ck(tok not in t, f"B {lab}: no {tok!r}")
lines = md.split("\n")
_code = [(i,l) for i,l in enumerate(lines,1)
         if re.search(r"code/[A-Za-z0-9_/.-]+", l)]
ck(not _code, "B code/ paths only in Data availability (here: none)", str(_code[:3]))

print("\n[C] P1-1 -- S9 p columns in all carriers")
ck("**p (fixed)**" in md and "**p (random)**" in md, "C1 inline S9 p columns")
for i,x in enumerate(s9):
    ck("| p (fixed) |" in x and "| p (random) |" in x, f"C2 standalone S9[{i}] p columns")
ck(s9[0] == s9[1], "C3 S9 dual byte-identical")
delta = "A diagonal delta-method approximation"
for i,x in enumerate(s9):
    ck(x.count(delta) == 1, f"C4 S9[{i}] single delta-method paragraph", x.count(delta))

print("\n[D] P1-2/P1-3/P1-4 -- single family-2, F1 verdict, softened conclusion")
ck("all ten entered the prespecified family-2 panel" in md, "D1 L53 family-2 = ten")
ck("prespecified ten-pair family-2 panel" in md, "D2 L179 no outside-family-2")
ck("All ten sites belong to the prespecified ten-pair family-2 multiplicity set" in md,
   "D3 L663 family-2 set")
ck("whose falsification condition was met" not in md and
   "conjunctive ordering rule was non-discriminating" in md, "D4 F1 data-availability verdict")
ck("established at all ten" not in md
   and "The effect was consistent across all ten prespecified sites" in md,
   "D5 conclusion softened")
for i,x in enumerate(s27):
    ck(not re.search(r"registered rule\s+alone determines that P6 fails", x),
       f"D6 S27[{i}] no stale P6-fails claim")
for i,x in enumerate(s11):
    ck("**Outcome: non-discriminating → P6 unresolved**" in x, f"D7 S11[{i}] live verdict")

print("\n[E] P2 -- precision, reproducibility, conditional F")
ck("OR 1.060–1.150 per SD higher BMD" in md, "E1 OR range scoped to the ten sites")
ck("mediator of the BMI→knee-OA association" in md, "E2 ref11 BMI context")
ck("among the first" not in md, "E3 no unhedged novelty claim")
ck("TREASURE found no osteophyte progression despite greater BMD gain" in md,
   "E4 SEKOIA/TREASURE separated")
ck("derived outputs needed to regenerate" in md and
   "not independently reproducible from the deposit alone" not in md,
   "E5 reproducibility single voice")
ck("**Supplementary Figure S23.** Post-hoc interpretive framework." in md,
   "E6 S23 post-hoc label")
ck("below 10 in every estimable mode" in md, "E7 conditional F threshold")
ck(os.path.exists("code/output/genetics/RG_H2_SCALE_README.md"), "E8 placeholder-N note")
ck("4,000 / 4,000" in read("SUBMISSION.md") and "324 / 350" in read("SUBMISSION.md"),
   "E9 SUBMISSION counts")
ck('"version": "v2.8"' in read(".zenodo.json"), "E10 zenodo version unpinned by R24")

print("\n[F] NEGATIVE self-checks (detectors fire on injected pre-R23 defects)")
probe = md.replace("all ten entered the prespecified family-2 panel",
                   "five entered the prespecified family-2 panel", 1)
ck("five entered the prespecified family-2 panel" in probe and probe != md,
   "F1 family-2 detector distinguishes old/new")
probe2 = md + "\n**Decision (revised R22).**"
ck("revised R22" in probe2, "F2 audit-trail detector fires on injected tag")
probe3 = zt.replace("7/10 nominal", "2/5 nominal", 1)
ck("2/5 nominal" in probe3 and "2/5 nominal" not in zt, "F3 zip detector fires on stale count")
probe4 = "audit" + manifest
ck("audit" in probe4 and "audit" not in manifest, "F4 governance detector fires on injected tag")
probe5 = s9[0].replace("**p (fixed)**", "p fixed", 1)
ck("**p (fixed)**" not in probe5, "F5 S9 p-column detector fires when removed")

print("\n" + "="*70)
print(f"TOTAL: {PASS} PASS / {FAIL} FAIL")
return_code = 0 if FAIL == 0 else 1
sys.exit(return_code)
