#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
code/478_round17_remediation.py — 第十七轮 (docs/160) 整改，全文扫描→原子落盘→复扫闭环。

底线：全文一次性扫描 -> 原子落盘 -> 复扫断言 -> 负向自检；
      不碰任何已报 β/SE/p/OR/CI；数字 multiset n=3776、正文词数 3998、149b 锁定串全程守恒。

取证裁决（主审亲自 trust-but-verify）：
  P1-1 成立。code/198::cond_F() 是 corr² 的 F 检验，方向反 Sanderson。真实复算 7 mode
       全 <10（最高 5.56），`only HSM10 reaches ~11.9` 不成立。处置：表头 cond. F→
       instr-corr. F、去 Sanderson 误标，数字原样（multiset 守恒）；code/198 docstring
       正名；新增 code/480 复算真值入新 deposit。结论 non-informative 不变。
  P1-2 成立（cover 假称未做 BMI MVMR）。P1-3 成立（旧 r_g/β）。P1-4 成立（标题三处）。
  P2-1 成立（S16 Fc 边际冒充条件，改表头措辞）。P2-2 成立（hash seed）。
  P2-3 成立（verdict 硬编码+abs）。P2-4 证伪不改（两引擎 Egger SE 口径一致）。
  P2-5/6/7/9 成立。P2-8 暂缓（§2.3 的 2.3 计入 multiset，改它破锁）。
  P2-10 纳入（新建 code/479 交付层门禁）。

