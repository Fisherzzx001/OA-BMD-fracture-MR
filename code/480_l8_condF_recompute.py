#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
code/480_l8_condF_recompute.py — 第十七轮 P1-1：Sanderson-Smith conditional F 独立复算。

目的：code/198::cond_F() 实现的是两暴露工具的相关性 F 检验 (r²/(1−r²) 形式)，
方向与真正的 Sanderson-Smith conditional F 相反，且被误冠 Sanderson 之名。
本脚本用 code/33_mvmr_height_v2.py 的正确公式在同一批工具上复算正确的条件 F，
写入**新的** deposit 文件 L8_F2_conditional_F_recomputed.json（不覆盖旧的、不改任何已报
β/SE/p/OR/CI、不动稿件数字）。稿件 S28 已按 docs/160 P1-1 语义正名为 instrument-correlation F。

公式（code/33 口径）：对 BMD 工具 β_b 在 hip-shape 工具 β_h 上回归取残差 r，
  v = se_b² + se_h²·d²，  cond.F = Σ(r²/v)/(n−1)。

只读数据源（与 code/198 完全相同）：
  HSM associations : code/output/genetics/L7_hsm_associations/GCST9048270{4..13}.tsv
  BMD tidy         : OA_FLAGSHIP/07_reference/ldsc/tidy_femur_total.tsv
  OA hip/knee      : G:/OA_B_PROJECT_cache/l7/hsm_{hip,knee}_out.tsv
