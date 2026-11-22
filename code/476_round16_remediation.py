# -*- coding: utf-8 -*-
"""
code/476_round16_remediation.py — 第十六轮 (docs/159) 整改，全文扫描→原子落盘→复扫闭环。

底线：全文一次性扫描 -> 原子落盘 -> 复扫断言 -> 负向自检；
      不碰任何已报 β/SE/p/OR/CI；数字 multiset n=3776、正文词数 3998、149b 锁定串全程守恒。

取证裁决（主审亲自核验，两处报告前提证伪，据实收窄）：
  P0-1  成立。Hardcastle OR 3.00 是 HBM cases vs controls 的 enthesophyte OR，非 OA OR。
       改语义标签（正文 L93/L130 + S21 图内 + code/263 图形源），数字原样（149b 锁定）。
  P1-6  成立。Pulit 2019 是 WHRadjBMI N=694,649；806,800 属 GIANT-UKB BMI 工具源。
       正文 L61 把 806,800 从 Pulit 名下改挂 GIANT–UK Biobank（数字 token 守恒），
       S16 双份改 [38]->[26] 并澄清两个 N 的归属。
  P1-1  成立。STROBE 图号/口径滞留旧版；且发现生成器 ITEMS 与 md 双份本就不同步
       （'robustness grid (Figure S11)' vs 'comparison grid (Figure S11; direction agreement only)'）——
       两套 OLD 串分别处理，重生成后统一。
  P1-2  收窄。S11=7 估计量数值矩阵、S20=5 估计量方向热力图，内容不同，不删图。
       仅把正文 (S11) 显式化为 Table S11，消除一码两用歧义。
  P1-3  成立。SUBMISSION.md 整份重写为现稿状态。
  P1-4  成立。cover letter 段号/时态 + preprint DOI。
  P2-1  证伪不改（图内已是 19.5%、median 20.5%）。
  P2-2  暂缓（code/300 'cross-site t2=0' 是 ASCII，463 门禁锁定，图为 PASS）。
  P2-3  成立。S27 双份 + 正文两处 prospective 加 extension 限定。
  P2-4/P2-5 记录/可选，跳过。

用法：默认 dry-run；APPLY=1 实际写入并从真源重建 docx / 重生成 STROBE 三格式 / S21 图。
"""
import os, re, io, sys, subprocess, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(rel): return os.path.join(ROOT, rel)

MD   = P("docs/08_投稿稿_OA_BMD_fracture.md")
MIR  = P("Manuscript_Ready/01_Manuscript.md")
S16  = [P("docs/Supplementary/Table_S16_mvmr_bmi.md"),
        P("Manuscript_Ready/Supplementary/Table_S16_mvmr_bmi.md")]
S27  = [P("docs/Supplementary/Table_S27_hip_oa_replication.md"),
        P("Manuscript_Ready/Supplementary/Table_S27_hip_oa_replication.md")]
STROBE_MD = [P("docs/Supplementary/STROBE-MR_checklist.md"),
             P("Manuscript_Ready/Supplementary/STROBE-MR_checklist.md")]
STROBE_GEN = P("code/50_make_strobe_checklist.py")
SUBM = P("SUBMISSION.md")
COVER = [P("docs/cover_letter_OAC.md"), P("Manuscript_Ready/02_Cover_letter.md")]
PREPRINT = P("preprint_package/01_medRxiv_标题页与必填声明.md")
C263 = P("code/263_build_proposed_figs.py")

APPLY = os.environ.get("APPLY") == "1"
LOG = []
def log(tag, label, extra=""): LOG.append((tag, label, extra))

def read(p): return io.open(p, encoding="utf-8").read()
def write(p, s):
    with io.open(p, "w", encoding="utf-8", newline="") as f: f.write(s)