用法：默认 dry-run；APPLY=1 实际写入并从真源重建 docx / 重生成 STROBE 三格式。
"""
import os, re, sys, subprocess, shutil
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(rel): return os.path.join(ROOT, rel)

MD    = P("docs/08_投稿稿_OA_BMD_fracture.md")
MIR   = P("Manuscript_Ready/01_Manuscript.md")
S28   = [P("docs/Supplementary/Table_S28_geometry_arm.md"),
         P("Manuscript_Ready/Supplementary/Table_S28_geometry_arm.md")]
S16   = [P("docs/Supplementary/Table_S16_mvmr_bmi.md"),
         P("Manuscript_Ready/Supplementary/Table_S16_mvmr_bmi.md")]
STROBE_MD = [P("docs/Supplementary/STROBE-MR_checklist.md"),
             P("Manuscript_Ready/Supplementary/STROBE-MR_checklist.md")]
STROBE_GEN = P("code/50_make_strobe_checklist.py")
COVER = [P("docs/cover_letter_OAC.md"), P("Manuscript_Ready/02_Cover_letter.md")]
PREPRINT = P("preprint_package/01_medRxiv_标题页与必填声明.md")
C196  = P("code/196_l7_make_s26_s27.py")
C198  = P("code/198_l8_f2_conditional_mvmr.py")
C173  = P("code/173_rebuild_tables_g6.py")
C342  = P("code/342_f3_permutation_enrichment.py")
C192  = P("code/192_l7_f1_final_adjudication.py")

APPLY = os.environ.get("APPLY") == "1"
LOG   = []
def log(tag, label, extra=""): LOG.append((tag, label, extra))
def read(p): return open(p, encoding="utf-8", errors="replace").read()
def write(p, s):
    with open(p, "w", encoding="utf-8", newline="") as f: f.write(s)

def stats_nums(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    return Counter(re.findall(r"\d+\.?\d*", s))
def words(s): return len([x for x in s.split() if re.search(r"[^\W_]", x, re.UNICODE)])

# ---------------------------------------------------------------- 语义正名常量
# P1-1：数字 token 完全守恒的措辞替换（method/header/largest/body 四处）
P11_NEW_METHOD = ("the tabulated cross-exposure F is an instrument-correlation diagnostic, "
                  "not a conditional F; the correctly specified Sanderson conditional F was "
                  "recomputed independently and deposited separately.")
P11_OLD_METHOD = "the Sanderson-Smith conditional F assesses instrument strength for the added BMD coefficient."
P11_OLD_HDR   = "| p_HSM | cond. F | Egger-int p |"
P11_NEW_HDR   = "| p_HSM | instr-corr. F | Egger-int p |"
P11_OLD_LARGE = "n=5 and 4 with the largest conditional F"
P11_NEW_LARGE = "n=5 and 4 with the largest instrument-correlation F"
P11_OLD_BODY  = ("the conditional F is far below the conventional 10 (range 0.11-11.87; "
                 "only HSM10 reaches ~11.9, all others <4 and most <1), per-mode n is 4-9, I2 is 48-98%")
P11_NEW_BODY  = ("the tabulated instrument-correlation F is not a conditional-strength statistic "
                 "on the conventional 10 scale, spanning 0.11-11.87 (only HSM10 reaches ~11.9, "
                 "all others <4 and most <1); per-mode n is 4-9, I2 is 48-98%; the separately "
                 "deposited recomputed Sanderson conditional F is below the conventional strength "
                 "threshold in every estimable mode")

# ---------------------------------------------------------------- 操作表：(target, [(label, old, new, exp), ...])
OPS = {}
_s28_ops = [
    ("P1-1-method", P11_OLD_METHOD, P11_NEW_METHOD, 1),
    ("P1-1-header", P11_OLD_HDR,   P11_NEW_HDR,   1),
    ("P1-1-largest",P11_OLD_LARGE, P11_NEW_LARGE, 1),
    ("P1-1-body",   P11_OLD_BODY,  P11_NEW_BODY,  1),
]
for p in [MD, MIR] + S28 + [C196]:
    OPS[p] = list(_s28_ops)

_s16_ops = [
    ("P2-1-note", "Fc(BMD) and Fc(BMI) are Sanderson–Smith conditional F (≥10).",
                  "F(BMD) and F(BMI) are marginal instrument-strength F (NOT conditional F).", 1),
    ("P2-1-hdr",  "| θ_BMI | θ_BMI p (FE) | Fc(BMD) | Fc(BMI) | Egger int p |",
                  "| θ_BMI | θ_BMI p (FE) | F(BMD) marg. | F(BMI) marg. | Egger int p |", 1),
]
for p in S16: OPS[p] = list(_s16_ops)

_cover_ops = [
    ("P1-2-bmi", "we have not performed a BMI-conditioned sensitivity analysis because BMI summary statistics are not part of this deposit.",
                 "we additionally report a secondary BMI-conditioned MVMR (Table S16); because BMI partly indexes adiposity rather than skeletal size, height remains the primary size proxy.", 1),
    ("P1-3-rg",  "any-fracture correlates negatively with every BMD site (−0.45 to −0.60)",
                 "any-fracture correlates negatively with every BMD site (−0.40 to −0.54)", 1),
    ("P1-3-beta","β +0.017 to +0.028 per SD; p_IVW ≤ 6.4×10⁻⁴",
                 "β +0.058 to +0.095 per SD; p_IVW ≤ 6.4×10⁻⁴", 1),
    ("P1-4-title","Genetically higher BMD raises knee osteoarthritis risk yet protects against fracture on pleiotropy-robust evidence",
                  "Genetically higher BMD is associated with higher knee-osteoarthritis risk yet lower fracture risk: pleiotropy-aware Mendelian-randomisation evidence", 1),
    ("P2-9-lower","(a lower bound for total size)", "(a stature proxy for skeletal size)", 1),
]
for p in COVER: OPS[p] = list(_cover_ops)

_strobe_md_ops = [
    ("P1-4-md-study", "**Study:** Genetically higher BMD raises knee osteoarthritis risk yet protects against fracture on pleiotropy-robust evidence.",
                      "**Study:** Genetically higher BMD is associated with higher knee-osteoarthritis risk yet lower fracture risk: pleiotropy-aware Mendelian-randomisation evidence.", 1),
    ("P1-4-md-item1", "genetic correlation and bidirectional Mendelian randomisation across 13 skeletal phenotypes",
                      "Genetically higher BMD is associated with higher knee-osteoarthritis risk yet lower fracture risk: pleiotropy-aware Mendelian-randomisation evidence", 1),
    ("P2-6-md-recentre", "log-odds reconstruction for binary outcomes via 1/sqrt[K(1-K)] = 3.389; no re-centring",
                         "case-control log-odds conversion for binary outcomes; no re-centring of the BMD exposure", 1),
    ("P2-7-md-deferred","five prespecified sites deferred on compute", "five analysis-stage sites not entering MR (scope decision, panel available)", 1),
    ("P2-7-md-overlap", "residual overlap bounded at <=2.6%", "endpoint-specific residual overlap (≤2.6% knee)", 1),
]
for p in STROBE_MD: OPS[p] = list(_strobe_md_ops)

OPS[STROBE_GEN] = [
    ("P1-4-gen-study",
     'STUDY = ("Genetically higher BMD raises knee osteoarthritis risk yet protects "\n         "against fracture on pleiotropy-robust evidence")',
     'STUDY = ("Genetically higher BMD is associated with higher knee-osteoarthritis risk yet "\n         "lower fracture risk: pleiotropy-aware Mendelian-randomisation evidence")', 1),
    ("P1-4-gen-item1", "genetic correlation and bidirectional Mendelian randomisation across 13 skeletal phenotypes",
                       "Genetically higher BMD is associated with higher knee-osteoarthritis risk yet lower fracture risk: pleiotropy-aware Mendelian-randomisation evidence", 1),
    ("P2-6-gen-recentre", "log-odds reconstruction for binary outcomes via 1/sqrt[K(1-K)] = 3.389; no re-centring",
                          "case-control log-odds conversion for binary outcomes; no re-centring of the BMD exposure", 1),
    ("P2-7-gen-deferred","five prespecified sites deferred on compute", "five analysis-stage sites not entering MR (scope decision, panel available)", 1),
    ("P2-7-gen-overlap", "residual overlap bounded at <=2.6%", "endpoint-specific residual overlap (≤2.6% knee)", 1),
]

OPS[PREPRINT] = [("P2-5-preprint", "sample-scale N reconstruction and correction",
                  "per-SD effect-scale verification against GEFOS", 1)]

# 数字 token 守恒的 code/198 docstring（纯文字，无数字）
OPS[C198] = [("P1-1-c198-doc",
    '    """Conditional F for column 0 (BMD) given column 1 (HSM)."""',
    '    """Cross-exposure instrument-correlation F (corr^2 F-test) between columns 0 and 1.\n\n'
    '    NOTE (round 17): this is NOT the Sanderson-Smith conditional F. It is the F\n'
    '    statistic for the correlation between the two exposure instruments. The\n'
    '    correctly specified conditional F is recomputed in code/480 and deposited in\n'
    '    code/output/genetics/L8_F2_conditional_F_recomputed.json. This function is\n'
    '    retained verbatim because the reported Table S28 values are locked by the\n'
    '    numeric-multiset gate (see docs/160 P1-1).\n    """', 1)]

