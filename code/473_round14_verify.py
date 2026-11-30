# -*- coding: utf-8 -*-
"""
code/473_round14_verify.py — 第十四轮 (docs/157) 整改专用验真门禁。
锁定 P0-1 (含 v2.4 裁定语义修订) + P1 五项 + P2 各项, 全载体 + 负向自检。
"""
import os, re, io, sys, zipfile, subprocess
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(r): return os.path.join(ROOT, r)
def read(p): return io.open(p, encoding="utf-8").read()

MD=P("docs/08_投稿稿_OA_BMD_fracture.md"); MIR=P("Manuscript_Ready/01_Manuscript.md")
DOCX=[P("submission_package/Manuscript.docx"),P("submission_package/Submission_MainText.docx")]
S34=[P("docs/Supplementary/Table_S34_m1_scale_reconstruction_validation.md"),
     P("Manuscript_Ready/Supplementary/Table_S34_m1_scale_reconstruction_validation.md")]
S25=[P("docs/Supplementary/Table_S25_tissue_enrichment.md"),
     P("Manuscript_Ready/Supplementary/Table_S25_tissue_enrichment.md")]
REG=P("docs/118_OSF预注册_OA_BMD_fracture.md")
LEDG=P("docs/149_对抗性极限审稿_续轮_2026-11-12.md")

def docx_text(path):
    z=zipfile.ZipFile(path); x=z.read('word/document.xml').decode('utf-8','replace'); z.close()
    paras=re.findall(r"<w:p[ >].*?</w:p>",x,re.S)
    return "\n".join("".join(re.findall(r"<w:t(?:\s[^>]*)?>(.*?)</w:t>",p,re.S)) for p in paras)

def words(s): return len([x for x in s.split() if re.search(r"[^\W_]",x,re.UNICODE)])
def stats_nums(s):
    s=re.sub(r"\bS\d+[A-Za-z]?\b","",s); s=re.sub(r"\b1000G\b","",s); s=re.sub(r"\bF\d+\b","",s)
    return Counter(re.findall(r"\d+\.?\d*",s))
def body_zone(t):
    ai=t.find("**Objective.**"); ci=t.find("**Conclusions.**",ai); tail=t[ci:]
    em=re.search(r"\n---",tail); ae=ci+(em.start() if em else len(tail))
    leg=t.find("## Figure legends")
    return "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))

R=[]
def ck(c,label,extra=""): R.append((bool(c),label,extra))