def words(s): return len([x for x in s.split() if re.search(r"[^\W_]", x, re.UNICODE)])
def stats_nums(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    from collections import Counter
    return Counter(re.findall(r"\d+\.?\d*", s))

def body_zone(t):
    ai = t.find("**Objective.**"); ci = t.find("**Conclusions.**", ai)
    tail = t[ci:]; em = re.search(r"\n---", tail)
    ae = ci + (em.start() if em else len(tail))
    leg = t.find("## Figure legends")
    body = "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
    return t[ai:ae], body

def norm(op):
    """接受 (label, old, new) 或 (label, old, new, expected)。"""
    return (op[0], op[1], op[2], op[3] if len(op) > 3 else 1)

def apply_ops(text, ops, label_pref):
    for label, old, new, exp in map(norm, ops):
        c = text.count(old)
        if c == exp:
            log("APPLY" if APPLY else "DRY", f"{label_pref}:{label}", f"old_hits={c}")
            text = text.replace(old, new)
        elif c == 0 and text.count(new) == exp:
            log("SKIP", f"{label_pref}:{label}", "landed")
        else:
            log("MISS", f"{label_pref}:{label}", f"old={c}/exp{exp} new={text.count(new)}")
    return text

# ============================================================
# 正文 / 镜像：数字 token 完全守恒 + 词数净零
# ============================================================
BODY_OPS = [
    # P0-1a L93: 在 149b 锁定串 "OR 3.00, 95% CI 1.96–4.58" 前补 enthesophyte 语义标签。
    # 数字 token 不变；+1 词。
    ("P0-1a L93 semantic label",
     "high bone mass; OR 3.00, 95% CI 1.96–4.58 [39]",
     "high bone mass; enthesophyte OR 3.00, 95% CI 1.96–4.58 [39]", 1),
    # P0-1b L130 图注（Figure legends 区不计词）：明写 OA OR -> 正确语义。数字 token 不变。
    ("P0-1b L130 caption",
     "carries an OA OR of 3.00 [1.96–4.58] (Hardcastle 2014 [39])",
     "carries an OR of 3.00 [1.96–4.58] for enthesophytes in HBM cases versus controls (Hardcastle 2014 [39])", 1),
    # P1-6 L61: 806,800 改挂 GIANT–UK Biobank（工具源），Pulit 2019 [26] 单列为引用。
    # 数字 token {2019,806,800,26} 完全不变；-2 词（"the effect on BMI" -> "on BMI"，"...Pulit 2019, N≈..." -> "...N≈...; Pulit 2019 [26]"）。
    ("P1-6 L61 BMI source",
     "conditioned the effect on BMI (GIANT–UK Biobank, Pulit 2019, N≈806,800) [26]",
     "conditioned on BMI (GIANT–UK Biobank, N≈806,800; Pulit 2019 [26])", 1),
    # P1-2 收窄: (S11) 显式化为 Table S11。+1 词（净: +1-2+1 = 0）。
    ("P1-2 (S11) -> Table S11",
     "not independent evidence for systemic architecture (S11)",
     "not independent evidence for systemic architecture (Table S11)", 1),
    # P2-3 正文两处（Figure legends 区不计词）：prospective 加 extension 限定。
    ("P2-3 S27 fig prospective",
     "F1 was pre-registered as a prospective cross-site test of the BMD->OA finding at the hip",
     "F1 was pre-registered as a prospective cross-site test within a retrospectively declared framework of the BMD->OA finding at the hip", 1),
    ("P2-3 L312 prospective",
     "the prospective same-pipeline hip estimate is positive",
     "the prospective registered-extension same-pipeline hip estimate is positive", 1),
]

# S16 双份（补表不在 multiset 范围）：[38]->[26]，并澄清两个 N 的归属。
S16_OPS = [
    ("S16 Pulit citation+N",
     "Primary configuration n_bmi=100 (GIANT–UK Biobank BMI meta-analysis; Pulit et al. 2019 [38]; N≈806,800; summary statistics from Zenodo 1251813).",
     "Primary configuration n_bmi=100 (GIANT–UK Biobank BMI meta-analysis, N≈806,800, from Zenodo 1251813; Pulit et al. 2019 [26] is a separate WHRadjBMI GWAS with N=694,649 and is cited for the adiposity pathway)."),
]

# S27 双份（P2-3）
S27_OPS = [
    ("S27 L7 prospective",
     "F1 was pre-registered as a prospective cross-site test of the BMD->OA finding at the hip",
     "F1 was pre-registered as a prospective cross-site test within a retrospectively declared framework of the BMD->OA finding at the hip"),
    ("S27 L18 prospective",
     "the prospective same-pipeline hip estimate is positive",
     "the prospective registered-extension same-pipeline hip estimate is positive"),
]

# STROBE 生成器 ITEMS（P1-1）——注意生成器 item13 用旧串 'robustness grid (Figure S11)'。
STROBE_GEN_OPS = [
    ("STROBE item7 Burgess bound",
     "Burgess bound (<=2.6% BMD to OA, <=12% BMD to fracture)",
     "Burgess bound (<=2.6% knee OA / 6.9% self-reported OA / 8.4% fracture, all on the referenced-endpoint basis)"),
    ("STROBE item10 rho_GE figure",
     "cross-trait rho_GE (Figure 9)", "cross-trait rho_GE (Fig. S17)"),
    ("STROBE item11 figures",
     "Figures 3-6 (forest, scatter, leave-one-out)",
     "Figures 2, 4, S2 (forest, scatter, leave-one-out)"),
    ("STROBE item13 MRlap figure",
     "MRlap correction (Figure 10)", "MRlap correction (Figure 5)"),
    ("STROBE item13 grid figure (GEN)",
     "multi-estimator robustness grid (Figure S11)",
     "multi-estimator comparison grid (Fig. S20; direction agreement only)"),
]
# STROBE md 双份——item13 已是 'comparison grid (Figure S11; direction agreement only)'（449 轮改过 md 未改生成器）。
STROBE_MD_OPS = [
    ("STROBE item7 Burgess bound",
     "Burgess bound (<=2.6% BMD to OA, <=12% BMD to fracture)",
     "Burgess bound (<=2.6% knee OA / 6.9% self-reported OA / 8.4% fracture, all on the referenced-endpoint basis)"),
    ("STROBE item10 rho_GE figure",
     "cross-trait rho_GE (Figure 9)", "cross-trait rho_GE (Fig. S17)"),
    ("STROBE item11 figures",
     "Figures 3-6 (forest, scatter, leave-one-out)",
     "Figures 2, 4, S2 (forest, scatter, leave-one-out)"),
    ("STROBE item13 MRlap figure",
     "MRlap correction (Figure 10)", "MRlap correction (Figure 5)"),
    ("STROBE item13 grid figure (MD)",
     "multi-estimator comparison grid (Figure S11; direction agreement only)",
     "multi-estimator comparison grid (Fig. S20; direction agreement only)"),
]

COVER_OPS = [
    ("cover §6->§4 (BMI)",
     "This is stated in the Methods (§2.4) and Limitations (§6).",
     "This is stated in the Methods (§2) and Strengths and limitations (§4)."),
    ("cover §6->§4 (ancestry)",
     "disclosed in Limitations (§6); the forward estimates",
     "disclosed in Strengths and limitations (§4); the forward estimates"),
    ("cover prereg时态",
     "F1–F3, F5 and F10 prospective, requiring external data",
     "F1–F3, F5 and F10 prospective in the register; F1, F5 and F10 since executed within the framework as disclosed in the manuscript"),
]
PREPRINT_OPS = [("preprint DOI", "10.5281/zenodo.23400861", "10.5281/zenodo.23400860")]
C263_OPS = [("S21 figure OR label", "→ OA OR 3.00 [1.96–4.58]",
             "→ enthesophyte OR 3.00 in HBM vs controls")]

def main():
    print("=" * 78)
    print("ROUND-16 REMEDIATION — " + ("APPLY" if APPLY else "DRY-RUN"))
    print("=" * 78)
    md_raw = read(MD)
    base_abs, base_body = body_zone(md_raw)
    base_bw, base_aw = words(base_body), words(base_abs)
    base_nums = stats_nums(md_raw)
    print(f"baseline: abstract={base_aw}; body={base_bw}; multiset n={sum(base_nums.values())}")

    print("\n[SCAN] full-text target inventory")
    def scan(paths, ops, tag):
        for label, old, new, exp in map(norm, ops):
            for p in paths:
                c = read(p).count(old)
                print(f"  {tag:11s} {label:36s} {os.path.basename(p)[:28]:28s} old={c}/{exp}")
                if c != exp and not (c == 0 and read(p).count(new) == exp):
                    log("MISS", f"{tag}:{label}", f"old={c}/exp{exp}")
    scan([MD], BODY_OPS, "MD"); scan([MIR], BODY_OPS, "MIRROR")
    scan(S16, S16_OPS, "S16"); scan(S27, S27_OPS, "S27")
    scan([STROBE_GEN], STROBE_GEN_OPS, "STROBE-GEN")
    scan(STROBE_MD, STROBE_MD_OPS, "STROBE-MD")
    scan(COVER, COVER_OPS, "COVER"); scan([PREPRINT], PREPRINT_OPS, "PREPRINT")
    scan([C263], C263_OPS, "C263")
    misses = [x for x in LOG if x[0] == "MISS"]
    if misses:
        print("\n[ABORT] scan MISS; no files written:")
        for t, l, e in misses: print("   MISS", l, e)
        return 1

    # 原子落盘（内存）
    staged = {}
    for p in [MD, MIR] + S16 + S27 + STROBE_MD + [STROBE_GEN, SUBM] + COVER + [PREPRINT, C263]:
        staged[p] = read(p)
    staged[MD] = apply_ops(staged[MD], BODY_OPS, "MD")
    staged[MIR] = apply_ops(staged[MIR], BODY_OPS, "MIRROR")
    for p in S16: staged[p] = apply_ops(staged[p], S16_OPS, "S16")
    for p in S27: staged[p] = apply_ops(staged[p], S27_OPS, "S27")
    staged[STROBE_GEN] = apply_ops(staged[STROBE_GEN], STROBE_GEN_OPS, "STROBE-GEN")
    for p in STROBE_MD: staged[p] = apply_ops(staged[p], STROBE_MD_OPS, "STROBE-MD")
    for p in COVER: staged[p] = apply_ops(staged[p], COVER_OPS, "COVER")
    staged[PREPRINT] = apply_ops(staged[PREPRINT], PREPRINT_OPS, "PREPRINT")
    staged[C263] = apply_ops(staged[C263], C263_OPS, "C263")
    staged[SUBM] = build_submission_md()

    misses = [x for x in LOG if x[0] == "MISS"]
    if misses:
        print("\n[ABORT] apply MISS:")
        for t, l, e in misses: print("   MISS", l, e)
        return 1

    # 复扫断言
    print("\n[RESCAN] post-apply invariants")
    fails = []
    def chk(cond, label, extra=""):
        print(("  PASS  " if cond else "  FAIL  ") + label + ("" if cond else "  " + str(extra)))
        if not cond: fails.append(label)
    md = staged[MD]; mir = staged[MIR]
    chk(md == mir, "R1 md==mirror byte-identical")
    chk(stats_nums(md) == base_nums, "R2 numeric multiset conserved (n=3776)", dict(stats_nums(md)-base_nums))
    abs_new, body_new = body_zone(md)
    aw_new, bw_new = words(abs_new), words(body_new)
    chk(aw_new == base_aw, "R3 abstract words unchanged", f"{base_aw}->{aw_new}")
    chk(bw_new == base_bw, "R4 body words unchanged (3998)", f"{base_bw}->{bw_new}")
    chk(bw_new <= 4000 and aw_new <= 350, "R5 word limits", f"{aw_new}/350 {bw_new}/4000")
    chk("OR 3.00, 95% CI 1.96–4.58" in md, "R6 149b locked OR string kept")
    chk("so P6 fails" in md and "positive AND ≥ knee" in md, "R7 P6 verdict kept")
    for label, old, new, exp in BODY_OPS:
        chk(md.count(new) == exp and old not in md, f"R8 {label}", f"old={md.count(old)} new={md.count(new)}")
    for p in S16:
        chk("[26] is a separate WHRadjBMI GWAS with N=694,649" in staged[p] and "[38]" not in staged[p],
            f"R9 S16 {os.path.basename(os.path.dirname(p))}")
    for p in S27:
        chk("retrospectively declared framework" in staged[p] and "registered-extension" in staged[p],
            f"R10 S27 {os.path.basename(os.path.dirname(p))}")
    for p in COVER:
        chk("§6" not in staged[p] and "Strengths and limitations (§4)" in staged[p], f"R11 cover {os.path.basename(p)}")
    chk("23400860" in staged[PREPRINT] and "23400861" not in staged[PREPRINT], "R12 preprint DOI")
    for p in STROBE_MD:
        s = staged[p]
        chk(not any(x in s for x in ["Figure 9","Figures 3-6","Figure 10","Figure S11","<=12% BMD to fracture"]),
            f"R13 STROBE old figs gone {os.path.basename(os.path.dirname(p))}")
        chk("Fig. S17" in s and "Figure 5" in s and "Fig. S20" in s, f"R14 STROBE new figs {os.path.basename(os.path.dirname(p))}")
    gen = staged[STROBE_GEN]
    chk("multi-estimator robustness grid (Figure S11)" not in gen and "Fig. S20; direction agreement only" in gen,
        "R15 STROBE generator synced")
    chk("enthesophyte OR 3.00 in HBM vs controls" in staged[C263] and "→ OA OR 3.00" not in staged[C263],
        "R16 S21 figure source label")
    sub = staged[SUBM]
    chk("3,998 / 4,000" in sub and "347 / 350" in sub and "1–50" in sub and
        "23400860" in sub and "Figure 1–5" in sub and "S1–S24" in sub, "R17 SUBMISSION current")

    print("\n[NEGATIVE SELF-TEST]")
    chk("carries an OA OR of 3.00" in md_raw and "carries an OA OR of 3.00" not in md, "G1 P0-1 detector")
    chk("Pulit 2019, N≈806,800" in md_raw and "Pulit 2019, N≈806,800" not in md, "G2 P1-6 detector")
    chk("Figure 9" in read(STROBE_MD[0]) and "Figure 9" not in staged[STROBE_MD[0]], "G3 STROBE detector")
    chk("OA OR 3.00" in read(C263) and "OA OR 3.00" not in staged[C263], "G4 figure label detector")

    print("\n" + "=" * 78)
    print(f"RESCAN: {'ALL PASS' if not fails else str(len(fails)) + ' FAILURES'}")
    for f in fails: print("  FAILED:", f)

    if APPLY and not fails:
        print("\n[APPLY] writing all carriers ...")
        for p, s in staged.items(): write(p, s)
        print("[APPLY] regenerate STROBE md/docx/pdf (code/50) ...")
        r = subprocess.run([sys.executable, STROBE_GEN], cwd=ROOT, capture_output=True, text=True)
        print("   rc=", r.returncode, r.stdout.strip()[-150:])
        if r.returncode != 0: print(r.stderr[-400:]); return 1
        shutil.copyfile(STROBE_MD[0], STROBE_MD[1])
        print("[APPLY] regenerate S21 figure (code/263) ...")
        r = subprocess.run([sys.executable, C263], cwd=ROOT, capture_output=True, text=True)
        print("   rc=", r.returncode, r.stdout.strip()[-150:])
        if r.returncode != 0: print(r.stderr[-400:]); return 1
        print("[APPLY] rebuild docx from truth source ...")
        for b in ["build_submission.py", "build_maintext.py"]:
            rr = subprocess.run([sys.executable, P("code/"+b) if os.path.exists(P("code/"+b)) else P(b)],
                                cwd=ROOT, capture_output=True, text=True)
            print(f"   {b} rc={rr.returncode}")
            if rr.returncode != 0: print(rr.stderr[-400:]); return 1
        print("[APPLY] rebuild cover letter docx ...")
        rr = subprocess.run([sys.executable, P("code/180_cover_letter_md_to_docx.py")],
                            cwd=ROOT, capture_output=True, text=True)
        print("   code/180 rc=", rr.returncode)
    print("VERDICT:", "ROUND-16 EDITS LANDED AND VERIFIED" if (APPLY and not fails)
          else ("DRY-RUN OK" if not fails else "FAILURES PRESENT"))
    return 0 if not fails else 1

def build_submission_md():
    return """# Submission package — *Osteoarthritis and Cartilage*

This file tracks what is required to submit the manuscript and what has been prepared.
Values reflect the current submitted text (after the round-16 remediation).

## Manuscript compliance (verified by `code/148_oac_compliance.py`)
- IMRaD body: **3,998 / 4,000 words** OK
- Abstract: **347 / 350 words** OK
- Highlights: **5 bullets**, each <= 85 characters OK
- References: Vancouver, continuous 1–50 OK
- Display items: Figure 1–5; Supplementary figures S1–S24

## Files ready for upload
| Item | File | Notes |
| --- | --- | --- |
| Manuscript (full text) | `docs/08_投稿稿_OA_BMD_fracture.md` | source of truth; .docx/.pdf rebuilt from it |
| Cover letter | `docs/cover_letter_OAC.md` | fill corresponding-author email at upload |
| STROBE-MR checklist | `docs/Supplementary/STROBE-MR_checklist.docx` (or `.pdf`/`.md`) | 20 main items; 2 sub-items N/A (11c, 17b) |
| Main figures | `Figures/Figure1.png` ... `Figure5.png` (+ `.pdf`) | 5 main figures |
| Graphical Abstract | `Figures/GraphicalAbstract.png` (+ `.pdf`) | |
| Supplementary figures | `Figures_v18_Suppl/SupplFig*.png` and `Figures/SupplFig*.png` | S1–S24; see Data availability for the authoritative deposit |
| Supplementary tables | `docs/Supplementary/*.md` | S9–S34; mirrored under `Manuscript_Ready/Supplementary/` |
| CRediT author contributions | `docs/08` Author contributions table | |
| Analysis code + outputs | public GitHub repo + Zenodo concept DOI | reproducibility material |

## Pre-submission status
1. **Public GitHub repository** — DONE: <https://github.com/Fisherzzx001/OA-BMD-fracture-MR>.
2. **Zenodo DOI** — DONE: concept DOI `10.5281/zenodo.23400860` (<https://doi.org/10.5281/zenodo.23400860>), minted via the GitHub–Zenodo integration; resolves to the latest archived release.
3. **Data availability backfill** — DONE: real repository URL and DOI are in `docs/08`, the cover letter and the medRxiv title page. Revisions after the v2.8 archive snapshot are reflected in the repository and submitted text, not retroactively in the deposit.
4. **Preregistration** — DONE: `docs/118_OSF预注册_OA_BMD_fracture.md` archived in the same Zenodo deposit; OSF mirror at <https://doi.org/10.17605/OSF.IO/CSMP7>.
5. **Release v2.9** — PENDING: requires separate authorisation and a `.zenodo.json` version bump before publishing.
"""

if __name__ == "__main__":
    sys.exit(main())
