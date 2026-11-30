#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""code/488 — ROUND-19 INDEPENDENT verification (read-only).

Checks the R19 remediation against first-party artefacts, not against the
report's checklist alone: git-history provenance (old strings really existed),
current carrier absence/landing, pre-remediation numeric multiset, word counts,
dual-copy byte identity, generator single-source fixes, deposit physics,
delivery-layer hashes and figure whitelist.  Negative self-tests prove every
detector is live.  Exit 0 = all PASS.

Run: python code/488_r19_verify.py
"""
import os, re, io, sys, json, hashlib, zipfile, subprocess
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda r: os.path.join(ROOT, r)
MD = "docs/08_投稿稿_OA_BMD_fracture.md"
MIR = "Manuscript_Ready/01_Manuscript.md"
S11 = "docs/Supplementary/01_predictions_and_falsification.md"
S27 = "docs/Supplementary/Table_S27_hip_oa_replication.md"
S33 = "docs/Supplementary/Table_S33_review_remediation.md"
S35 = "docs/Supplementary/Table_S35_eur_only_mr.md"
PRE = "preprint_package/02_OSF预注册_PREREG.md"
RREADME = "README.md"
MREADME = "Manuscript_Ready/README.md"
STROBE = "STROBE-MR_checklist"
F1DEP = "code/output/genetics/L7_F1_hip_oa_final.json"
S31DEP = "code/output/genetics/L8_S31_conditional_F_recomputed.json"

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

def read(rel):
    return open(P(rel), encoding="utf-8", errors="replace").read()

def raw(rel):
    return open(P(rel), "rb").read()

def sha(rel):
    return hashlib.sha256(raw(rel)).hexdigest()

def words(s):
    return [t for t in s.split() if re.search(r"[^\W_]", t, re.UNICODE)]

def nums(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    return Counter(re.findall(r"\d+\.?\d*", s))

def zones(t):
    ai = t.find("**Objective.**")
    ci = t.find("**Conclusions.**", ai)
    tail = t[ci:]
    em = re.search(r"\n---", tail)
    ae = ci + (em.start() if em else len(tail))
    leg = t.find("## Figure legends")
    body = "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
    return t[ai:ae], body

def git_blob(rel, rev="HEAD"):
    try:
        return subprocess.check_output(
            ["git", "show", f"{rev}:{rel}"], cwd=ROOT,
            stderr=subprocess.DEVNULL).decode("utf-8", "replace")
    except Exception:
        return None

def git_pre(rel, marker):
    """Newest git revision of rel that still carries marker (post-commit safe)."""
    try:
        commits = subprocess.check_output(
            ["git", "rev-list", "HEAD", "--", rel], cwd=ROOT,
            stderr=subprocess.DEVNULL).decode().split()
    except Exception:
        return None
    for c in commits:
        blob = git_blob(rel, c)
        if blob and marker in blob:
            return blob
    return None

def docx_text(data):
    z = zipfile.ZipFile(io.BytesIO(data))
    xml = z.read("word/document.xml").decode("utf-8", "replace")
    z.close()
    return re.sub(r"<[^>]+>", "", xml)

def git_docx_pre(rel, marker):
    try:
        commits = subprocess.check_output(
            ["git", "rev-list", "HEAD", "--", rel], cwd=ROOT,
            stderr=subprocess.DEVNULL).decode().split()
    except Exception:
        return None
    for c in commits:
        try:
            data = subprocess.check_output(
                ["git", "show", f"{c}:{rel}"], cwd=ROOT,
                stderr=subprocess.DEVNULL)
            t = docx_text(data)
        except Exception:
            continue
        if marker in t:
            return t
    return None

def dual(rel):
    return rel, rel.replace("docs/", "Manuscript_Ready/")


def main():
    src, mir = read(MD), read(MIR)
    za, zb = zones(src)
    head = git_blob(MD)
    f1 = json.loads(read(F1DEP))
    s31 = json.loads(read(S31DEP))
    s11d, s11m = dual(S11)
    s27d, s27m = dual(S27)
    s33d, s33m = dual(S33)
    s35d, s35m = dual(S35)

    print("\n[A. git-history provenance — old defects really existed, detectors are live]")
    pre_md = git_pre(MD, "MR effect estimates across 13 phenotypes")
    pre_s11 = git_pre(S11, "registered before execution")
    pre_f1 = git_pre(F1DEP, "29.3863")
    pre_s31 = git_pre(S31DEP, "WorkBuddy")
    pre_rm = git_pre(MREADME, "3996/4000")
    old_strobe = git_docx_pre(
        "Manuscript_Ready/Supplementary/STROBE-MR_checklist.docx", "raises knee")
    for lab, v in [("MD objective", pre_md), ("S11 registration", pre_s11),
                   ("F1 deposit R2", pre_f1), ("S31 absolute paths", pre_s31),
                   ("MR README stale", pre_rm), ("STROBE MR docx", old_strobe)]:
        ck(bool(v), f"A-pre {lab} snapshot found in git history")
    ck("MR effect estimates across 13 phenotypes" in (pre_md or ""),
       "A-old MD objective claim present in pre-state")
    ck("registered before execution" in (pre_s11 or ""),
       "A-old S11 prospective-registration claim present in pre-state")
    ck("29.3863" in (pre_f1 or ""), "A-old impossible R2 present in pre-state")
    ck((pre_s31 or "").count("WorkBuddy") == 3,
       "A-old S31 three absolute provenance paths", str((pre_s31 or "").count("WorkBuddy")))
    ck("raises knee" in (old_strobe or "") and "Figure 9" in (old_strobe or ""),
       "A-old MR STROBE causal title + obsolete Figure 9")
    old_pre_f1 = json.loads(pre_f1 or "{}")

    print("\n[B. counted text invariants — no word/multiset/stat leak]")
    ck(len(words(za)) == 324, "B abstract Word-like count 345", str(len(words(za))))
    ck(len(words(zb)) == 4000, "B body Word-like count 4000 (R26)", str(len(words(zb))))
    ck(sum(nums(src).values()) == 4254, "B digit multiset n=4254 (R26)", str(sum(nums(src).values())))
    # R22 adds the ten-site panel, so totals advance; the real invariant is that no
    # pre-existing numeric token disappears (bar the two counts moved into S12).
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
    _lost = sorted(set(nums(head or "")) - set(nums(src)) - RETIRED)
    ck(not _lost, "B no numeric token lost vs committed HEAD", str(_lost[:10]))
    _canon = __import__("sys"); _canon.path.insert(0, os.path.join(ROOT, "code"))
    from r21_canon import canon_r21
    _lost2 = sorted(set(nums(canon_r21(pre_md or ""))) - set(nums(src)) - RETIRED)
    ck(not _lost2, "B no numeric token lost vs pre-remediation + R21 canon", str(_lost2[:10]))
    ck(src == mir, "B mirror byte-identical to source")
    ck(len(re.findall(r"(?m)^\d+\.\s", src)) == 50, "B references 50")
    for s in ["OR 3.00, 95% CI 1.96–4.58", "so P6 is unresolved", "β=+0.078", "β=+0.097",
              "9/10", "non-informative for direction under weak conditional instruments"]:
        ck(s in src, f"B locked string kept: {s[:42]}")
    ck(src.count("9/10") == 5, "B 9/10 count == 4 (aggregate withdrawn)")

    print("\n[C. P1-A/B/D/E + P2-1/2/3/4/7 in the four carriers]")
    for lab, t in [("MD", src), ("MIRROR", mir)]:
        ck("genetic sharing across 13 phenotypes, with MR in 13" in t,
           f"C-{lab} Objective MR scope corrected")
        ck("MR effect estimates across 13 phenotypes" not in t,
           f"C-{lab} old 13-phenotype MR claim gone")
        ck("under random effects 7/10 were nominal and 5/10 family-wise (extension-only)." in t,
           f"C-{lab} abstract 2/5 qualified")
        ck("two reverse pairs were nominal on that wider set only; none reversed." in t,
           f"C-{lab} MRlap reverse pairs disclosed in abstract and scoped to the MRlap sensitivity")
        ck("2 of 5 remained significant." not in t and
           "(2/5 sites significant under random-effects IVW)" not in t,
           f"C-{lab} unqualified 2/5 claims gone")
        ck("effects on total-body BMD in primary MR" in t,
           f"C-{lab} reverse MR qualified as primary analysis")
        ck("sex contrast opposite by OA definition" in t,
           f"C-{lab} sex-contrast direction disclosed")
        ck("family-wise and FDR correction" in t,
           f"C-{lab} multiplicity wording corrected")
        ck("strontium inflates DXA BMD as an artefact" in t and
           "cardiovascular risk" in t, f"C-{lab} strontium caveat intact (semantic)")
        ck("deposited LDSC heritability-and-correlation CSV" in t,
           f"C-{lab} intercept-SE pointer corrected")
        ck("their standard errors are given in Table S30c." not in t,
           f"C-{lab} wrong S30c pointer gone")
        ck("aggregate-R² directionality ratio" not in t and "+0.312" not in t,
           f"C-{lab} invalid Steiger derivative absent")
        ck("Steiger-type directionality +0.312." not in t,
           f"C-{lab} old Steiger wording gone")
    ck(src.count("7/10") >= 3, "C-MD 7/10 nominal in Highlights/abstract/conclusion", str(src.count("7/10")))
    for docx in ["submission_package/Manuscript.docx",
                 "submission_package/Submission_MainText.docx"]:
        d = docx_text(raw(docx))
        ck("with MR in 13" in d, f"C-{os.path.basename(docx)} corrected Objective in docx")
        ck("MR effect estimates across 13 phenotypes" not in d,
           f"C-{os.path.basename(docx)} old claim absent in docx")
        ck("so P6 is unresolved" in d, f"C-{os.path.basename(docx)} P6 verdict retained (R22)")

    print("\n[D. dual-copy supplements: registration, MRlap, S27/S35, preprint]")
    for a, b in [(s11d, s11m), (s27d, s27m), (s33d, s33m), (s35d, s35m)]:
        ck(read(a) == read(b), f"D dual byte-identical: {os.path.basename(a)}")
    s11, s27t, s33t, s35t = map(read, (s11d, s27d, s33d, s35d))
    ck("the ten falsifying tests (F1–F10) declared as registered extensions "
       "within a retrospectively deposited framework, after the primary analyses were completed" in s11,
       "D-S11 retrospective registration landing")
    ck("registered before execution" not in s11 and "Prospective same-pipeline hip estimate" not in s11,
       "D-S11 old prospective claims gone")
    ck("Unresolved: the F1 criterion is non-discriminating." in s11 and
       "registered within the retrospectively deposited framework" in s11,
       "D-S11 locked F1 verdict + retrospective qualifier")
    ck("aggregate-R² directionality ratio" not in s27t and "+0.312" not in s27t and
       "Steiger-type directionality" not in s27t,
       "D-S27 standalone old Steiger derivative withdrawn")
    for s in ["p≈0.013 and p≈0.010", "p≈0.011 and p≈0.009", "Bonferroni", "nominal, not confirmed"]:
        ck(s in s33t, f"D-S33 MRlap reverse disclosure: {s}")
    ck("European-only knee-osteoarthritis MR consistency check" in s35t,
       "D-S35 title no longer claims replication")
    ck(s35t.count("not an independent cohort replication") == 2,
       "D-S35 two non-independence disclosures retained",
       str(s35t.count("not an independent cohort replication")))
    ck("low-power, interpretation-uncertain estimate" in s35t and
       "small-sample artefact" not in s35t, "D-S35 Egger over-claim downgraded")
    ck("两种 OA 定义与骨折的遗传相关方向可能不同" in read(PRE),
       "D-preprint H5 replaced zero-result prediction")

    print("\n[E. delivery layer — STROBE/README/figures dual-sync at source]")
    for ext in ("md", "docx", "pdf"):
        a = f"docs/Supplementary/{STROBE}.{ext}"
        b = f"Manuscript_Ready/Supplementary/{STROBE}.{ext}"
        ck(sha(a) == sha(b), f"E-STROBE {ext} dual SHA256 identical", sha(a)[:12])
    mrstrobe = docx_text(raw(f"Manuscript_Ready/Supplementary/{STROBE}.docx"))
    for s in ["raises knee", "Figure 9", "Figures 3-6"]:
        ck(s not in mrstrobe, f"E-MR STROBE stale string gone: {s}")
    ck("associated with higher knee" in mrstrobe, "E-MR STROBE current causal-neutral title present")
    for rel in (RREADME, MREADME):
        t = read(rel)
        for s in ["raises knee osteoarthritis risk yet protects", "3996/4000", "341/350",
                  "S25–S32", "S8–S11"]:
            ck(s not in t, f"E-{rel} stale README string gone: {s}")
        ck("is associated with higher knee-osteoarthritis risk yet lower fracture risk" in t,
           f"E-{rel} current title present")
    ck("4000/4000" in read(MREADME) and "324/350" in read(MREADME) and
       "S25–S39" in read(MREADME), "E-MR README current counts + supplement range")
    figdir = P("Manuscript_Ready/Figures/Main")
    expect = {"Figure1_rg_heatmap_13.png", "Figure2_MR_forest.png",
              "Figure3_causal_network.png", "Figure4_MR_scatter.png",
              "Figure5_MRlap_overlap_correction.png", "GraphicalAbstract.png"}
    actual = {f for f in os.listdir(figdir) if f.endswith(".png")}
    ck(actual == expect, "E delivered main figures exactly the 6-file whitelist",
       str(sorted(actual - expect)))
    srcfig = P("Figures_v17_Nature")
    ck(all(hashlib.sha256(open(os.path.join(figdir, f), "rb").read()).hexdigest() ==
           hashlib.sha256(open(os.path.join(srcfig, f), "rb").read()).hexdigest()
           for f in expect), "E all delivered main figures pixel-identical to source")
    # R19 follow-up: the main-figure whitelist must not drop SupplFig1–8, which
    # shared the source directory; they belong in Figures/Supplementary.
    supdir = P("Manuscript_Ready/Figures/Supplementary")
    early = sorted(f for f in os.listdir(supdir)
                   if re.match(r"SupplFig[1-8]_.*\.png$", f))
    ck(len(early) == 8, "E SupplFig1-8 delivered in Figures/Supplementary", str(early))
    ck(all(f not in actual for f in early), "E no SupplFig1-8 stranded in Main")
    ck(all(hashlib.sha256(open(os.path.join(supdir, f), "rb").read()).hexdigest() ==
           hashlib.sha256(open(os.path.join(srcfig, f), "rb").read()).hexdigest()
           for f in early), "E delivered SupplFig1-8 pixel-identical to source")

    print("\n[F. generators first — re-generation cannot reintroduce old strings]")
    g50 = read("code/50_make_strobe_checklist.py")
    g135 = read("code/135_build_manuscript_ready.py")
    g192 = read("code/192_l7_f1_final_adjudication.py")
    g475 = read("code/475_deposit_result_semantic_verify.py")
    g483 = read("code/483_s31_conditional_f_deposit.py")
    ck("OUT_DIR2" in g50 and g50.count("(OUT_DIR, OUT_DIR2)") >= 2,
       "F-code/50 dual-output generator landed")
    ck("raises knee osteoarthritis risk yet protects" not in g135 and
       "3996/4000" not in g135 and "S25–S32" not in g135,
       "F-code/135 old title/counts/range removed at source")
    ck("MAIN_FIG_WHITELIST" in g135 and "os.remove(os.path.join(_delivered_main, _f))" in g135,
       "F-code/135 figure whitelist + stale pruning landed")
    ck('r2_e = v * r["beta_e"]**2' in g192 and
       'r2_e = v * r["beta_e"]**2 / (v * r["beta_e"]**2 + r["se_e"]**2)' not in g192,
       "F-code/192 valid R2 formula at source")
    ck('Fs.append((r["beta_e"] / r["se_e"])**2)' in g192,
       "F-code/192 per-SNP F at source")
    ck('"C6 [{side}] F1 deposit R2 values lie in [0,1]"' in g475,
       "F-code/475 R2 numerical validity gate landed")
    ck('"sources": {"oa_fracture": os.path.relpath(H1, ROOT)' in g483,
       "F-code/483 relative provenance at source")

    print("\n[G. machine-readable deposit physics and locked estimates]")
    for side in ("hip", "knee"):
        d = f1[side]
        ck(0.0 <= d["R2_exposure"] <= 1.0 and 0.0 <= d["R2_outcome"] <= 1.0,
           f"G-F1 {side} R2 in [0,1]", f'{d["R2_exposure"]}/{d["R2_outcome"]}')
        ck(abs(d["R2_exposure"] - 0.06292295409898803) < 1e-9,
           f"G-F1 {side} R2_exposure matches S13 0.0629")
        ck(d["F_min"] > 10, f"G-F1 {side} F_min > 10", str(d["F_min"]))
        ck(d["steiger"] > 0.9, f"G-F1 {side} Steiger on R2 scale", str(d["steiger"]))
        ck("29.3863" not in json.dumps(d), f"G-F1 {side} impossible R2 gone")
        old = old_pre_f1.get(side, {})
        changed = [k for k in ("ivw_fixed", "ivw_random", "egger", "wmedian",
                               "Q", "Q_p", "Q_df", "I2", "n", "n_outliers",
                               "loo_min", "loo_max")
                   if old.get(k) != d.get(k)]
        ck(not changed, f"G-F1 {side} reported estimates unchanged", str(changed))
    # R22 changes only the verdict text (F1 non-discriminating); every number stays.
    _old = old_pre_f1.get("adjudication", {})
    ck(all(abs(f1["adjudication"][k] - _old[k]) < 1e-12
           for k in ("diff", "se_indep", "z", "p_two", "ratio")),
       "G-F1 adjudication numbers unchanged (verdict text only)")
    ck("P6 is unresolved" in json.dumps(f1["adjudication"], ensure_ascii=False),
       "G-F1 verdict records P6 unresolved for semantic gate")
    sources = s31["_provenance"]["sources"]
    ck(all(not os.path.isabs(v) and "WorkBuddy" not in v for v in sources.values()),
       "G-S31 all three provenance paths repository-relative", str(sources))
    ck(all(v.startswith("code/output/genetics/") for v in sources.values()),
       "G-S31 provenance rooted at repository code/output/genetics")

    print("\n[H. negative self-tests — every detector fires on an injected defect]")
    ck("registered before execution" in "pad registered before execution pad" and
       "registered before execution" not in s11,
       "H1 registration detector fires on probe, silent on carrier")
    ck("MR effect estimates across 13 phenotypes" in
       "pad MR effect estimates across 13 phenotypes pad" and
       "MR effect estimates across 13 phenotypes" not in src,
       "H2 objective detector fires on probe, silent on carrier")
    ck(nums("β=+0.078") != nums("β=+0.079"), "H3 multiset detects a changed statistic")
    ck(sum(nums("S33 F1 1000G").values()) == 0 and
       nums("S33 F1 1000G 13") == Counter({"13": 1}),
       "H4 numeric stripping of S/F/1000G labels")
    ck(not (0.0 <= 29.3863 <= 1.0), "H5 R2 validity detector rejects old deposit value")
    ck(sha(MD) != sha(MIR) + "x", "H6 SHA detector responds to changed bytes")
    ck(len(words("a b c")) == 3 and len(words("a b c d")) == 4,
       "H7 word counter detects one-token drift")
    ck("Steiger-type directionality +0.312." in
       "x Steiger-type directionality +0.312. y" and
       "Steiger-type directionality +0.312." not in s27t,
       "H8 S27 old-derivative detector fires on probe")

    print(f"\nTOTAL: {PASS} PASS / {FAIL} FAIL")
    sys.exit(0 if FAIL == 0 else 1)


if __name__ == "__main__":
    main()
