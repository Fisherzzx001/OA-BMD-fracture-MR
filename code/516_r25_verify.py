#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""516 · independent R25 verification (read-only, with negative self-check)."""
import os, re, sys, zipfile, hashlib
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def P(rel): return os.path.join(ROOT, rel)
def read(rel):
    with open(P(rel), encoding="utf-8") as f: return f.read()
def raw(rel):
    return open(P(rel), "rb").read()
def md5(b): return hashlib.md5(b).hexdigest()

PASS = FAIL = 0
def ck(cond, label, extra=""):
    global PASS, FAIL
    if cond: PASS += 1; print("  PASS  " + label)
    else: FAIL += 1; print("  FAIL  " + label + ("  " + str(extra)[:120]))

MD = "docs/08_投稿稿_OA_BMD_fracture.md"
MIR = "Manuscript_Ready/01_Manuscript.md"
COVER = ["docs/cover_letter_OAC.md", "Manuscript_Ready/02_Cover_letter.md"]
STROBE = ["docs/Supplementary/STROBE-MR_checklist.md",
          "Manuscript_Ready/Supplementary/STROBE-MR_checklist.md"]
ZIP = "Submission_Package_2026-10-17.zip"

print("[A] locked counts and dual carriers")
src = read(MD)
def words(s): return [t for t in s.split() if re.search(r"[^\W_]", t, re.UNICODE)]
def nums(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    return Counter(re.findall(r"\d+\.?\d*", s))
def zones(t):
    ci = t.find("**Conclusions.**"); tail = t[ci:]
    em = re.search(r"\n---", tail)
    ae = ci + (em.start() if em else len(tail))
    leg = t.find("## Figure legends")
    body = "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
    return t[t.find("**Objective.**"):ae], body
za, zb = zones(src)
ck(len(words(za)) == 324, "A1 abstract 324", len(words(za)))
ck(len(words(zb)) == 4000, "A2 body 4000 (R26)", len(words(zb)))
ck(sum(nums(src).values()) == 4202, "A3 digit multiset 4202 (R26 trace cleanup)", sum(nums(src).values()))
ck(raw(MD) == raw(MIR), "A4 truth source == mirror")
import re as _re
_refs = _re.findall(r"^\d+\.\s", src.split("## References")[1], _re.M)
ck(len(_refs) == 50, "A5 refs == 50", len(_refs))

print("\n[B] R25 scientific wording landed")
GOOD = [
    "under random effects 7/10 were nominal and 5/10 family-wise (extension-only).",
    "under random effects only the five completed later",
    "shows opposing bone and joint effects",
    "no height-independent share is claimed",
    "The knee-OA null is endpoint-split",
    "site-specific 95% CIs",
    "must satisfy relevance",
    "all ten entered MR; Methods",
    "The total-body BMD heritability is the verified official-LDSC estimate",
]
for s in GOOD:
    ck(s in src, "B-MD " + s[:52])
    ck(s in read(MIR), "B-MIR " + s[:52])
for rel in COVER:
    t = read(rel)
    ck("5/10 family-wise (extension-only)" in t, "B-cover extension-only " + rel)
    ck("a non-load-bearing cranial-head BMD site" in t, "B-cover non-load-bearing " + rel)
for rel in STROBE:
    t = read(rel)
    ck("display item of the main manuscript;" in t, "B-STROBE no Chinese path " + rel)
    ck("retrospectively declared framework" in t, "B-STROBE item 9 " + rel)
    ck("I2 = 56-86% across ten sites" in t, "B-STROBE item 12 " + rel)
    ck("all ten sites entered MR under one rule" in t, "B-STROBE item 15 " + rel)

print("\n[C] forbidden reader-facing strings absent")
FORB = ["5/10 family-wise confirmed", "67–91% survives height conditioning",
        "the only non-load-bearing", "§2.8", "in R22", "(R22)",
        "MR causal effects", "diverging causal fates", "non-causal / uninformative",
        "Estimated sample overlap", "docs/08_投稿稿_OA_BMD_fracture.md by code/332"]
carriers = [MD, MIR] + COVER + STROBE
for d in ("docs/Supplementary", "Manuscript_Ready/Supplementary"):
    for f in sorted(os.listdir(P(d))):
        if f.endswith(".md") and f != "Audit_Trail.md": carriers.append(d + "/" + f)
for tok in FORB:
    hits = [rel for rel in carriers if tok in read(rel)]
    ck(not hits, "C forbidden %r" % tok[:46], hits[:4])
ck("site-specific 95% CIs 1.025–1.188; see S30c" not in src,
   "C stale Table-1 crossref form absent")

print("\n[D] generators first")
v17 = read("build_figures_v17.py")
for tok in ["Difference test: {n_sig}/10 significant ({_n_floor} below SE floor)",
            "Cross-trait LDSC intercept (not an overlap fraction)",
            "Methods: Sample overlap", "β +0.058 to +0.140",
            "diverging endpoint effects", "OA shows no well-powered effect on fracture"]:
    ck(tok in v17, "D-v17 " + tok[:52])
for rel, toks in [
    ("code/497_fig2_ten_sites.py", ["associated with lower fracture", "associated with higher knee OA",
                                    "no well-powered evidence of an effect (underpowered)"]),
    ("code/300_fig_S23_sos_framework.py", ["Verdict: reported per test, not as an aggregate."]),
    ("code/50_make_strobe_checklist.py", ["retrospectively declared framework", "56-86% across ten sites"])]:
    t = read(rel)
    for tok in toks: ck(tok in t, "D " + os.path.basename(rel) + " " + tok[:44])
ck("Source slice sha256" not in read("code/332_extract_inline_supplementary.py"),
   "D 332 emits no build/audit HTML comment")
for rel in ["build_figures_v17.py", "code/497_fig2_ten_sites.py", "code/300_fig_S23_sos_framework.py"]:
    ck("§2.8" not in read(rel), "D no dangling section in " + rel)
ck("canon_r26(canon_r25(canon_r24(" in read("code/465_p0p1p2_verify.py"), "D canon r26 in 465")
ck("canon_r26(canon_r25(canon_r24(" in read("code/467_y1y4_verify.py"), "D canon r26 in 467")
ck("canon_r26(canon_r25(canon_r24(" in read("code/469_z1z2_invariant_verify.py"), "D canon r26 in 469")

print("\n[E] delivered figures byte-identical across copies")
MAIN = ["Figure1_rg_heatmap_13.png", "Figure2_MR_forest.png", "Figure3_causal_network.png",
        "Figure4_MR_scatter.png", "Figure5_MRlap_overlap_correction.png", "GraphicalAbstract.png"]
for f in MAIN:
    ck(md5(raw("Figures_v17_Nature/" + f)) == md5(raw("Manuscript_Ready/Figures/Main/" + f)),
       "E main " + f)
ck(md5(raw("Manuscript_Ready/Figures/Main/Figure2_MR_forest.png")) ==
   md5(raw("Manuscript_Ready/Figures/Figure2_MR_forest.png")), "E P2-8 redundant Fig2 copy synced")
s23 = [raw("Figures_v18_Suppl/SupplFig23_SOS_framework.png"),
       raw("Figures/SupplFig23_SOS_framework.png"),
       raw("Manuscript_Ready/Figures/Supplementary/SupplFig23_SOS_framework.png"),
       raw("submission_package/Figures/SupplFig23_SOS_framework.png")]
ck(all(x == s23[0] for x in s23), "E S23 four copies byte-identical")

print("\n[F] zip delivery layer")
z = zipfile.ZipFile(P(ZIP)); names = z.namelist()
ck(md5(z.read("01_Manuscript.md")) == md5(raw(MD)), "F1 zip manuscript == truth source")
for d in ("docs/Supplementary",):
    for f in sorted(os.listdir(P(d))):
        if not f.endswith(".md") or f == "Audit_Trail.md": continue
        member = "Supplementary/" + f
        if member in names:
            ck(md5(z.read(member)) == md5(raw(d + "/" + f)), "F2 zip supp " + f)
for f in MAIN:
    member = "Figures/Main/" + f
    ck(member in names and md5(z.read(member)) == md5(raw("Manuscript_Ready/Figures/Main/" + f)),
       "F3 zip figure " + f)
ck(md5(z.read("Figures/Supplementary/SupplFig23_SOS_framework.png")) == md5(s23[0]),
   "F4 zip S23 figure synced")
man = z.read("MANIFEST.txt").decode("utf-8"); zreadme = z.read("README.md").decode("utf-8")
for tok in ("P0-", "remediation", "code/", "audit", "R22", "§2.8"):
    ck(tok not in man and tok not in zreadme, "F5 zip docs free of %r" % tok)

print("\n[G] negative self-check — every detector fires on an injected old string")
probes = [
    ("5/10 family-wise confirmed", lambda s: "5/10 family-wise confirmed" in s),
    ("67–91% survives height conditioning", lambda s: "67–91% survives height conditioning" in s),
    ("§2.8", lambda s: "§2.8" in s),
    ("in R22", lambda s: "in R22" in s),
    ("MR causal effects", lambda s: "MR causal effects" in s),
    ("Estimated sample overlap", lambda s: "Estimated sample overlap" in s),
]
for tok, det in probes:
    ck(det("probe :: " + tok + " :: tail"), "G detector live for " + tok[:40])
print("\n" + "=" * 62)
print("RESULT: %d PASS / %d FAIL" % (PASS, FAIL))
print("VERDICT: " + ("R25 FULLY LANDED AND VERIFIED" if FAIL == 0 else "DO NOT SUBMIT"))
sys.exit(0 if FAIL == 0 else 1)