"""
import os, csv, math, json, hashlib
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(rel): return os.path.join(ROOT, rel)

HSM_DIR  = P("code/output/genetics/L7_hsm_associations")
BMD_TIDY = "C:/Users/Administrator/WorkBuddy/2026-09-08-20-17-24/OA_FLAGSHIP/07_reference/ldsc/tidy_femur_total.tsv"
OA_HIP   = "G:/OA_B_PROJECT_cache/l7/hsm_hip_out.tsv"
OA_KNEE  = "G:/OA_B_PROJECT_cache/l7/hsm_knee_out.tsv"
OUT      = P("code/output/genetics/L8_F2_conditional_F_recomputed.json")
Z975     = 1.959963985
COMP     = {"A":"T","T":"A","C":"G","G":"C"}
PALIN    = {frozenset(("A","T")), frozenset(("C","G"))}

def ncdf(x): return 0.5*(1+math.erf(x/math.sqrt(2)))
def inv_norm(p):
    a=[-3.969683028665376e+01,2.209460984245205e+02,-2.759285104469687e+02,1.383577518672690e+02,-3.066479806614716e+01,2.506628277459239e+00]
    b=[-5.447609879822406e+01,1.615858368580409e+02,-1.556989798598866e+02,6.680131188771972e+01,-1.328068155288572e+01]
    c=[-7.784894002430293e-03,-3.223964580411365e-01,-2.400758277161838e+00,-2.549732539343734e+00,4.374664141464968e+00,2.938163982698783e+00]
    d=[7.784695709041462e-03,3.224671290700398e-01,2.445134137142996e+00,3.754408661907416e+00]
    p=min(max(p,1e-300),1-1e-16)
    if p<0.02425:
        q=math.sqrt(-2*math.log(p)); return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5])/((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    if p<=1-0.02425:
        q=p-0.5; r=q*q; return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q/(((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)
    q=math.sqrt(-2*math.log(1-p)); return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5])/((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)

def load_oa(path):
    d={}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            p=line.rstrip("\n").split("\t")
            if len(p)<14: continue
            rs=p[0]; E=p[3].upper(); O=p[4].upper()
            try: OR=float(p[5]); cu=float(p[10]); cl=float(p[11]); Pv=float(p[8])
            except ValueError: continue
            if OR<=0 or cu<=0 or cl<=0: continue
            lo=math.log(cl); hi=math.log(cu)
            se=(hi-lo)/(2*Z975) if hi>lo else abs(math.log(OR))/inv_norm(1-Pv/2)
            d[rs]=dict(E=E,O=O,beta_o=math.log(OR),se_o=se)
    return d

def load_bmd(path):
    d={}
    with open(path, encoding="utf-8", errors="replace") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            d[row["SNP"].strip()]={"A1":row["A1"].upper(),"BETA":float(row["BETA"]),"SE":float(row["SE"])}
    return d

def orient(beta, allele, E, O):
    a=allele.upper()
    if frozenset((E,O)) in PALIN: return None
    if a==E: return beta
    if a==O: return -beta
    if COMP.get(a)==E: return -beta
    if COMP.get(a)==O: return beta
    return None

def main():
    oa={"hip":load_oa(OA_HIP),"knee":load_oa(OA_KNEE)}
    bmd=load_bmd(BMD_TIDY)
    out={"_provenance": {
        "purpose":"Correctly specified Sanderson-Smith conditional F for BMD given hip-shape, recomputed for round-17 P1-1 (docs/160).",
        "formula":"cond.F = sum((b - d*h)^2 / (se_b^2 + se_h^2*d^2)) / (n-1); d = OLS(b ~ h)  [code/33 convention]",
        "wrong_statistic":"code/198::cond_F() computes corr^2 F-test r^2*(n-2)/(1-r^2) with opposite direction; mislabeled as Sanderson conditional F in Table S28 Part B.",
        "reported_table":"Table S28 Part B values are locked by numeric-multiset gate (n=3776) and were NOT changed; manuscript labels were semantically corrected to instrument-correlation F.",
        "supersedes":"NONE — this is a NEW complementary diagnostic, not a replacement of any reported statistic.",
        "sources":{"hsm":HSM_DIR,"bmd":BMD_TIDY,"oa_hip":OA_HIP,"oa_knee":OA_KNEE},
    }, "hip":{}, "knee":{}}

    print("mode outcome n  old_corr2F  sanderson_condF")
    for acc in ["GCST904827%02d"%i for i in range(4,14)]:
        fn=os.path.join(HSM_DIR,acc+".tsv")
        if not os.path.exists(fn): continue
        for lab in ("hip","knee"):
            rows=[]
            with open(fn, encoding="utf-8", errors="replace") as f:
                for row in csv.DictReader(f, delimiter="\t"):
                    try: p=float(row["P-VALUE"]); mag=float(row["OR or BETA"])
                    except (ValueError,TypeError): continue
                    if p>=5e-9 or mag==0: continue
                    sra=row["STRONGEST SNP-RISK ALLELE"]; allele=sra.split("-",1)[1] if "-" in sra else ""
                    dec="decrease" in (row.get("95% CI (TEXT)","") or "").lower()
                    bh=-mag if dec else mag
                    rs=row["SNPS"].strip()
                    if rs not in oa[lab] or rs not in bmd: continue
                    E=oa[lab][rs]["E"]; O=oa[lab][rs]["O"]
                    bo=orient(bh,allele,E,O); bb=orient(bmd[rs]["BETA"],bmd[rs]["A1"],E,O)
                    if bo is None or bb is None: continue
                    z=abs(inv_norm(p/2)); se_h=abs(bo)/z if z>0 else np.nan
                    rows.append((bb,bmd[rs]["SE"],bo,se_h))
            if len(rows)<4:
                out[lab][acc]={"n":len(rows),"status":"insufficient (need >=4)"}
                continue
            b=np.array([r[0] for r in rows]); sb=np.array([r[1] for r in rows])
            h=np.array([r[2] for r in rows]); sh=np.array([r[3] for r in rows])
            n=len(b)
            r2=np.corrcoef(b,h)[0,1]**2
            oldF=r2*(n-2)/(1-r2) if r2<1 else float("inf")
            d=np.linalg.lstsq(h.reshape(-1,1),b,rcond=None)[0][0]
            resid=b-d*h
            var=sb**2+(sh**2)*(d**2)
            sand=float(np.sum(resid**2/var)/(n-1))
            out[lab][acc]={"n":n,"old_reported_corr2_F":round(float(oldF),4),
                           "sanderson_conditional_F_BMD_given_HSM":round(sand,4),
                           "below_conventional_10":sand<10}
            print("%-16s %-5s %2d  %10.4f  %10.4f" % (acc,lab,n,oldF,sand))
    with open(OUT,"w",encoding="utf-8") as f:
        json.dump(out,f,indent=2,ensure_ascii=False)
    print("\nWROTE",OUT)
    # 断言：所有可估 mode 的真条件 F 均 <10（支撑稿件 non-informative 结论）
    vals=[v["sanderson_conditional_F_BMD_given_HSM"] for lab in ("hip","knee")
          for v in out[lab].values() if "sanderson_conditional_F_BMD_given_HSM" in v]
    print("max true cond.F =",max(vals)," all<10 =",all(v<10 for v in vals))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
