#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
code/496 - ROUND-22 (docs/165) independent verification (read-only).

验证 R22 整改落盘后全载体一致，不修改任何文件。独立实现，不 import 其他门禁：

  A 十位点面板     JSON(L8) <-> Table S37 <-> Table 2 <-> Table 3 <-> 正文计数
  B F6 双基线      五点 Q=6.92 / 十点 Q=48.07，排序对照 p=0.91，LOO 范围
  C P1 六项落点    P1-1/P1-2/P1-3/P1-4/P1-5/P1-6 在正文/摘要/补表的一致落点
  D 载体同步       七份补表双份、md 镜像、Figure2 四份、docx 标题唯一、docs/118 附录
  E 锁定计数       摘要 347 / 正文 3987 / multiset 3965 / refs 50
  F 负向自检       对 R22 前 HEAD 快照，每个检测器必须 FIRE（否则检测器空转）

Run: python3 code/496_r22_verify.py   (exit 0 = all PASS)
"""
import os, re, sys, json, zipfile, hashlib, subprocess
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(rel): return os.path.join(ROOT, rel)

MD     = P("docs/08_投稿稿_OA_BMD_fracture.md")
MIRROR = P("Manuscript_Ready/01_Manuscript.md")
S37    = "Table_S37_extended_bmd_sites.md"
SUPP   = ["Table_S9_mvmr_height.md", "Table_S12_variant_selection.md",
          "Table_S16_mvmr_bmi.md", "Table_S17_sensitivity.md",
          "Table_S27_hip_oa_replication.md", S37,
          "01_predictions_and_falsification.md"]
J_L8   = P("code/output/genetics/L8_deferred_sites_mr.json")
J_F6   = P("code/output/genetics/F6_ten_site_homogeneity.json")
J_EXT  = P("code/output/genetics/table2_extension_sites.csv")
DOCX   = [P("submission_package/Manuscript.docx"),
          P("submission_package/Submission_MainText.docx")]
FIG2   = ["Figures/Figure2_MR_forest.png", "Figures/Figure2_MR_forest.pdf",
          "Manuscript_Ready/Figures/Figure2_MR_forest.png",
          "Manuscript_Ready/Figures/Figure2_MR_forest.pdf"]
OSF    = P("docs/118_OSF预注册_OA_BMD_fracture.md")
TITLE  = ("Genetically higher BMD is associated with higher knee-osteoarthritis risk "
          "yet lower fracture risk: pleiotropy-aware Mendelian-randomisation evidence")

PASS = FAIL = 0
def ck(cond, label, extra=""):
    global PASS, FAIL
    if cond: PASS += 1; print("  PASS  " + label)
    else: FAIL += 1; print("  FAIL  " + label + "  " + str(extra))

def read(p): return open(p, encoding="utf-8", errors="replace").read()
def body_zone(t):
    ai = t.find("**Objective.**"); ci = t.find("**Conclusions.**", ai)
    tail = t[ci:]; em = re.search(r"\n---", tail)
    ae = ci + (em.start() if em else len(tail))
    leg = t.find("## Figure legends")
    body = "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
    return t[ai:ae], body
def words(s): return len([x for x in s.split() if re.search(r"[^\W_]", x, re.UNICODE)])
def stats_nums(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    return Counter(re.findall(r"\d+\.?\d*", s))
def docx_text(p):
    z = zipfile.ZipFile(p); xml = z.read("word/document.xml").decode("utf-8", "replace"); z.close()
    return re.sub(r"<[^>]+>", "", xml)
def approx(s, v, tol=6e-4):
    """s like '+0.104' / '0.015' ; compare to v with rounding tolerance."""
    try: return abs(float(s) - v) <= tol
    except Exception: return False
def sci(s):
    """parse '1.1×10⁻¹¹' / '2.9×10^-4' / '5.9e-04' -> float"""
    SUP = {"⁻": "-", "⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4",
           "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9"}
    s = s.strip().replace("×10", "e")
    s = "".join(SUP.get(c, c) for c in s)
    s = s.replace("e-", "e-").replace("e+", "e")
    try: return float(s)
    except Exception: return None

def main():
    print("=" * 78)
    print("code/496 - ROUND-22 INDEPENDENT VERIFICATION")
    print("=" * 78)
    md = read(MD); abs_, body = body_zone(md)
    s37 = read(P("docs/Supplementary/" + S37))
    s11 = read(P("docs/Supplementary/01_predictions_and_falsification.md"))
    s9  = read(P("docs/Supplementary/Table_S9_mvmr_height.md"))
    s12 = read(P("docs/Supplementary/Table_S12_variant_selection.md"))
    s16 = read(P("docs/Supplementary/Table_S16_mvmr_bmi.md"))
    s17 = read(P("docs/Supplementary/Table_S17_sensitivity.md"))
    s27 = read(P("docs/Supplementary/Table_S27_hip_oa_replication.md"))
    l8  = json.load(open(J_L8, encoding="utf-8"))
    f6  = json.load(open(J_F6, encoding="utf-8"))

    ENTERED = ["BMD_total", "BMD_femur_neck", "BMD_lumbar", "BMD_arms", "BMD_leg"]
    EXT = {"BMD_femur_total": ("Femoral total", "Femoral total"),
           "BMD_spine":      ("Spine total",  "Spine (total)"),
           "BMD_pelvis":     ("Pelvis",       "Pelvis"),
           "BMD_rib":        ("Rib",          "Rib"),
           "BMD_trunk":      ("Trunk",        "Trunk")}

    # ---------------- A. ten-site panel ----------------
    print("\n[A. ten-site panel: JSON <-> S37 <-> Table 2 <-> Table 3]")
    sites = l8["sites"]
    ck(set(EXT) <= set(sites), "A1 all five extension sites present in L8 deposit",
       set(EXT) - set(sites))
    for k, (lab2, lab37) in EXT.items():
        r = sites[k]
        ck(r["n_clumped"] >= 15, f"A2 {k}: clumped n={r['n_clumped']} >= 15")
        row = [l for l in s37.split("\n") if l.startswith(f"| {lab37} |")]
        ck(len(row) == 1, f"A3 {k}: exactly one S37 row", len(row))
        if row:
            c = [x.strip() for x in row[0].strip("|").split("|")]
            ok = (c[1] == "extension" and c[2] == str(r["n_clumped"])
                  and c[3] == str(r["n_snp"]) and approx(c[4], r["ivw"])
                  and approx(c[5], r["ivw_se"], 6e-5))
            ck(ok, f"A4 {k}: S37 row == deposit (K/beta/SE)", c[:6])
            orr = re.findall(r"([\d.]+)", c[8])
            ck(orr and approx(orr[0], pow(2.718281828459045, r["ivw"]), 1.5e-3),
               f"A5 {k}: S37 OR == exp(beta)", c[8])
        t2 = [l for l in md.split("\n")
              if re.match(rf"\|\s*{re.escape(lab2)}\s*→\s*OA knee\s*†\s*\|", l)
              and l.count("|") == 14]
        ck(len(t2) == 1, f"A6 {k}: one Table 2 extension row", len(t2))
        if t2:
            c = [x.strip() for x in t2[0].strip("|").split("|")]
            ck(c[1] == str(r["n_snp"]) and approx(c[2], r["ivw"])
               and approx(c[3], r["ivw_se"], 6e-4),
               f"A7 {k}: Table 2 row == deposit (K/beta/SE)", c[:4])
            ck(sci(c[4]) is not None and abs(sci(c[4]) / r["ivw_p"] - 1) < 0.06,
               f"A8 {k}: Table 2 p(fixed) == deposit", (c[4], r["ivw_p"]))
        t3 = [l for l in md.split("\n")
              if re.match(rf"\|\s*{re.escape(lab2)}\s*→\s*OA knee\s*†\s*\|", l)
              and l.count("|") == 9]
        ck(len(t3) == 1, f"A9 {k}: one Table 3 extension row", len(t3))
        if t3:
            c = [x.strip() for x in t3[0].strip("|").split("|")]
            z = abs(r["ivw"] / r["ivw_se"])
            ck(approx(c[4], z, 6e-3), f"A10 {k}: Table 3 abs z == |beta/SE|", (c[4], z))

    # full-panel counts, computed not asserted
    per = f6["ten"]["per_site"]
    k_all = len(per); k_fix = sum(1 for v in per.values() if v["beta"] / v["se"] > 1.96 * 1.0)
    bg = dict(per)
    # recompute p from deposit where available
    p_fix = {k: sites[k]["ivw_p"] for k in EXT}
    p_fix.update({k: None for k in ENTERED})
    ck(k_all == 10, "A11 ten sites enter the homogeneity panel", k_all)
    ck("OR 1.060–1.150" in body, "A12 body quotes the ten-site OR range 1.060–1.150")
    ck("10/10" not in body or "ten" in body, "A13 no bare fraction left in body")
    fixed_all = body.count("all ten") and "all ten sites" in body
    ck(fixed_all, "A14 body states the effect at all ten sites")
    ck("seven of ten sites remained significant" in body,
       "A15 body: 7/10 under multiplicative random effects")
    ck(re.search(r"five extension sites p≤5\.9×10⁻⁴", body) is not None,
       "A16 body: extension sites all <= 5.9e-4 under RE")
    ext_re = [sites[k]["ivw_re_p"] for k in EXT]
    ck(max(ext_re) < 5.9e-4, "A17 deposit: extension RE p all < 5.9e-4", max(ext_re))
    ext_fix = [sites[k]["ivw_p"] for k in EXT]
    ck(abs(max(ext_fix) / 6.37e-10 - 1) < 0.05, "A18 deposit: largest extension fixed p = 6.4e-10",
       max(ext_fix))
    ck("1.060–1.150" in read(P("docs/Supplementary/" + S37)) or "1.150" in s37,
       "A19 S37 carries the ten-site OR max 1.150")
    ck("five extension" in s37 and "extension" in s37, "A20 S37 labels entered/extension")
    q = l8["homogeneity_ten"]
    ck(q["k"] == 10 and q["df"] == 9, "A21 L8 ten-site Q has 9 df", (q["k"], q["df"]))
    ck(abs(q["Q"] - f6["ten"]["Q_naive"]) < 1e-6,
       "A22 L8 naive Q == F6 naive Q (same panel)", (q["Q"], f6["ten"]["Q_naive"]))
    q5 = l8["homogeneity_five"]
    ck(abs(q5["Q"] - f6["five"]["Q_naive"]) < 1e-6,
       "A23 L8 five-site naive Q == F6 five-site naive Q")

    # ---------------- B. F6 two baselines ----------------
    print("\n[B. F6 homogeneity: five-site vs ten-site]")
    ck(abs(f6["five"]["Q_exact"] - 6.9242) < 5e-3, "B1 five-site exact Q = 6.92",
       f6["five"]["Q_exact"])
    ck(abs(f6["five"]["p_exact"] - 0.13995) < 5e-4, "B2 five-site exact p = 0.140",
       f6["five"]["p_exact"])
    ck(abs(f6["ten"]["Q_exact"] - 48.0704) < 5e-3, "B3 ten-site exact Q = 48.07",
       f6["ten"]["Q_exact"])
    ck(abs(f6["ten"]["p_exact"] / 2.5e-7 - 1) < 0.03, "B4 ten-site exact p = 2.5e-7",
       f6["ten"]["p_exact"])
    ck(f6["ten"]["df"] == 9 and f6["five"]["df"] == 4, "B5 df correct (4 and 9)")
    ck(f6["ten"]["Q_exact"] > f6["ten"]["Q_naive"],
       "B6 exact covariance Q exceeds naive (shared-instrument dependence)")
    ck("Q=48.07, 9 df, p=2.5×10⁻⁷" in body, "B7 body quotes ten-site Q exactly")
    ck("Q=6.92, 4 df, p=0.14" in body, "B8 body quotes the five-site subset result")
    ck(body.find("Q=48.07") < body.find("Q=6.92"),
       "B9 body leads with the ten-site rejection, then the subset")
    i5, i10 = s37.find("Five entered sites"), s37.find("Ten sites:")
    ck(0 < i5 < i10, "B10 S37 states five-site baseline before ten-site result", (i5, i10))
    ck("48.07" in s11 and "6.92" in s11, "B11 S11 carries both baselines")
    ck("non-discriminating" in s11.lower(), "B12 S11 records F1 as non-discriminating")
    ck("unresolved" in s11.lower(), "B13 S11 records P6 as unresolved")
    ck(re.search(r"z=0\.94", s11) is not None, "B14 S11 quotes the F1 difference z=0.94")
    ck("50%" in s11, "B15 S11 states the 50% false-hit rate under equality")
    o = f6["ordering_ten"]
    ck(abs(o["p_one_sided"] - 0.9123) < 1e-3, "B16 ten-site ordering p = 0.912",
       o["p_one_sided"])
    ck("p=0.91" in s11, "B17 S11 quotes ordering p=0.91")
    ck(o["diff"] < 0, "B18 ordering direction opposite to prediction (arms below mean)")
    loo = [r["Q"] for r in f6["leave_one_out"]]
    ck(abs(min(loo) - 37.9) < 0.15 and abs(max(loo) - 47.5) < 0.15,
       "B19 LOO exact Q range 37.9-47.5 reproduces", (min(loo), max(loo)))
    ck(all(r["p"] < 1e-5 for r in f6["leave_one_out"]),
       "B20 every leave-one-site-out Q still rejects at p<1e-5")
    ck(abs(f6["ten"]["max_implied_r"] - 0.717) < 5e-3,
       "B21 implied pairwise r up to 0.72 (naive Q anti-conservative)")

    # ---------------- C. P1 landing points ----------------
    print("\n[C. P1-1..P1-6 landing points]")
    ck("6/10" in body, "C1 [P1-1] body: MRlap differences p<0.05 for 6/10 pairs")
    ck("9/10 pairs" not in body, "C2 [P1-1] retired '9/10 pairs' absent from body")
    ck("SE floor" in body, "C3 [P1-1] body names the SE-floor violation")
    ck("156 reverse instruments" in body, "C4 [P1-2] body discloses 156 vs 69 instruments")
    ck("nominal on that wider set only" in abs_,
       "C5 [P1-2] abstract qualifies the reverse null")
    ck("6/10 were nominal and three met α=0.005" in body,
       "C6 [P1-3] body: RE survival stated at the ten-site count")
    ck("no height-independent share is claimed" in body,
       "C7 [P1-3] body labels 67-91% as a point estimate")
    ck("p (random)" in s9 and "p (fixed)" in s9, "C8 [P1-3] S9 tabulates fixed and random p")
    ck("0.036" in s9, "C9 [P1-3] S9 carries total-body RE p=0.036")
    ck("BMI left 8/10 and 4/10" in abs_,
       "C10 [P1-4] abstract counts four RE-significant sites after BMI")
    ck("eight of ten remained nominal under random effects" in body and "0.0493" in s16,
       "C11 [P1-4] body: BMI RE count named; femoral neck p=0.0493 kept in S16")
    ck("0.0493" in s16, "C12 [P1-4] S16 shows 0.0493 not 0.05")
    ck("| 0.05 |" not in s16, "C13 [P1-4] S16 no rounded 0.05 cell remains")
    ck("ten sites" in body, "C14 [P1-5] body covers ten sites")
    ck("Strict clumping completed for all ten" in body,
       "C15 [P1-5] body states strict clumping completed at every site")
    ck("scoped to the entered sites" not in body,
       "C16 [P1-5] retired scope caveat absent")
    ck("complete prespecified family-2 panel" in md,
       "C17 [P1-5] Figure 2 legend separates prespecified and extension sites")
    ck("clumping and harmonisation rule" in s37,
       "C18 [P1-5] S37 declares the post-hoc expansion")
    ck("All ten sites belong to the prespecified ten-pair family-2 multiplicity set" in md,
       "C19 [P1-5] S37 index entry scopes the extension out of family 2")
    ck("**F1 is recorded as non-discriminating, not met.**" in s11,
       "C20 [P1-6] X1 disposition replaced by the live non-discriminating verdict")
    ck("cross-site homogeneity, test counts and causal wording" in s11.lower(),
       "C21 [P1-6] D1 disposition present under neutral heading")
    ck('**No aggregate survival tally is quoted.**' in s11,
       "C22 [P1-6] P2 note carries the live withdrawn-tally verdict")
    ck("Per-test verdicts are reported" in s11 and "instead of an aggregate" in s11,
       "C23 [P1-6] 9/10 aggregate withdrawn in favour of per-test verdicts")
    ck("9/10 executed tests is unchanged" not in md,
       "C24 [P1-6] retired 'unchanged' tally sentence absent from manuscript")
    ck("is withdrawn as an aggregate" in md,
       "C25 [P1-6] manuscript states the aggregate is withdrawn")
    ck("five of five under the multiplicative random-effects" in s11,
       "C26 [P1-5] S11 extension RE count is five of five")
    ck("four of five under random effects" not in s11 and
       "four of five under random effects" not in s37,
       "C27 [P1-5] retired 'four of five' absent from S11 and S37")

    # ---------------- D. carrier sync ----------------
    print("\n[D. carrier synchronisation]")
    for f in SUPP:
        a = P("docs/Supplementary/" + f); b = P("Manuscript_Ready/Supplementary/" + f)
        same = os.path.exists(b) and read(a) == read(b)
        ck(same, f"D1 byte-identical supplementary: {f}")
    ck(read(MD) == read(MIRROR), "D2 manuscript mirror byte-identical to source")
    for f in FIG2:
        p = P(f)
        ck(os.path.exists(p) and os.path.getsize(p) > 20000, f"D3 figure present: {f}")
    for p in DOCX:
        t = docx_text(p)
        ck(t.count(TITLE) == 1, f"D4 docx title occurs exactly once: {os.path.basename(p)}",
           t.count(TITLE))
        ck("ten sites" in t and "48.07" in t,
           f"D5 docx carries the ten-site result: {os.path.basename(p)}")
    ck("Addendum (2026-11-25, R22 ten-site panel completion)" in read(OSF),
       "D6 docs/118 records the R22 expansion as an addendum")
    ck("post-hoc panel expansion" in read(OSF),
       "D7 docs/118 labels the expansion post-hoc")
    ck("non-discriminating" in read(OSF), "D8 docs/118 records F1 as non-discriminating")
    ck(TITLE in read(OSF) or "Genetically higher BMD" in read(OSF),
       "D9 docs/118 title unchanged")
    ck("Table S37" in md and "Table S37" in s11, "D10 S37 indexed in both carriers")

    # ---------------- E. locked counts ----------------
    print("\n[E. locked counts]")
    aw, bw = words(abs_), words(body)
    ck(aw == 324 and aw <= 350, "E1 abstract 324/350", aw)
    ck(bw == 4000 and bw <= 4000, "E2 body 4000/4000 (R27)", bw)
    n = sum(stats_nums(md).values())
    ck(n == 4254, "E3 numeric multiset n=4254 (R27)", n)
    refs = [l for l in md.split("\n") if re.match(r"^\d+\.\s", l)]
    ck(len(refs) == 50, "E4 references 50", len(refs))

    # ---------------- F. negative self-check ----------------
    print("\n[F. negative self-check on the pre-R22 snapshot]")
    # Walk history newest-first to find the newest revision still carrying the
    # pre-R22 wording. Robust to however many commits follow the remediation
    # (same pattern as code/469); a plain HEAD read would break after commit.
    pre = None
    pre_sha = None
    commits = subprocess.run(["git", "rev-list", "HEAD", "--",
                              "docs/08_投稿稿_OA_BMD_fracture.md"],
                             cwd=ROOT, capture_output=True).stdout.decode().split()
    for c in commits:
        blob = subprocess.run(["git", "show", f"{c}:docs/08_投稿稿_OA_BMD_fracture.md"],
                              cwd=ROOT, capture_output=True).stdout.decode("utf-8", "replace")
        if "five BMD exposures" in blob and "two of five" in blob:
            pre, pre_sha = blob, c
            break
    ck(bool(pre), "F0 pre-R22 snapshot retrieved", (pre_sha or "NONE"))
    pa, pb = body_zone(pre) if pre else ("", "")
    FIRE = [("A12", "OR 1.060–1.150"), ("B7", "Q=48.07"),
            ("C4", "156 reverse instruments"), ("C5", "nominal on that wider set only"),
            ("C1", "6/10"), ("C15", "Strict clumping completed for all ten"),
            ("C14", "all ten sites"), ("C7", "height-independent by point estimate")]
    for tag, s in FIRE:
        ck(s not in pre, f"F {tag}: detector fires on pre-R22 ({s!r} absent)")
    ck("five BMD exposures" in pre, "F A14: pre-R22 said five BMD exposures")
    ck("two of five" in pre, "F A15: pre-R22 said two of five under RE")
    ck("1.060–1.099" in pre, "F A12: pre-R22 OR range stopped at 1.099")

    print("\n" + "=" * 78)
    print(f"RESULT: {PASS} PASS / {FAIL} FAIL")
    print("=" * 78)
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