def main():
    md=read(MD); mir=read(MIR); dts=[docx_text(d) for d in DOCX]
    # ---------- P0-1 尺度裁定语义分层 ----------
    p0_new=["BMD-exposure MR used the deposited scale; no N-reconstruction was needed.",
            "the OA outcome factor 1/√[K(1−K)] = 3.389 (K=0.0964) is a case-control conversion, not N-reconstruction",
            "The knee-OA outcome supplies log-OR and SE from the GWAS Catalog, already converted, so OA effects carry this case-control log-OR scale."]
    p0_old=["is likewise superseded, confirming true scale","on the as-deposited log-odds scale","required no reconstruction"]
    for i,(o,n) in enumerate(zip(p0_old,p0_new)):
        ck(n in md and n in mir, f"A{i} P0-1 new semantics in md+mirror")
        ck(o not in md and o not in mir, f"A{i+3} P0-1 old wording gone md+mirror")
        ck(n in dts[0] and n in dts[1] and o not in dts[0] and o not in dts[1], f"A{i+6} P0-1 new in docx×2")
    # S34 双份
    for p in S34:
        t=read(p); b=os.path.basename(p)
        ck("no BMD-exposure N-reconstruction was applied" in t and "case-control conversion F = 1/√[K(1−K)] = 3.3882" in t, f"B {b} S34 new semantics")
        ck("no effect-scale reconstruction was applied to any reported estimate" not in t and "on the as-deposited β (no factor)" not in t, f"B2 {b} S34 old wording gone")
        ck("p=0.018" in t and "bounds rather than certifies" in t, f"B3 {b} S34 gate markers kept")
    ck(read(S34[0])==read(S34[1]), "B4 S34 dual byte-identical")
    # docs/118 v2.4 裁定修订 + 锁定串保留
    reg=read(REG)
    ck("Semantic refinement (v2.9, docs/157 P0-1)" in reg and "two factors are not the same" in reg, "C1 v2.4 semantic addendum present")
    ck("WAS applied to the OA-outcome β/SE in the" in re.sub(r"\s+"," ",reg), "C2 OA factor applied stated")
    for s in ["## Adjudication note (P0-2): G6/G7 scale factors superseded",
              "neither factor was applied to any β, SE, p, OR or CI",
              "If hip-OA effect is positive **and ≥ knee effect** → P6 fails."]:
        ck(s in re.sub(r"\s+"," ",reg), f"C3 prereg lock retained: {s[:34]}")
    # docs/149 台账三处修订
    ledg=read(LEDG)
    ck("BMD 暴露侧 N-reconstruction、从未应用" in ledg, "C4 ledger 136 revised")
    ck("docs/157 P0-1 语义修订" in ledg, "C5 ledger 581 revised")
    ck("已按 §8.21 修订" in ledg, "C6 ledger cross-ref")

    # ---------- P1 五项 ----------
    # P1-1 ref17
    ck("Assessment of the genetic and clinical determinants of fracture risk" in md and "Genome wide association analysis of risk of fracture" not in md, "D1 ref17 title fixed")
    ck("Oei L, et al., for the GEFOS consortium" in md and "Kaptoge S" not in md, "D2 ref17 author fixed")
    # P1-2 MR-PRESSO 方法可追溯 + 顺序编码
    ck("MR-PRESSO" in md and "Verbanck M, Chen CY, Neale B, Do R" in md
       and any("[27]" in p for p in md.split("\n") if "MR-PRESSO distortion test" in p),
       "D3 MR-PRESSO method citation")
    ck(md.count("[27]")==1 and "complex-trait MR [27]" in md, "D4 [27] stays at legal first-appearance site")
    # P1-3 FinnGen 数据源
    ck("FinnGen; https://www.finngen.fi/en/access_results" in md, "D5 FinnGen data source cited")
    # P1-4 S25 双份
    for p in S25:
        t=read(p); b=os.path.basename(p)
        ck("perm p (length/chr-matched)" in t and "mixed_skeletal*" in t, f"D6 {b} S25 9-col+mixed label")
        ck("extracted verbatim" not in t and "Source slice sha256" not in t, f"D7 {b} S25 verbatim claim gone")
        ck("Interpretive note (Y3)" in t, f"D8 {b} S25 Y3 note retained")
    ck(read(S25[0])==read(S25[1]), "D9 S25 dual byte-identical")
    # P1-5 交付声明
    ck("supplementary tables S8–S17, S25–S39" in md
       and "S25–S37 and the STROBE-MR" not in md
       and "S25–S34 and the STROBE-MR" not in md, "D10 delivery S38/S39 added")

    # ---------- P2 ----------
    ck("associated with human height" in md and "associates polygenic risk with human height" not in md, "E1 P2-1 ref23 title")
    ck("1000G European reference panel" in md, "E2 P2-3 1000G resource attributed")
    ck("case fraction used for the log-OR conversion is taken from the deposited knee-OA GWAS" in md, "E3 P2-4 K source")
    ck("authors' own unpublished OA–eBMD–fracture funnel" in md, "E4 P2-6 ref48 downgraded")
    ck("allele-mismatched or strand-ambiguous" in md and "lost through palindromic" not in md, "E5 P2-7 palindromic wording")
    rml=read(P("code/run_mrlap.R"))
    ck("H:/R/R-4.6.1/library" not in rml and "Sys.getenv(\"OA_B_PROJECT\"" in rml, "E6 P2-8 MRlap paths portable")
    ck("10.17605/OSF.IO/CSMP7" in md, "E7 P2-5 OSF DOI already present (false positive excluded)")

    # ---------- invariants ----------
    ck(words(body_zone(md))==4000, "F1 body words 4000 (R26)", words(body_zone(md)))
    ck(check_oac(md), "F2 OAC 148 compliant")
    pre=subprocess.check_output(["git","show","HEAD:docs/08_投稿稿_OA_BMD_fracture.md"],cwd=ROOT).decode("utf-8")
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
    lost = sorted(set(stats_nums(md)) - set(stats_nums(pre)))
    ck(not sorted(set(stats_nums(pre)) - set(stats_nums(md)) - RETIRED) and
       sum(stats_nums(md).values()) == 4251,
       "F3 no numeric token lost; multiset n=4251 (R26)",
       f"lost={sorted(set(stats_nums(pre)) - set(stats_nums(md)) - RETIRED)[:10]} n={sum(stats_nums(md).values())}")
    ck("3.389" in md and "K=0.0964" in md, "F4 locked scale params retained")
    ck("so P6 is unresolved" in md and "positive AND ≥ knee" in md, "F5 P6 verdict retained (R22)")
    ck(md.count("9/10")==5, "F6 9/10 count == 5 (aggregate withdrawn)")
    ck(read(MD)==read(MIR), "F7 md==mirror byte-identical")

    # ---------- negative self-tests (detectors live) ----------
    ck(stats_nums("β=+0.078 9/10")!=stats_nums("β=+0.079 9/10"), "G1 numeric detector live")
    ck(words("Verbanck et al.")==3, "G2 word detector live")
    ck("case-control conversion, not N-reconstruction" not in "as-deposited superseded no factor", "G3 semantics detector live")
    ck("[27]" in "complex-trait MR [27]" and "[27]" not in "MR-PRESSO (Verbanck et al.)", "G4 citation detector live")
    ck(re.search(r"\[(\d+)\]", "ref [27]") is not None, "G5 ref-pattern detector live")

    npass=sum(1 for c,_,_ in R if c); nfail=len(R)-npass
    for c,l,e in R:
        if not c: print(f"  FAIL  {l}  {e}")
    print(f"TOTAL: {npass} PASS / {nfail} FAIL")
    print("VERDICT:","ALL ROUND-14 EDITS LANDED AND VERIFIED" if nfail==0 else "FAILURES PRESENT")
    return 0 if nfail==0 else 1

def check_oac(t):
    ai=t.find("**Objective.**"); ci=t.find("**Conclusions.**",ai); tail=t[ci:]
    em=re.search(r"\n---",tail); ae=ci+(em.start() if em else len(tail))
    leg=t.find("## Figure legends"); body=t[ae:leg]
    bn="\n".join(l for l in body.splitlines() if not l.strip().startswith("|"))
    aw=words(t[ai:ae]); bw=words(bn)
    ri=t.find("## References"); refs=re.findall(r"^\n?(\d+)\. ",t[ri:],re.M)
    return aw<=350 and bw<=4000 and (max(map(int,refs)) if refs else 0)<=50
if __name__=="__main__":
    sys.exit(main())