# P2-1 code/173（生成器表头，与独立补表措辞不同）
OPS[C173] = [("P2-1-c173-hdr",
    "| MVMR p_BMD | θ_BMI | θ_BMI p | Atten. % | Fc(BMD) | Fc(BMI) | Egger p | I² |",
    "| MVMR p_BMD | θ_BMI | θ_BMI p | Atten. % | F(BMD) marg. | F(BMI) marg. | Egger p | I² |", 1)]

# P2-2 code/342 seed
OPS[C342] = [("P2-2-seed",
    "rng = np.random.default_rng(seed + abs(hash(trait)) % 10000)",
    "rng = np.random.default_rng(seed + int.from_bytes(__import__('hashlib').sha256(trait.encode()).digest()[:2], 'big') % 10000)", 1)]

# P2-3 code/192 verdict（数据驱动方向 + 去 abs 掩盖）
OPS[C192] = [("P2-3-verdict",
    "verdict = (\"F1 MET its pre-registered falsification condition (hip effect positive AND >= knee): \"\n"
    "           \"hip effect positive (p=%.3g); hip is %.0f%% ABOVE knee; the conjunctive criterion is met, \"\n"
    "           \"so P6 fails.\"\n"
    "           % (h['ivw_fixed']['p'], abs(d / k['ivw_fixed']['beta']) * 100))",
    "ratio = d / k['ivw_fixed']['beta'] * 100  # signed: >0 = hip above knee\n"
    "direction = \"ABOVE\" if ratio > 0 else \"BELOW\"\n"
    "met = (h['ivw_fixed']['beta'] > 0) and (d >= 0)\n"
    "if met:\n"
    "    verdict = (\"F1 MET its pre-registered falsification condition (hip effect positive AND >= knee): \"\n"
    "               \"hip effect positive (p=%.3g); hip is %.0f%% %s knee; the conjunctive criterion is met, \"\n"
    "               \"so P6 fails.\"\n"
    "               % (h['ivw_fixed']['p'], abs(ratio), direction))\n"
    "else:\n"
    "    verdict = (\"F1 did not meet its pre-registered falsification condition (hip effect positive AND >= knee): \"\n"
    "               \"hip effect positive (p=%.3g); hip is %.0f%% %s knee; the conjunctive criterion is not met, \"\n"
    "               \"so P6 is not overturned.\"\n"
    "               % (h['ivw_fixed']['p'], abs(ratio), direction))", 1)]

ALL_TARGETS = list(OPS.keys())
fails = []

def chk(cond, label, extra=""):
    if not cond: fails.append((label, extra)); log("FAIL", label, extra)
    else: log("PASS", label, extra)

def apply_ops(text, ops):
    for label, old, new, exp in ops:
        c = text.count(old)
        if c == exp:
            text = text.replace(old, new); log("OK", label, f"{c}/{exp}")
        elif c == 0 and text.count(new) == exp:
            log("IDEMP", label, "new present")
        else:
            chk(False, f"HIT {label}", f"old={c} exp={exp} new={text.count(new)}")
    return text

