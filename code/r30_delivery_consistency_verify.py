# -*- coding: utf-8 -*-
"""R30 three-layer delivery verifier.

Layer A: semantic regex sweep of text carriers (not just fixed literals).
Layer B: figure layer — source-token audit + byte identity + sha256 pin.
Layer C: code/deposit reproduction state consistency.

Run: python code/r30_delivery_consistency_verify.py
"""
import csv
import hashlib
import io
import json
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZIP = os.path.join(ROOT, "Submission_Package_2026-10-17.zip")
OK = 0
BAD = 0


def ck(cond, label, extra=""):
    global OK, BAD
    if cond:
        OK += 1
        print("  PASS  " + label)
    else:
        BAD += 1
        print("  FAIL  " + label + ("  " + str(extra) if extra else ""))


def rd(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace") as f:
        return f.read()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def docx_text(b):
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        xml = z.read("word/document.xml").decode("utf-8", "replace")
    return re.sub(r"<[^>]+>", "", xml)


# ---------------------------------------------------------------- A. text layer
print("\n[A. semantic text sweep]")
TEXT_FILES = [
    "docs/08_投稿稿_OA_BMD_fracture.md",
    "Manuscript_Ready/01_Manuscript.md",
    "docs/cover_letter_OAC.md",
    "Manuscript_Ready/02_Cover_letter.md",
]
for fn in sorted(os.listdir(os.path.join(ROOT, "docs", "Supplementary"))):
    if fn.endswith(".md") and fn != "Audit_Trail.md":
        TEXT_FILES.append("docs/Supplementary/" + fn)
        TEXT_FILES.append("Manuscript_Ready/Supplementary/" + fn)

texts = []
for rel in TEXT_FILES:
    p = os.path.join(ROOT, rel)
    if os.path.exists(p):
        texts.append((rel, rd(rel)))
with zipfile.ZipFile(ZIP) as z:
    for n in z.namelist():
        if n.endswith(".md") or n.endswith(".txt"):
            texts.append(("zip:" + n, z.read(n).decode("utf-8", "replace")))
        elif n.endswith(".docx"):
            texts.append(("zip:" + n, docx_text(z.read(n))))
for rel in ("submission_package/Cover_Letter.docx",):
    p = os.path.join(ROOT, rel)
    if os.path.exists(p):
        texts.append((rel, docx_text(open(p, "rb").read())))

PATTERNS = [
    (r"achieved\s+(?:observed\s+)?power[^\n]{0,90}(?:0\.14|0\.17|0\.26|0\.28)",
     "no achieved/observed-power explanation with stale numbers"),
    (r"power\s+0\.14(?:[\u2013\-]|to)\s*0\.26", "no power 0.14–0.26 variant"),
    (r"underpowered\s*\(?\s*0\.14", "no underpowered(0.14 ...) variant"),
    (r"exclud(?:es|ing)\s+only\s*\|β\|\s*[≥>]\s*0\.09", "no 0.09-as-exclusion-bound variant"),
    (r"9/10\s+meeting\s+family-wise", "no false selfrep family-wise label"),
    (r"neither\s+sampling\s+error\s+nor\s+sub-phenotype", "no exclusive sub-phenotype dismissal"),
    (r"attenuation\s+reflects\s+size\s+confounding", "no mechanism-identification phrasing"),
    (r"Among\s+the\s+first\s+direct\s+MR\s+tests", "no stale novelty priority claim"),
    (r"Interpretive\s+note\s*\(M3\)", "no internal M3 heading in delivery text"),
    (r"Values\s+are\s+the\s+deposited\s+MVMR\s+estimates", "no false deposited-values claim"),
    (r"counts\s+executed\s+tests\s+only", "no retired 9/10 verdict in delivery text"),
    (r"bound\s+is\s+only\s*\|β\|", "no \"bound is only\" reverse-MR variant"),
    (r"9/10\s+at\s+exploratory\s+α", "no mislabelled exploratory alpha"),
    (r"red\s+open\s+bars", "no open-red-bar caption for solid orange bars"),
    (r"is\s+underpowered\s+and\s+means", "no post-hoc-power framing of Egger null"),
    (r"Statistical\s+power\s+of\s+the\s+two-sample\s+MR\s+design", "no retired Figure S16 name"),
    (r"0\.09\s+is\s+MDE", "no dangling 0.09 legend aside"),
    (r"Tables\s+3/S13", "no Table 3 cross-reference for per-SNP F"),
    (r"Two\s+attenuation\s+conventions\s+are\s+shown", "no dual-convention S9 residue"),
    (r"either\s+attenuation\s+column", "no either-column S9 residue"),
]
for pat, label in PATTERNS:
    hits = [rel for rel, t in texts if re.search(pat, t, flags=re.I)]
    ck(not hits, label, hits[:4])

for rel, t in texts:
    if rel.endswith("01_Manuscript.md") or rel.endswith("08_投稿稿_OA_BMD_fracture.md"):
        ck("9/10 at α=0.005, exploratory" in t, rel + " selfrep label de-escalated")
        ck("That gap is exposure-side inflation within comparator limits" in t,
           rel + " comparator-bounded attribution")
        ck("so attenuation is size-consistent, not simple dilution" in t,
           rel + " mechanism wording softened")

# ---------------------------------------------------------------- B. figure layer
print("\n[B. figure source + byte layer]")
FIG_SOURCES = {
    "build_figures_v17.py": [
        "Achieved power vs effect size",
        "Achieved power (two-sided",
        "power 0.14",
        "excludes only |β| > 0.090–0.105",
    ],
    "code/300_fig_S23_sos_framework.py": [
        "underpowered",
        "(0.14-0.26)",
        "67-91% non-size;",
    ],
}
for rel, stale in FIG_SOURCES.items():
    src = rd(rel)
    for s in stale:
        ck(s not in src, "%s source absent: %s" % (rel, s))
ck("Design sensitivity, not observed power" in rd("build_figures_v17.py"),
   "Figure8 redesigned as design sensitivity")
ck("bounded by 95% CI upper limits" in rd("build_figures_v17.py"),
   "Figure3 no longer prints power 0.14")
ck("no share claimed" in rd("code/300_fig_S23_sos_framework.py"),
   "S23 P4 no stale 67-91% share")

FIG_GROUPS = {
    "Figure3_causal_network.png": [
        "Figures_v17_Nature/Figure3_causal_network.png",
        "Figures/Figure3_causal_network.png",
        "Manuscript_Ready/Figures/Main/Figure3_causal_network.png",
    ],
    "SupplFig16_mr_power.png": [
        "Figures_v18_Suppl/SupplFig16_mr_power.png",
        "Manuscript_Ready/Figures/Supplementary/SupplFig16_mr_power.png",
    ],
    "SupplFig23_SOS_framework.png": [
        "Figures_v18_Suppl/SupplFig23_SOS_framework.png",
        "Figures/SupplFig23_SOS_framework.png",
        "submission_package/Figures/SupplFig23_SOS_framework.png",
        "Manuscript_Ready/Figures/Supplementary/SupplFig23_SOS_framework.png",
    ],
}
FIG_SHA = {
    "Figure3_causal_network.png": "347739451cf994656913b93a31ff5e90b3d49ffc0ae11d89fb211149702c98ca",
    "SupplFig16_mr_power.png": "7f8e0b7f521d17eb00ef758a0982a4555ad9ec6263b8a20ff8d1161630ce1182",
    "SupplFig23_SOS_framework.png": "39193b64a2439d9f9b519cbc33650322215d31ef2a5969df057dabf664e72ff0",
}
ZIP_FIG = {
    "Figure3_causal_network.png": "Figures/Main/Figure3_causal_network.png",
    "SupplFig16_mr_power.png": "Figures/Supplementary/SupplFig16_mr_power.png",
    "SupplFig23_SOS_framework.png": "Figures/Supplementary/SupplFig23_SOS_framework.png",
}
with zipfile.ZipFile(ZIP) as zf:
    zip_bytes = {name: zf.read(member) for name, member in ZIP_FIG.items()}

for name, paths in FIG_GROUPS.items():
    blobs = [open(os.path.join(ROOT, p), "rb").read() for p in paths]
    ck(all(b == blobs[0] for b in blobs), "%s all copies byte-identical" % name)
    zb = zip_bytes[name]
    ck(zb == blobs[0], "%s zip member matches source" % name)
    ck(sha(zb) == FIG_SHA[name], "%s sha256 pin" % name, sha(zb))

# ---------------------------------------------------------------- C. reproduction layer
print("\n[C. code/deposit state layer]")
src521 = rd("code/521_ten_site_mvmr.py")
ck("COMPLETED_NO_HARD_EXIT" in src521, "521 records executable no-hard-exit contract")
ck("DOCUMENTED_DISCREPANCY" in src521, "521 carries discrepancy into deposit")
ck('raise SystemExit("REPRODUCTION GATE FAILED' not in src521,
   "521 no longer hard-exits before deposit write")
dep = json.load(open(os.path.join(ROOT, "code/output/genetics/r27_ten_site_mvmr.json"), encoding="utf-8"))
ck(dep.get("reproduction_gate_status") == "DOCUMENTED_DISCREPANCY", "deposit status")
ck(dep.get("reproduction_gate_execution") == "COMPLETED_NO_HARD_EXIT", "deposit execution")
ck(len(dep.get("published_vs_recomputed_delta", [])) == 9, "deposit retains 9 deltas")
ck(set(dep.get("published_table_baseline", {})) == {"height", "bmi"}, "deposit dual baseline")

rows = {}
for key in ("height", "bmi"):
    with io.open(os.path.join(ROOT, "code", "output", "genetics",
                              "mvmr_ten_site_%s.csv" % key), encoding="utf-8") as f:
        rows[key] = {r["site"]: r for r in csv.DictReader(f)}
for item in dep.get("published_vs_recomputed_delta", []):
    table, site, recomputed, published = item
    key = "height" if table == "S9" else "bmi"
    r = rows[key].get(site)
    ck(r is not None and abs(float(r["theta_bmd"]) - float(recomputed)) < 5e-5,
       "deposit delta traceable to CSV: %s %s" % (table, site))

# Canon wiring.
for rel in ("code/465_p0p1p2_verify.py", "code/467_y1y4_verify.py",
            "code/469_z1z2_invariant_verify.py"):
    ck("from r30_canon import canon_r30" in rd(rel), rel + " imports r30 canon")
    ck("from r31_canon import canon_r31" in rd(rel), rel + " imports r31 canon")
    ck("from r32_canon import canon_r32" in rd(rel), rel + " imports r32 canon")
    ck("from r34_canon import canon_r34" in rd(rel), rel + " imports r34 canon")
ck("canon_r34(canon_r32(canon_r31(canon_r30(canon_r29(canon_r28(canon_r27(canon_pre)))))))" in
   rd("code/469_z1z2_invariant_verify.py"), "469 r34 canon applied outermost")
ck("canon_r34(canon_r32(" in rd("code/465_p0p1p2_verify.py"), "465 r34 canon applied")
ck("canon_r34(canon_r32(" in rd("code/467_y1y4_verify.py"), "467 r34 canon applied")
# R31 positive anchors: the delivered captions must match the redrawn figures.
for rel, t in texts:
    if rel.endswith("08_投稿稿_OA_BMD_fracture.md"):
        ck("null or uninformative relationships" in t, rel + " Fig3 caption uninformative")
        ck("orange filled bars are the three null pairs" in t, rel + " S16 caption solid bars")
        ck("the reverse-MR MDE is |β|≥0.09" in t, rel + " reverse MDE not exclusion bound")

# Negative self-tests.
probe = "yet its achieved power is 0.14–0.26"
ck(any(re.search(pat, probe, flags=re.I) for pat, _ in PATTERNS),
   "negative self-test: achieved-power variant detected")
probe2 = "red open circles the null pairs (excluding only |β|≥0.09)"
ck(any(re.search(pat, probe2, flags=re.I) for pat, _ in PATTERNS),
   "negative self-test: 0.09 exclusion variant detected")

print("\n" + "=" * 68)
print("R30 VERIFIER: %d/%d PASS  FAIL=%d" % (OK, OK + BAD, BAD))
sys.exit(0 if BAD == 0 else 1)
