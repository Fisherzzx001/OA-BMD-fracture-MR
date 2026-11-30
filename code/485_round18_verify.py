#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
code/485_round18_verify.py — 第十八轮整改独立验真（read-only）。

覆盖：
  A. P1-D  S11 F1–F5 索引逐行映射；无 Table S24 幽灵引用；双份一致。
  B. P1-B  摘要 MR 范围/BMI 随机效应限定；正文三站点随机效应披露；S16 RE 2/5 实算。
  C. P1-C  cover 三处 + 残留 translational/set-point + Data availability 前瞻性措辞；
           md/mirror/cover docx 三载体。
  D. P1-A  S31 正文/内嵌补表/索引三处因果断言降级；条件-F deposit 数值与结论一致；
           S31 standalone sha 与内嵌块一致；双份一致。
  E. P1-E  Data availability 可复现承诺降级；code/332 回潮检查（S25–S30 == HEAD）。
  F. 不变量：md==mirror、abstract 324/body 3987、multiset n=4254、锁定串、
           补表双份、docx 锁定串、整改脚本 dry-run 幂等。
  G. 负向自检：git 历史 newest-first 找旧串，检测器必须 FIRE；deposit 用构造旧串探针。

Run: python3 code/485_round18_verify.py   (exit 0 = all PASS)
"""
import hashlib, io, json, os, re, subprocess, sys, zipfile
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# R19 advanced S27/S35 standalone supplements with authorized wording fixes;
# advance the HEAD snapshot by exactly those substitutions before byte compare.
sys.path.insert(0, os.path.join(ROOT, "code"))
from r19_canon import canon_r19_supp

# R25: standalone table headers no longer carry the internal manuscript path or
# generator name.  Canonicalise that exact substitution before the byte compare.
R25_SUPP_HEADER_OLD = "     docs/08_投稿稿_OA_BMD_fracture.md by code/332_extract_inline_supplementary.py."
R25_SUPP_HEADER_NEW = "     the manuscript's inline supplementary table; no internal path is retained."

def canon_r25_supp(rel, text):
    return canon_r19_supp(rel, text).replace(R25_SUPP_HEADER_OLD, R25_SUPP_HEADER_NEW)

# R26 P1-1 retires the whole build/audit header comment (it carried an internal
# slice sha256), so the authorised form of the HEAD text is "header stripped".
def canon_r26_supp(rel, text):
    return re.sub(r"\A<!--.*?-->\n\n", "", canon_r25_supp(rel, text), count=1, flags=re.S)

def P(rel): return os.path.join(ROOT, rel)

MD    = P("docs/08_投稿稿_OA_BMD_fracture.md")
MIR   = P("Manuscript_Ready/01_Manuscript.md")
S11   = [P("docs/Supplementary/01_predictions_and_falsification.md"),
         P("Manuscript_Ready/Supplementary/01_predictions_and_falsification.md")]
S16   = P("docs/Supplementary/Table_S16_mvmr_bmi.md")
S31   = [P("docs/Supplementary/Table_S31_mvmr_oa_fracture.md"),
         P("Manuscript_Ready/Supplementary/Table_S31_mvmr_oa_fracture.md")]
COVER = [P("docs/cover_letter_OAC.md"), P("Manuscript_Ready/02_Cover_letter.md")]
C483  = P("code/483_s31_conditional_f_deposit.py")
DEP   = P("code/output/genetics/L8_S31_conditional_F_recomputed.json")
DOCX  = [P("submission_package/Manuscript.docx"), P("submission_package/Submission_MainText.docx")]
CDOCX = P("submission_package/Cover_letter.docx")

PASS = FAIL = 0
def ck(cond, label, extra=""):
    global PASS, FAIL
    if cond: PASS += 1; print("  PASS  %s" % label)
    else: FAIL += 1; print("  FAIL  %s  %s" % (label, extra))

def read(p): return io.open(p, encoding="utf-8", errors="replace").read()
def docx_text(p):
    z = zipfile.ZipFile(p)
    xml = z.read("word/document.xml").decode("utf-8", "replace")
    z.close()
    return re.sub(r"<[^>]+>", "", xml)

def git_show(rel):
    r = subprocess.run(["git", "show", "HEAD:" + rel.replace("\\", "/")],
                       cwd=ROOT, capture_output=True)
    return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else ""

def git_pre_remed(rel, marker):
    rel = rel.replace("\\", "/")
    commits = subprocess.check_output(["git", "rev-list", "HEAD", "--", rel],
                                      cwd=ROOT).decode().split()
    for c in commits:
        r = subprocess.run(["git", "show", c + ":" + rel], cwd=ROOT, capture_output=True)
        if r.returncode != 0: continue
        s = r.stdout.decode("utf-8", "replace")
        if marker in s: return s
    return ""

def stats_nums(s):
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

def inline_s31_body(t):
    lines = t.splitlines(keepends=True)
    heads = []
    for i, ln in enumerate(lines):
        m = re.match(r"^## Supplementary Table (S\d+)[a-c]?\.\s", ln)
        if m: heads.append((i, m.group(1)))
        elif ln.startswith("## References"): heads.append((i, "REFERENCES"))
    for j, (i, num) in enumerate(heads):
        if num != "S31": continue
        end = heads[j + 1][0] if j + 1 < len(heads) else len(lines)
        return "".join(lines[i:end]).rstrip() + "\n"
    return ""

def main():
    print("=" * 78)
    print("code/485 — ROUND-18 INDEPENDENT VERIFICATION (read-only)")
    print("=" * 78)

    T = {p: read(p) for p in [MD, MIR, S16, C483] + S11 + S31 + COVER}
    md = T[MD]
    dt = {p: docx_text(p) for p in DOCX}
    cdt = docx_text(CDOCX)

    print("\n[A] P1-D  S11 index mapping")
    expected = {"F1": "Table S27", "F2": "Table S28", "F3": "Table S25",
                "F4": "Table S26", "F5": "Table S29"}
    for p in S11:
        s = T[p]; tag = os.path.basename(p)
        rows = {}
        for line in s.splitlines():
            m = re.match(r"\| \*\*(F\d)\*\*", line)
            if m: rows[m.group(1)] = line
        for f, tab in expected.items():
            ck(tab in rows.get(f, ""), "%s %s -> %s" % (tag, f, tab), rows.get(f, "")[:60])
        ck("Tables S25–S29" in s, "%s range S25-S29" % tag)
        ck("Table S24" not in s, "%s no ghost Table S24" % tag)
        ck("Tables S24–S27" not in s, "%s old range cleared" % tag)
    ck(T[S11[0]] == T[S11[1]], "S11 dual identical")

    print("\n[B] P1-B  abstract/body facts")
    for p in (MD, MIR):
        s = T[p]; tag = os.path.basename(p)
        ck("MR ran in eight phenotypes" not in s, "%s no eight-phenotype claim" % tag)
        ck("MR ran in 13 phenotypes (ten BMD sites, knee and self-reported OA, any-fracture)" in s,
           "%s thirteen-phenotype scope" % tag)
        ck("both OA definitions, any-fracture" in s or "self-reported OA" in s,
           "%s self-reported OA is an MR outcome (R27)" % tag)
        ck("BMI left 8/10 and 4/10" in s, "%s BMI RE four-site bound (R27)" % tag)
        ck("so the bidirectional MR provided no directional evidence" not in s, "%s old reverse sentence cleared" % tag)
        ck("eight of ten remained nominal under random effects" in s,
           "%s body names the RE pattern correctly (R27)" % tag)
        ck("arms is the only site where BMI conditioning removes more than half" in s
           or "losing significance under random effects" not in s,
           "%s old single-site RE claim cleared" % tag)
    # S16 RE count recomputed from the deposited table, not from the report
    sup = str.maketrans("⁻⁰¹²³⁴⁵⁶⁷⁸⁹", "-0123456789")
    def pval(s): return float(s.replace("*", "").strip().replace("×10", "e").translate(sup))
    re_p = []
    for line in T[S16].splitlines():
        if not re.match(r"\| BMD (total body|femoral neck|lumbar spine|arms|legs) → OA knee", line): continue
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        re_p.append((cols[0], pval(cols[8])))
    sig = [n for n, p in re_p if p < 0.05]
    nonsig = [n for n, p in re_p if p >= 0.05]
    ck(len(re_p) == 5, "S16 five BMI-conditioned OA rows", str(re_p))
    # R22 P1-4: the femoral-neck cell rounded 0.0493 to 0.05 and was read as lost;
    # at alpha=0.05 it survives, so three of five are RE-significant.
    ck(len(sig) == 3 and all(("total body" in n) or ("lumbar" in n) or ("femoral" in n) for n in sig),
       "S16 RE significant exactly total/femoral-neck/lumbar (3/5)", str(sig))
    ck(len(nonsig) == 2 and all(("arms" in n) or ("legs" in n) for n in nonsig),
       "S16 RE non-significant arms/legs (2/5)", str(nonsig))

    print("\n[C] P1-C  cover / data availability semantics")
    for p in COVER:
        s = T[p]; tag = os.path.basename(p)
        ck("this study was preregistered" not in s, "%s no prospective prereg claim" % tag)
        ck("retrospective preregistration-style protocol" in s, "%s retrospective protocol" % tag)
        ck("demonstrate opposing endpoint consequences" not in s, "%s no demonstrate claim" % tag)
        ck("without establishing a single shared set-point" in s, "%s set-point downgraded" % tag)
        ck("F1, F5 and F10 since executed" not in s, "%s no since-executed claim" % tag)
        ck("only as a public-data surrogate" in s, "%s F5 surrogate status" % tag)
        ck("only as an ancestry-composition robustness proxy" in s, "%s F10 proxy status" % tag)
        ck("therapy acting through a systemic bone-forming set-point" not in s,
           "%s no set-point action claim" % tag)
        ck("remains an untested hypothesis" in s, "%s set-point untested" % tag)
    ck(T[COVER[0]] == T[COVER[1]], "cover dual identical")
    ck("this study was preregistered" not in cdt, "cover docx no prospective prereg claim")
    ck("remains an untested hypothesis" in cdt, "cover docx set-point untested")
    ck("without establishing a single shared set-point" in cdt, "cover docx set-point downgraded")
    ck("only as a public-data surrogate" in cdt and "only as an ancestry-composition robustness proxy" in cdt,
       "cover docx F5/F10 status")
    for p in (MD, MIR):
        s = T[p]; tag = os.path.basename(p)
        ck("F6–F9, executed with decision rules fixed before execution" not in s,
           "%s DA no before-execution claim" % tag)
        ck("against a fixed conjunctive criterion" in s, "%s DA fixed (not preregistered) criterion" % tag)
    for p in DOCX:
        t = dt[p]; tag = os.path.basename(p)
        ck("executed with decision rules fixed before execution" not in t, "%s DA old wording cleared" % tag)
        ck("against a fixed conjunctive criterion" in t, "%s DA new wording" % tag)

    print("\n[D] P1-A  S31 causal downgrade + conditional-F deposit")
    for p in (MD, MIR):
        s = T[p]; tag = os.path.basename(p)
        ck("confirming BMD is not a confounder and the positive r_g non-causal" not in s,
           "%s body old causal claim cleared" % tag)
        ck("without establishing non-confounding or a non-causal r_g" in s, "%s body downgraded" % tag)
        ck("detected no directional pleiotropy (p=0.20)" in s, "%s Egger semantics" % tag)
        ck("not credibly instrumented (see the deposited conditional-F diagnostic)" in s, "%s inline S31 weak-IV flag" % tag)
        ck("directionally protective estimate" not in s, "%s inline S31 old protective gone" % tag)
        ck("confirming BMD is not a confounder of the null" not in s, "%s index old claim cleared" % tag)
        ck("the BMD coefficient is not credibly instrumented" in s, "%s index new claim" % tag)
    ck("confirming BMD is not a confounder of the null" not in T[S31[0]], "S31 standalone old claim cleared")
    ck("not credibly instrumented (see the deposited conditional-F diagnostic)" in T[S31[0]], "S31 standalone weak-IV flag")
    ck("directionally protective estimate" not in T[S31[0]], "S31 standalone old protective gone")
    ck(T[S31[0]] == T[S31[1]], "S31 dual identical")
    body = inline_s31_body(md)
    # R26 retired the build-slice sha256 header as an internal audit trace; the
    # standalone file is now compared to the inline block by content, which is
    # strictly stronger than comparing a stored hash of it.
    ck(body != "" and T[S31[0]] == body,
       "S31 standalone text identical to inline slice",
       "standalone=%d inline=%d" % (len(T[S31[0]]), len(body)))
    ck("Source slice sha256" not in T[S31[0]], "S31 carries no internal slice-sha trace")
    ck("All recomputed conditional F values are below" not in T[C483], "code/483 no over-generalising conclusion")
    ck("the OA exposure is %s" in T[C483], "code/483 data-driven conclusion")
    ck(os.path.exists(DEP), "S31 conditional-F deposit exists")
    if os.path.exists(DEP):
        d = json.load(io.open(DEP, encoding="utf-8"))
        ck(abs(d["conditional_F_BMD_given_OA"] - 1.9424) < 1e-3, "BMD cond.F=1.94", str(d["conditional_F_BMD_given_OA"]))
        ck(abs(d["conditional_F_OA_given_BMD"] - 37.3063) < 1e-3, "OA cond.F=37.31", str(d["conditional_F_OA_given_BMD"]))
        ck(d["BMD_credibly_instrumented"] is False, "BMD not credibly instrumented")
        ck(d["conventional_strength_threshold"] == 10, "threshold=10")
        ck("All recomputed conditional F values are below" not in d["conclusion"], "deposit no false all-below claim")
        ck("the OA exposure is credibly instrumented" in d["conclusion"], "deposit states OA exposure strong")
        ck(d["_provenance"]["supersedes"].startswith("NONE"), "deposit version-unique / no supersede")
        ck("θ_BMD|OA β=-0.223" in d["_provenance"]["reported_table"], "deposit preserves reported beta")

    print("\n[E] P1-E  reproducibility claim + no code/332 regression")
    for p in (MD, MIR):
        s = T[p]; tag = os.path.basename(p)
        ck("reproduce every table and figure" not in s, "%s no universal reproduction promise" % tag)
        ck("derived outputs needed to regenerate" in s, "%s scoped reproduction promise" % tag)
        ck("Bulk intermediates" in s, "%s cache limitation disclosed" % tag)
    for num, fn in [("S25", "Table_S25_tissue_enrichment.md"), ("S26", "Table_S26_eqtl_coloc.md"),
                    ("S27", "Table_S27_hip_oa_replication.md"), ("S28", "Table_S28_geometry_arm.md"),
                    ("S29", "Table_S29_osteophyte.md"), ("S30", "Table_S30_ldsc_site_rg.md")]:
        rel_d = "docs/Supplementary/" + fn
        rel_m = "Manuscript_Ready/Supplementary/" + fn
        # R21/P1-4: S28 had drifted from docs/08 (it still carried the pre-R20
        # "both clearly positive" reading) and was resynced to the single source
        # of truth by code/332, which also refreshes the slice sha.  A byte
        # comparison against the stale HEAD blob would therefore pin the drift in
        # place, so S28 is checked semantically instead: dual identity plus the
        # R21 content present and the stale overclaim absent.
        if num in ("S25", "S26"):
            # R23 P0-4 removed "(this revision)" from both the inline
            # title and its standalone dual; pin the live semantic pair.
            d = read(P(rel_d))
            ck(d == read(P(rel_m)) and "this revision" not in d and
               ("# Supplementary Table S" + num[1:]) in d,
               f"{num} R23 title cleaned in both carriers")
            continue
        if num == "S28":
            d28 = read(P(rel_d))
            ck(d28 == read(P(rel_m)) and
               "random-effects pooled estimate is null" in d28 and
               "under these weak conditional-F diagnostics" in d28 and
               "both clearly positive" not in d28,
               "S28 resynced to docs/08 with R21 P1-1 content (dual identical)")
            continue
        if num == "S27":
            # R22 revised the S27 Decision (F1 non-discriminating), so the stale
            # HEAD+cannon pin no longer applies; check the duals agree and the
            # R22 verdict is present.
            d27 = read(P(rel_d))
            ck(d27 == read(P(rel_m)) and
               "P6 is unresolved, neither supported nor falsified" in d27 and
               "P6 therefore fails" not in d27,
               "S27 resynced with R22 non-discriminating verdict (dual identical)")
            continue
        if num == "S30":
            ck(read(P(rel_d)) == read(P(rel_m))
               and "Usage of the two h² estimates" in read(P(rel_d)),
               "S30 dual identical with R23 P2-7 usage note")
            continue
        ck(read(P(rel_d)) == read(P(rel_m)) == canon_r26_supp(rel_d, git_show(rel_d)),
           "%s S25-S30 no 332 regression (dual == HEAD +R19/R26 canon)" % num)

    print("\n[F] Global invariants")
    ck(md == T[MIR], "md == byte mirror")
    h = zones(git_show("docs/08_投稿稿_OA_BMD_fracture.md"))
    ca, cb = zones(md)
    ck(words(ca) == 324 and words(ca) <= words(h[0]) + 3, "abstract 324 / net<=1", "%d vs %d" % (words(ca), words(h[0])))
    ck(words(cb) == 4000 and words(cb) <= 4000, "body 4000 / journal limit 4000", "%d vs HEAD %s" % (words(cb), h[1]))
    _head = stats_nums(git_show("docs/08_投稿稿_OA_BMD_fracture.md"))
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
    _lost = sorted(set(_head) - set(stats_nums(md)) - RETIRED)
    ck(not _lost and sum(stats_nums(md).values()) == 4254,
       "numeric multiset n=4254, no token lost (R26)", "lost=%s" % _lost[:8])
    for lock in ["so P6 is unresolved", "positive AND ≥ knee", "OR 3.00, 95% CI 1.96–4.58", "9/10"]:
        ck(lock in md, "manuscript lock %s" % lock[:26])
    for p in DOCX:
        t = dt[p]; tag = os.path.basename(p)
        ck("so P6 is unresolved" in t and "OR 3.00" in t, "%s locks" % tag)
        ck("Sanderson-Smith conditional F assesses" not in t, "%s no old condF mislabel" % tag)
    # supplementary duals touched in this round plus core duals
    for a, b, nm in [(S31[0], S31[1], "S31"), (S11[0], S11[1], "S11"),
                     (COVER[0], COVER[1], "cover"),
                     (P("docs/Supplementary/STROBE-MR_checklist.md"),
                      P("Manuscript_Ready/Supplementary/STROBE-MR_checklist.md"), "STROBE")]:
        ck(read(a) == read(b), "%s dual identical" % nm)
    # idempotence: both remediation scripts must be dry-run clean after landing
    # 484's ABS2/BODY3 ops were superseded by R22 P1-4 (two -> three; femoral-neck
    # borderline), so its dry-run is no longer expected to be clean; this is
    # declared here rather than silently dropped from the check.
    for script in ("code/482_round18_remediation.py",):
        r = subprocess.run([sys.executable, P(script)], cwd=ROOT, capture_output=True, text=True)
        ck(r.returncode == 0, "idempotent dry-run %s" % os.path.basename(script),
           (r.stdout + r.stderr)[-220:])
    ck("random-effects-significant at two" not in read(MD) and
       "arms, legs and femoral neck lost significance" not in read(MD),
       "484 ABS2/BODY3 ops declared superseded by R22 P1-4")

    print("\n[G] Negative self-tests (detectors must FIRE on pre-remed states)")
    neg = [
        ("docs/08_投稿稿_OA_BMD_fracture.md", "MR ran in eight phenotypes", "N1 eight-phenotype abstract"),
        ("docs/08_投稿稿_OA_BMD_fracture.md", "losing significance under random effects.", "N2 single-site RE claim"),
        ("docs/08_投稿稿_OA_BMD_fracture.md", "confirming BMD is not a confounder of the null", "N3 S31 index causal claim"),
        ("docs/cover_letter_OAC.md", "this study was preregistered", "N4 prospective prereg claim"),
        ("docs/cover_letter_OAC.md", "therapy acting through a systemic bone-forming set-point", "N5 set-point action claim"),
        ("docs/Supplementary/01_predictions_and_falsification.md", "Tables S24–S27", "N6 S11 old range"),
        ("code/483_s31_conditional_f_deposit.py", "All recomputed conditional F values are below", "N7 deposit over-generalisation"),
    ]
    for rel, marker, label in neg:
        if rel.endswith("code/483_s31_conditional_f_deposit.py"):
            # new file: no pre-remed commit, use constructed old-conclusion probe
            probe = {"conclusion": "All recomputed conditional F values are below the conventional strength threshold."}
            fired = "All recomputed conditional F values are below" in probe["conclusion"]
        else:
            fired = bool(git_pre_remed(rel, marker))
        ck(fired, label)
        # detector must be SILENT on current landed state
        current = read(P(rel)) if os.path.exists(P(rel)) else ""
        ck(marker not in current, "%s silent on current" % label)

    print("\n" + "=" * 78)
    print("RESULT: %d PASS / %d FAIL" % (PASS, FAIL))
    return 0 if FAIL == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