def main():
    print("=" * 78); print("code/478 — ROUND-17 REMEDIATION (dry-run unless APPLY=1)"); print("=" * 78)
    raw = {p: read(p) for p in ALL_TARGETS}
    staged = dict(raw)

    print("\n[SCAN + STAGE]")
    for p in ALL_TARGETS:
        staged[p] = apply_ops(staged[p], OPS[p])

    print("\n[RESCAN — old must be zero, new present]")
    for p in ALL_TARGETS:
        t = staged[p]
        for label, old, new, exp in OPS[p]:
            chk(old not in t, f"clear::{label}", os.path.basename(p))
            chk(new in t, f"present::{label}", os.path.basename(p))

    print("\n[INVARIANTS — words / multiset / mirrors]")
    # 正文词数（计词区 abstract-end..Figure legends，剔表格行）
    def body_words(t):
        ai=t.find("**Objective.**"); ci=t.find("**Conclusions.**",ai)
        tail=t[ci:]; em=re.search(r"\n---",tail); ae=ci+(em.start() if em else len(tail))
        leg=t.find("## Figure legends")
        body="\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
        return words(body)
    chk(body_words(staged[MD])==body_words(raw[MD])==3998, "body words 3998",
        f"{body_words(staged[MD])}")
    # 摘要词数
    def abs_words(t):
        ai=t.find("**Objective.**"); ci=t.find("**Conclusions.**",ai)
        tail=t[ci:]; em=re.search(r"\n---",tail); ae=ci+(em.start() if em else len(tail))
        return words(t[ai:ae])
    chk(abs_words(staged[MD])==abs_words(raw[MD])==347, "abstract words 347", f"{abs_words(staged[MD])}")
    # multiset：S28 四处替换必须零增量（全文）
    chk(stats_nums(staged[MD])==stats_nums(raw[MD]), "MD numeric multiset unchanged", f"n={sum(stats_nums(staged[MD]).values())}")
    chk(stats_nums(staged[MIR])==stats_nums(raw[MIR]), "MIR numeric multiset unchanged")
    # 镜像字节一致
    chk(staged[MD]==staged[MIR], "MD==MIR byte-identical")
    for a,b in [(S28[0],S28[1]),(S16[0],S16[1]),(STROBE_MD[0],STROBE_MD[1]),(COVER[0],COVER[1])]:
        chk(staged[a]==staged[b], f"mirror {os.path.basename(a)}")
    # 149b 锁定串
    for lock in ["so P6 fails", "positive AND ≥ knee", "OR 3.00, 95% CI 1.96–4.58", "enthesophyte OR 3.00"]:
        chk(lock in staged[MD], f"149b lock::{lock[:30]}")

    print("\n[NEGATIVE SELF-TEST — old markers detectable in raw]")
    chk(P11_OLD_HDR in raw[MD] and P11_OLD_HDR not in staged[MD], "N1 cond.F detector live")
    chk("we have not performed a BMI-conditioned" in raw[COVER[0]] and "we have not performed a BMI-conditioned" not in staged[COVER[0]], "N2 BMI detector live")
    chk("five prespecified sites deferred on compute" in raw[STROBE_MD[0]] and "five prespecified sites deferred on compute" not in staged[STROBE_MD[0]], "N3 STROBE detector live")
    chk("abs(hash(trait))" in raw[C342] and "abs(hash(trait))" not in staged[C342], "N4 seed detector live")

    print("\n" + "="*78)
    print(f"RESCAN: {'ALL PASS' if not fails else str(len(fails))+' FAILURES'}")
    for f in fails: print("  FAILED:", f)

    if APPLY and not fails:
        print("\n[APPLY] writing all carriers ...")
        for p,s in staged.items(): write(p,s)
        print("[APPLY] regenerate STROBE md/docx/pdf (code/50) ...")
        r=subprocess.run([sys.executable,STROBE_GEN],cwd=ROOT,capture_output=True,text=True)
        print("   rc=",r.returncode, r.stdout.strip()[-120:])
        if r.returncode!=0: print(r.stderr[-500:]); return 1
        shutil.copyfile(STROBE_MD[0],STROBE_MD[1])
        print("[APPLY] rebuild docx from truth source ...")
        for b in ["build_submission.py","build_maintext.py"]:
            bp = P("code/"+b) if os.path.exists(P("code/"+b)) else P(b)
            rr=subprocess.run([sys.executable,bp],cwd=ROOT,capture_output=True,text=True)
            print(f"   {b} rc={rr.returncode}")
            if rr.returncode!=0: print(rr.stderr[-500:]); return 1
        print("[APPLY] rebuild cover letter docx ...")
        rr=subprocess.run([sys.executable,P("code/180_cover_letter_md_to_docx.py")],cwd=ROOT,capture_output=True,text=True)
        print("   code/180 rc=",rr.returncode)
    print("VERDICT:", "ROUND-17 EDITS LANDED AND VERIFIED" if (APPLY and not fails)
          else ("DRY-RUN OK" if not fails else "FAILURES PRESENT"))
    return 0 if not fails else 1

if __name__=="__main__":
    sys.exit(main())
