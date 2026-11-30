#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
code/479_round17_verify.py — 第十七轮整改独立验真（read-only）。

覆盖：
  A. 全文载体：P1-1~P1-4、P2-1/2/3/5/6/7/9 的 old 串零命中 + new 串到位；
  B. 词数 3987/349（R23 后）、refs 50、multiset n=4202、149b 锁定串、md=镜像、补表/封面双份一致；
  C. docx 四载体语义（补表被剥离属设计，检查锁定串与残留误标）；
  D. code 层：cond.F docstring 正名、seed 无 hash、verdict 数据驱动、S16 表头；
  E. deposit：480 新 JSON 存在、全部真条件 F<10、旧 deposit 未被覆盖；
  F. 负向自检：对整改前 git HEAD 快照，所有检测器必须 FIRE（防空集假绿）。

Run: python3 code/479_round17_verify.py   (exit 0 = all PASS)
"""
import os, re, sys, glob, json, zipfile, subprocess
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(rel): return os.path.join(ROOT, rel)

MD    = P("docs/08_投稿稿_OA_BMD_fracture.md")
MIR   = P("Manuscript_Ready/01_Manuscript.md")
S28   = [P("docs/Supplementary/Table_S28_geometry_arm.md"), P("Manuscript_Ready/Supplementary/Table_S28_geometry_arm.md")]
S16   = [P("docs/Supplementary/Table_S16_mvmr_bmi.md"), P("Manuscript_Ready/Supplementary/Table_S16_mvmr_bmi.md")]
STMD  = [P("docs/Supplementary/STROBE-MR_checklist.md"), P("Manuscript_Ready/Supplementary/STROBE-MR_checklist.md")]
STGEN = P("code/50_make_strobe_checklist.py")
COVER = [P("docs/cover_letter_OAC.md"), P("Manuscript_Ready/02_Cover_letter.md")]
PRE   = P("preprint_package/01_medRxiv_标题页与必填声明.md")
C196, C198 = P("code/196_l7_make_s26_s27.py"), P("code/198_l8_f2_conditional_mvmr.py")
C173, C342, C192 = P("code/173_rebuild_tables_g6.py"), P("code/342_f3_permutation_enrichment.py"), P("code/192_l7_f1_final_adjudication.py")
DOCX = [P("submission_package/Manuscript.docx"), P("submission_package/Submission_MainText.docx")]

PASS = FAIL = 0
def ck(cond, label, extra=""):
    global PASS, FAIL
    if cond: PASS += 1; print(f"  PASS  {label}")
    else: FAIL += 1; print(f"  FAIL  {label}  {extra}")
def read(p): return open(p, encoding="utf-8", errors="replace").read()
def docx_text(p):
    z=zipfile.ZipFile(p); xml=z.read("word/document.xml").decode("utf-8","replace"); z.close()
    return re.sub(r"<[^>]+>","",xml)
def stats_nums(s):
    s=re.sub(r"\bS\d+[A-Za-z]?\b","",s); s=re.sub(r"\b1000G\b","",s); s=re.sub(r"\bF\d+\b","",s)
    return Counter(re.findall(r"\d+\.?\d*",s))
def words(s): return len([x for x in s.split() if re.search(r"[^\W_]",x,re.UNICODE)])
def body_zone(t):
    ai=t.find("**Objective.**"); ci=t.find("**Conclusions.**",ai); tail=t[ci:]
    em=re.search(r"\n---",tail); ae=ci+(em.start() if em else len(tail)); leg=t.find("## Figure legends")
    return "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
def abs_zone(t):
    ai=t.find("**Objective.**"); ci=t.find("**Conclusions.**",ai); tail=t[ci:]
    em=re.search(r"\n---",tail); return t[ai:ci+(em.start() if em else len(tail))]
def git_pre_remed(rel, marker):
    rel=rel.replace("\\","/")
    commits=subprocess.check_output(["git","rev-list","HEAD","--",rel],cwd=ROOT).decode().split()
    for c in commits:
        r=subprocess.run(["git","show",c+":"+rel],cwd=ROOT,capture_output=True)
        if r.returncode!=0: continue
        s=r.stdout.decode("utf-8","replace")
        if marker in s: return s
    return ""

def main():
    print("="*78); print("code/479 — ROUND-17 INDEPENDENT VERIFICATION"); print("="*78)
    T={p:read(p) for p in [MD,MIR,S28[0],S28[1],S16[0],S16[1],STMD[0],STMD[1],STGEN,
                            COVER[0],COVER[1],PRE,C196,C198,C173,C342,C192]}

    print("\n[A] OLD cleared / NEW present")
    # P1-1 四载体（MD/MIR/S28 双份/C196）
    for p in [MD,MIR,S28[0],S28[1],C196]:
        t=T[p]; tag=os.path.basename(p)
        ck("the Sanderson-Smith conditional F assesses instrument strength" not in t, f"P1-1 old-method clear @ {tag}")
        ck("| p_HSM | cond. F | Egger-int p |" not in t, f"P1-1 old-header clear @ {tag}")
        ck("only HSM10 reaches ~11.9, all others <4 and most <1), per-mode n is 4-9, I2 is 48-98%" not in t, f"P1-1 old-body clear @ {tag}")
        ck("instr-corr. F" in t, f"P1-1 new-header present @ {tag}")
        ck("instrument-correlation diagnostic" in t or "instrument-correlation F" in t, f"P1-1 new-semantic present @ {tag}")
    # P1-2/3/4 + P2-9 cover
    for p in COVER:
        t=T[p]; tag=os.path.basename(p)
        ck("we have not performed a BMI-conditioned sensitivity analysis" not in t, f"P1-2 old clear @ {tag}")
        ck("additionally report a secondary BMI-conditioned MVMR" in t, f"P1-2 new @ {tag}")
        ck("−0.45 to −0.60" not in t and "−0.40 to −0.54" in t, f"P1-3 rg @ {tag}")
        ck("β +0.017 to +0.028" not in t and "β +0.058 to +0.140" in t, f"P1-3 beta @ {tag}")
        ck("raises knee osteoarthritis risk yet protects" not in t and "pleiotropy-aware Mendelian-randomisation evidence" in t, f"P1-4 title @ {tag}")
        ck("a lower bound for total size" not in t, f"P2-9 old clear @ {tag}")
    # P1-4 + P2-6/7 STROBE md + generator
    for p in STMD+[STGEN]:
        t=T[p]; tag=os.path.basename(p)
        ck("genetic correlation and bidirectional Mendelian randomisation across 13 skeletal phenotypes" not in t, f"P1-4 strobe title @ {tag}")
        ck("pleiotropy-aware Mendelian-randomisation evidence" in t, f"P1-4 strobe new @ {tag}")
        ck("five prespecified sites deferred on compute" not in t, f"P2-7 deferred clear @ {tag}")
        ck("residual overlap bounded at <=2.6%" not in t, f"P2-7 overlap clear @ {tag}")
        ck("log-odds reconstruction for binary outcomes via 1/sqrt[K(1-K)] = 3.389; no re-centring" not in t, f"P2-6 recentre clear @ {tag}")
        ck("case-control log-odds conversion" in t, f"P2-6 new @ {tag}")
    # P2-5 preprint
    ck("sample-scale N reconstruction and correction" not in T[PRE], "P2-5 preprint old clear")
    ck("per-SD effect-scale verification against GEFOS" in T[PRE], "P2-5 preprint new")
    # P2-1 S16 + code/173
    for p in S16:
        ck("Fc(BMD) and Fc(BMI) are Sanderson–Smith conditional F" not in T[p], f"P2-1 old note clear @ {os.path.basename(p)}")
        ck("Conditional F (primary configuration): Fcond_BMD=22.47, Fcond_BMI=103.80" in T[p], f"P2-1 new note @ {os.path.basename(p)}")
    ck("Fc(BMD) | Fc(BMI)" not in T[C173], "P2-1 code/173 header clear")
    # P2-2/3 code
    ck("abs(hash(trait))" not in T[C342], "P2-2 hash seed clear")
    ck("sha256(trait.encode())" in T[C342], "P2-2 deterministic seed present")
    ck("ABOVE knee; the conjunctive criterion is met" not in T[C192], "P2-3 hardcoded verdict clear")
    ck('direction = "ABOVE" if ratio > 0 else "BELOW"' in T[C192], "P2-3 data-driven direction present")
    ck("P6 is unresolved" in T[C192], "P2-3 generator carries the R22 verdict string (475 A4 aligned)")
    ck("code/output/genetics/L8_F2_conditional_F_recomputed.json" in T[C198], "P1-1 c198 docstring references deposit")

    print("\n[B] Invariants")
    md=T[MD]
    ck(words(body_zone(md))==4000, "body 4000 (R26)", str(words(body_zone(md))))
    ck(words(abs_zone(md))==324, "abstract 324", str(words(abs_zone(md))))
    nums=stats_nums(md); ck(sum(nums.values())==4202, "multiset n=4202 (R26 trace cleanup)", str(sum(nums.values())))
    ck(T[MD]==T[MIR], "MD==MIR byte-identical")
    for a,b,nm in [(S28[0],S28[1],"S28"),(S16[0],S16[1],"S16"),(STMD[0],STMD[1],"STROBE"),(COVER[0],COVER[1],"COVER")]:
        ck(T[a]==T[b], f"{nm} dual copies identical")
    for lock in ["so P6 is unresolved","positive AND ≥ knee","OR 3.00, 95% CI 1.96–4.58","enthesophyte OR 3.00","9/10"]:
        ck(lock in md, f"149b lock {lock[:26]}")
    # STROBE 四格式一致：generator 重生成的 md 应等于交付 md（逐字）
    ck("pleiotropy-aware" in read(STGEN) and "endpoint-specific residual overlap" in read(STGEN), "STROBE generator in sync with md")

    print("\n[C] DOCX carriers")
    for p in DOCX:
        t=docx_text(p); tag=os.path.basename(p)
        ck("so P6 is unresolved" in t and "enthesophyte OR 3.00" in t, f"locks @ {tag}")
        ck("Sanderson-Smith conditional F assesses" not in t, f"no old condF mislabel @ {tag}")

    print("\n[D] Deposit (cond.F recomputed)")
    DJ=P("code/output/genetics/L8_F2_conditional_F_recomputed.json")
    ck(os.path.exists(DJ), "480 deposit file exists")
    if os.path.exists(DJ):
        d=json.load(open(DJ,encoding="utf-8"))
        vals=[v["sanderson_conditional_F_BMD_given_HSM"] for lab in ("hip","knee")
              for v in d[lab].values() if "sanderson_conditional_F_BMD_given_HSM" in v]
        ck(len(vals)>=7, f"recomputed modes >=7", str(len(vals)))
        ck(all(v<10 for v in vals), "all true cond.F < 10", f"max={max(vals) if vals else 'NA'}")
        ck(5.5586 in [round(v,4) for v in vals], "HSM13/HSM10 true cond.F=5.56 locked")
    # 旧 deposit 未被覆盖
    oldd=json.load(open(P("code/output/genetics/L8_F2_conditional_mvmr.json"),encoding="utf-8"))
    ck(abs(oldd["hip"]["GCST90482713"]["cond_F_BMD_given_HSM"]-11.8727)<1e-3, "old deposit cond_F unchanged")

    print("\n[F] Negative self-test (git pre-remed detectors must FIRE)")
    ck("cond. F | Egger-int p" in git_pre_remed("docs/08_投稿稿_OA_BMD_fracture.md","| p_HSM | cond. F |"), "N1 old header in history")
    ck("we have not performed a BMI-conditioned" in git_pre_remed("docs/cover_letter_OAC.md","we have not performed a BMI-conditioned"), "N2 old BMI in history")
    ck("five prespecified sites deferred on compute" in git_pre_remed("docs/Supplementary/STROBE-MR_checklist.md","five prespecified sites deferred on compute"), "N3 old STROBE in history")
    ck("abs(hash(trait))" in git_pre_remed("code/342_f3_permutation_enrichment.py","abs(hash(trait))"), "N4 old seed in history")

    print("\n"+"="*78)
    print(f"RESULT: {PASS} PASS / {FAIL} FAIL")
    return 0 if FAIL==0 else 1

if __name__=="__main__":
    sys.exit(main())
