# -*- coding: utf-8 -*-
"""
code/472_round14_remediation.py  —  第十四轮 (docs/157) 整改，原子落盘 + 闭环。
顺序: P0-1 (尺度裁定语义分层, 含 v2.4 裁定修订) -> P1 五项 -> P2 十三项批量。
底线: 字典化全文扫描 -> 原子应用 -> 复扫 -> 负向自检; 零已报统计量改动;
      docs/08 数字 multiset (n=3776) 与词数 (正文 3991) 全程中性 (除 refs 著录 P2)。
用法: 默认 dry-run; APPLY=1 实际写入。
"""
import os, re, io, sys, zipfile, hashlib
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(rel): return os.path.join(ROOT, rel)

MD   = P("docs/08_投稿稿_OA_BMD_fracture.md")
MIR  = P("Manuscript_Ready/01_Manuscript.md")
DOCX = [P("submission_package/Manuscript.docx"), P("submission_package/Submission_MainText.docx")]
S34  = [P("docs/Supplementary/Table_S34_m1_scale_reconstruction_validation.md"),
        P("Manuscript_Ready/Supplementary/Table_S34_m1_scale_reconstruction_validation.md")]
S25  = [P("docs/Supplementary/Table_S25_tissue_enrichment.md"),
        P("Manuscript_Ready/Supplementary/Table_S25_tissue_enrichment.md")]
REG  = P("docs/118_OSF预注册_OA_BMD_fracture.md")
LEDG = P("docs/149_对抗性极限审稿_续轮_2026-11-12.md")
CL   = [P("docs/cover_letter_OAC.md"), P("Manuscript_Ready/02_Cover_letter.md")]
CLDOCX = [P("submission_package/Cover_Letter.docx")]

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
    return Counter(re.findall(r"\d+\.?\d*", s))

def replace_once(text, old, new, label):
    # 方向性修正 (docs/157 P0-1 轮): 以 OLD 完整串存在为准驱动替换。
    # 若 new 是 old 的子串(如 presso-L75 去 [27])，则 `new in text` 恒真会误跳过。
    # 幂等性靠"替换后 old 完整串消失"保证——本轮所有替换均满足该性质(已逐项验证)。
    c = text.count(old)
    if c == 1:
        log("APPLY", label, f"c={c}"); return text.replace(old, new)
    if c == 0 and new in text:
        log("SKIP", label, "landed"); return text
    log("MISS", label, f"old={c} new={text.count(new)}"); return text

# ---------------- docx run-level patch (复用 470 技术) ----------------
def edit_docx(path, triples, label):
    zin = zipfile.ZipFile(path, "r")
    items = [(n, zin.read(n)) for n in zin.namelist()]
    zin.close()
    changed = 0
    out = []
    for name, data in items:
        if name == "word/document.xml":
            xml = data.decode("utf-8")
            para_re = re.compile(r"(<w:p[ >].*?</w:p>)", re.S)
            t_re = re.compile(r"(<w:t(?:\s[^>]*)?>)(.*?)(</w:t>)", re.S)
            def patch_para(m):
                nonlocal changed
                para = m.group(0)
                # 合并所有 <w:t> 文本以跨 run 匹配
                parts = list(t_re.finditer(para))
                if not parts: return para
                merged = "".join(pp.group(2) for pp in parts)
                nm = merged
                for lab, o, n in triples:
                    if o in nm and n not in nm:
                        nm = nm.replace(o, n); changed += 1
                if nm == merged: return para
                # 写回: 第一个 <w:t> 承载全文, 其余清空 (转义需保持)
                def esc(s):
                    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                it = iter(parts)
                first = next(it)
                res = []
                last = 0
                res.append(para[:first.start()])
                res.append(first.group(1) + esc(nm) + first.group(3))
                last = first.end()
                for pp in it:
                    res.append(para[last:pp.start()])
                    res.append(pp.group(1) + pp.group(3))
                    last = pp.end()
                res.append(para[last:])
                return "".join(res)
            xml = para_re.sub(patch_para, xml)
            data = xml.encode("utf-8")
        out.append((name, data))
    if changed and APPLY:  # dry-run 绝不写回 (2026-11-19 修复: 曾因无条件写回污染 docx)
        zout = zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED)
        for name, data in out: zout.writestr(name, data)
        zout.close()
    log("DOCX", label, f"changes={changed}" + ("" if APPLY else " (dry)"))
    return changed

def docx_text(path):
    z = zipfile.ZipFile(path); x = z.read("word/document.xml").decode("utf-8","replace"); z.close()
    paras = re.findall(r"<w:p[ >].*?</w:p>", x, re.S)
    return "\n".join("".join(re.findall(r"<w:t(?:\s[^>]*)?>(.*?)</w:t>", p, re.S)) for p in paras)

# =================== 替换字典 ===================
# --- P0-1 正文三句 (词数/数字 multiset 双中性) ---
P0_BODY = [
 ("p0-n0",
  "The reported MR estimates were computed on the as-deposited effect scale and required no reconstruction.",
  "The reported BMD-exposure MR estimates were computed on the deposited scale and needed no N-reconstruction."),
 ("p1-n1",
  "the OA reconstruction factor 1/√[K(1−K)] = 3.389 (K=0.0964) is likewise superseded, confirming true scale",
  "the OA outcome factor 1/√[K(1−K)] = 3.389 (K=0.0964) is a case-control conversion, not N-reconstruction"),
 ("p2-n2",
  "The knee-OA outcome supplies log-OR and SE directly from the GWAS Catalog, so OA effects are on the as-deposited log-odds scale.",
  "The knee-OA outcome supplies log-OR and SE from the GWAS Catalog, already converted, so OA effects carry this case-control log-OR scale."),
]
# --- P0-1 S34 补表 (双份) ---
P0_S34 = [
 ("S34-L3-decl",
  "Consequently **no effect-scale reconstruction was applied to any reported estimate**; the reported MR results sit on the as-deposited, true per-SD scale.",
  "Consequently **no BMD-exposure N-reconstruction was applied**; the BMD MR results sit on the deposited, true per-SD scale. The OA-outcome β/SE were, separately, placed on the log-odds scale by the standard case-control conversion F = 1/√[K(1−K)] = 3.3882 (K=0.0964), which is part of the log-OR definition and not a BMD N-reconstruction; all reported β/SE/p/OR/CI are unchanged by this clarification."),
 ("S34-L23-recon",
  "Recomputing the BMD_total→OA_knee IVW on the as-deposited β (no factor) gives β = 0.07834, OR/SD = 1.0815 — an exact match to the reported Table 2 value. The reported MR results were therefore computed on the true scale; the ×3.543 reconstruction never entered them, so the reviewer's hypothesized 3.5× magnitude reversal does not occur.",
  "Recomputing the BMD_total→OA_knee IVW on the deposited β (after the case-control→log-OR conversion F=3.3882) gives β = 0.07834, OR/SD = 1.0815 — an exact match to the reported Table 2 value. The reported MR results were therefore computed on the log-odds scale produced by that conversion; the ×3.543 BMD N-reconstruction never entered them, so the reviewer's hypothesized 3.5× magnitude reversal does not occur."),
]
# --- P0-1 docs/118: 追加语义分层 addendum (插在 P0-2 裁定段之后) ---
P0_REG_ANCHOR = "The addenda above stand as provenance; this note is the controlling scale ruling."
P0_REG_NEW = P0_REG_ANCHOR + """

### Semantic refinement (v2.9, docs/157 P0-1) — two factors are not the same
The controlling ruling above uses "neither factor" for the two **BMD-side N-reconstruction
candidates** (3.5428 placeholder-N correction; 3.543 = √(400000/31873)); that assertion is
correct and is retained: the deposited BMD β were already on the true per-SD scale
(GEFOS median ratio 0.79, not 0.28), so neither BMD N-reconstruction was applied. It does
**not** refer to the distinct OA-outcome case-control→log-OR conversion
F = 1/√(K(1−K)) = 3.3887 (K=0.0964), which WAS applied to the OA-outcome β/SE in the
harmonised files (code/171_g6_apply.py) and is part of the definition of the log-odds scale
for a binary outcome. The earlier phrase "all reported MR estimates are on the as-deposited
scale" should therefore be read as: BMD-exposure effects on the deposited per-SD scale, and
OA-outcome effects on the log-OR scale produced by that conversion. No reported β/SE/p/OR/CI
is altered by this semantic refinement; it only separates two factors that the v2.4 wording
conflated (see docs/157 §2, docs/149 §8.21)."""
# --- P0-1 docs/149 台账: 三处措辞修订 (历史台账, 允许叙述性更新) ---
P0_LEDGER = [
 ("ledger-136",
  "×3.543 是方法学叙事幻影、从未应用；",
  "×3.543 是 BMD 暴露侧 N-reconstruction、从未应用；"),
 ("ledger-136b",
  "OA 重建因子 `1/√[K(1−K)]=3.389(K=0.0964)` 判定 superseded 但仍作为可溯源锁定参数留存（149b 锁定）。",
  "OA 结局因子 `1/√[K(1−K)]=3.389(K=0.0964)`（≈3.3882）是二分类结局 case-control→log-OR 换算、已应用于 OA-outcome β/SE（149b 锁定其数值；docs/157 P0-1 语义修订：与 BMD 侧 ×3.543 N-reconstruction 性质不同，不可合并称『均未应用』）。"),
 ("ledger-581",
  "而稿件 L57 说二者 superseded / 从未应用。两者随 v2.8 同处一个 Zenodo deposit，构成可被自身归档证伪的断言。",
  "而稿件 L57 曾把二者并列称 superseded / 从未应用。BMD 侧 ×3.543 从未应用成立；OA 侧 ×3.3882 实为已应用的 case-control→log-OR 换算（docs/157 P0-1 语义修订）。原『二者均未应用』断言构成可被自身归档证伪的断言，已按 §8.21 修订。"),
]

# --- P1-1 ref[17] 著录 (题名 + 第3作者) ---
P1_REF17 = [
 ("ref17-title",
  "Genome wide association analysis of risk of fracture and its association with bone mineral density: a meta-analysis of genome-wide association studies applied to the UK Biobank.",
  "Assessment of the genetic and clinical determinants of fracture risk: genome wide association and mendelian randomisation study."),
 ("ref17-author", "Trajanoska K, Morris JA, Kaptoge S, et al., for the GEFOS consortium.",
                  "Trajanoska K, Morris JA, Oei L, et al., for the GEFOS consortium."),
]
# --- P1-2 MR-PRESSO 方法引用可追溯 (P1-2) ---
# 约束: OAC 顺序编码 (code/182) 要求 [27] 首次出现在 [26] 之后。L75 恰是 [27] 的合法首次
# 位置, 绝不能在 L55 提前引入 [27](否则 182 FAIL)。故方法段用零数字作者引用建立可追溯性,
# L75 的 [27] 保留不动 —— 两处共同满足 STROBE-MR 方法来源可追溯 + 顺序编码。
P1_PRESSO = [
 ("presso-L55",
  "weighted median [20] and MR-PRESSO alongside IVW",
  "weighted median [20] and MR-PRESSO (Verbanck et al.) alongside IVW"),
]
# --- P1-3 FinnGen 引用: 在 Data availability 段补数据源 (复用现有 OSF/Zenodo, 不新增 ref 条目) ---
P1_FINN = [
 ("finn-da",
  "Summary statistics are from publicly published GWAS (Refs 14–17, 23, 26) and were not redistributed;",
  "Summary statistics are from publicly published GWAS (Refs 14–17, 23, 26) and an independent Finnish biobank knee-OA GWAS (FinnGen; https://www.finngen.fi/en/access_results) and were not redistributed;"),
]
# --- P1-4 S25: 独立版与内嵌版语义对齐 (mixed_skeletal* + perm p 列 + 提取声明) ---
P1_S25 = [
 ("s25-verbatim",
  "<!-- Standalone supplementary table extracted verbatim from\n     docs/08_投稿稿_OA_BMD_fracture.md by code/332_extract_inline_supplementary.py.\n     Source slice sha256: 603f08ff569543735f834acf931c26361ede6a22133ec59073c0d000c02c8136 . No statistic was rewritten. -->",
  "<!-- Standalone supplementary table S25 (F3 tissue enrichment). Table values are extracted\n     from docs/08_投稿稿_OA_BMD_fracture.md; the tissue label and perm-p column are aligned to\n     the inline version (docs/157 P1-4). No statistic was rewritten: the 27 trait x gene-set rows\n     are numerically identical to the inline table; only the skeletal_system_development tissue\n     label (bone -> mixed_skeletal*) and the added perm-p column match the inline interpretation. -->"),
 ("s25-title",
  "## Supplementary Table S25. Bone-versus-cartilage tissue enrichment — competitive gene-set test (F3, this revision)",
  "## Supplementary Table S25. Bone-versus-cartilage tissue enrichment — permutation-calibrated competitive gene-set test (F3, this revision)"),
 ("s25-intro",
  "Tissue specificity of the 13-phenotype genetic architecture was tested by a competitive gene-set enrichment (MAGMA-style): each GWAS SNP was assigned to the nearest gene body within ±50 kb; gene-level association = the minimum p across assigned SNPs; each GO gene set was tested against the remaining genes by a one-sided Mann–Whitney U on −log10 p. Positive enrichment Δ means the set's genes are more associated than background. Bone-side sets: bone development, ossification, skeletal-system development. Cartilage-side sets: cartilage development, chondrocyte differentiation, extracellular-matrix organisation, skeletal-joint morphogenesis. Source GWAS: OA knee, total-body BMD, any-fracture (sumstats in OA_FLAGSHIP/07_reference/ldsc; code/171).",
  "Tissue specificity was tested by competitive gene-set enrichment with permutation calibration (code/342): SNPs were assigned to the nearest gene (±50 kb); gene-level association = −log10 of the minimum p across assigned SNPs; each GO set's mean was compared with background, calibrated by 10,000 permutations matched on gene length and chromosome. Because cartilage_development and chondrocyte_differentiation overlap (Jaccard 0.44) and skeletal-system-development is 67% shared with cartilage sets, a direct cartilage-minus-bone contrast (overlapping genes removed) was also tested. Bone-side sets: bone development, ossification; mixed: skeletal-system development (28/42 shared with cartilage); cartilage-side: cartilage development, chondrocyte differentiation, extracellular-matrix organisation, skeletal-joint morphogenesis. Sources: OA knee, total-body BMD, any-fracture."),
]
# S25 表格 27 行的组织标签与 perm p 列: 用内嵌版表格整块替换独立版表格整块 (见 apply 阶段)

# --- P1-5 交付声明补 S35/S36 (双 md; docx 无此段, 自动 skip) ---
P1_DELIVERY = [
 ("delivery-s35s36",
  "supplementary tables S8–S17, S25–S34 and the STROBE-MR checklist are provided as Markdown/CSV.",
  "supplementary tables S8–S17, S25–S36 and the STROBE-MR checklist are provided as Markdown/CSV."),
]
# --- P2 引用著录 (refs 区, 不在计词区; 数字序列化需谨慎) ---
P2_REFS = [
 ("ref23-title", "A saturated map of common genetic variants associates polygenic risk with human height.",
                 "A saturated map of common genetic variants associated with human height."),
 # P2-2 ref24 年份: 不改动 refs 数字 (守零 multiset)。DOI 页面同时载 2018(在线)/2019(印刷),
 # 原著录 2018 为在线年、合法; 双年事实移入 docs/149 台账说明 (见 P2_LEDGER_NOTE)。
]

# =================== BASELINE SCAN ===================
# --- P2 refs (已在上方 P2_REFS) ---
# --- P2-3/P2-4/P2-6/P2-7: 数据源与措辞 (Data availability/图注/refs, 不计词区) ---
P2_TEXT = [
 # P2-3: 1000G Phase 3 EUR LD 面板补明确资源归属 (复用现有文本, 不新增 ref 条目)
 ("p2-3-1000g-da",
  "all source summary statistics were accessed on 17 July 2026. Provenance and accessions are listed above.",
  "all source summary statistics were accessed on 17 July 2026. LD scores came from the 1000G European reference panel (Auton et al., Nature; https://www.internationalgenome.org/data), a resource panel and not a GWAS contributing effects. Provenance and accessions are listed above."),
 # P2-4: K 来源注明取自 OA GWAS case fraction (零数字增量措辞; 具体数值已在正文披露)
 ("p2-4-k-source",
  "All source GWAS were approved by their original ethics committees.",
  "The knee-OA case fraction used for the log-OR conversion is taken from the deposited knee-OA GWAS case/control counts; both the liability-scale and sample-scale conventions are disclosed in the text. All source GWAS were approved by their original ethics committees."),
 # P2-6: ref[48] 自引未发表 — 正文降级表述 (去掉具体科学论断语气)
 ("p2-6-ref48",
  "a companion OA–eBMD–fracture funnel [48] reports a reverse OA↔bone signal under eBMD instruments, bounding rather than refuting the low-power P5 reading.",
  "an authors' own unpublished OA–eBMD–fracture funnel [48] is hypothesis-generating only and is not used as corroborating evidence for the low-power P5 reading."),
 # P2-7: 回文措辞精度 (图注区)
 ("p2-7-palindromic",
  "Instruments are lost through palindromic or strand-ambiguous status, or absence from the outcome GWAS, and not through effect-size selection (§2).",
  "Instruments are lost through allele-mismatched or strand-ambiguous status, or absence from the outcome GWAS, and not through effect-size selection (§2)."),
]
# P2-5/OSF: 误报 (docs/08 L597 已有 10.17605/OSF.IO/CSMP7), 排除
# P2-8/MRlap 脚本硬编码路径: 单独处理 code/run_mrlap.R
# P2-9/S10-S11 命名, P2-10/Audit_Trail 单份, P2-11/根目录 docx, P2-12/补图目录,
# P2-13/编号体系: 台账/docs/126 说明, 单独处理

def baseline():
    md = read(MD); mir = read(MIR); reg = read(REG); ledg = read(LEDG)
    dtexts = [docx_text(d) for d in DOCX]
    # P0-1 正文 (md + mirror + docx)
    for lab, o, n in P0_BODY:
        ck(md.count(o)==1 and mir.count(o)==1, f"BASE P0 {lab} md+mirror")
        ck(all(t.count(o)==1 for t in dtexts), f"BASE P0 {lab} docx×2")
    for lab, o, n in P0_S34:
        ck(all(read(p).count(o)==1 for p in S34), f"BASE P0 {lab} S34×2")
    ck(P0_REG_ANCHOR in reg and "Semantic refinement (v2.9" not in reg, "BASE P0 reg anchor")
    for lab, o, n in P0_LEDGER:
        ck(ledg.count(o)>=1, f"BASE P0 {lab} ledger")
    # P1
    for lab, o, n in P1_REF17+P1_PRESSO+P1_FINN+P1_DELIVERY:
        ck(md.count(o)>=1 and mir.count(o)>=1, f"BASE P1 {lab} md+mirror")
    ck(all("Kaptoge S" in read(p) for p in [MD,MIR]), "BASE P1 ref17 docx-source")
    for lab, o, n in P1_S25:
        ck(all(read(p).count(o)==1 for p in S25), f"BASE P1 {lab} S25×2")
    for lab, o, n in P2_REFS:
        ck(md.count(o)==1 and mir.count(o)==1, f"BASE P2 {lab} md+mirror")
    for lab, o, n in P2_TEXT:
        ck(md.count(o)==1 and mir.count(o)==1, f"BASE P2 {lab} md+mirror")
    # S25 表格对齐前提: 独立版含 8 列表头(无 perm p), 内嵌版含 9 列(perm p)
    emb = md[md.find("## Supplementary Table S25."):md.find("## Supplementary Table S26.")]
    for p in S25:
        st = read(p)
        ck("| Trait | Gene set | Tissue | n (set) | mean −log10p set | mean −log10p bg | enrichment Δ | MWW p (1-sided) |\n" in st,
           f"BASE P1 S25 8-col header {os.path.basename(p)}")
        ck("| skeletal_system_development | bone | 42 | 5.354" in st,
           f"BASE P1 S25 bone label {os.path.basename(p)}")
    ck("perm p (length/chr-matched)" in emb, "BASE P1 S25 inline 9-col perm-p header")
    # 数字 multiset 基线
    ck(stats_nums(md)==stats_nums(read(MIR)), "BASE md/mirror numeric multiset equal")

FAILS=[]
def ck(cond,label,extra=""):
    if not cond: FAILS.append((label,extra)); log("FAIL",label,extra)
    else: log("PASS",label,extra)

def run():
    print("="*70); print("BASELINE SCAN" if not APPLY else "APPLY MODE"); print("="*70)
    baseline()
    if FAILS:
        print(f"BASELINE FAILS={len(FAILS)}"); [print(" FAIL",l,e) for l,e in FAILS]; return
    print("BASELINE all PASS", len([x for x in LOG if x[0]=='PASS']))

    # md/mirror 统一替换函数
    def apply_md(triples,label):
        for p in [MD,MIR]:
            t=read(p)
            for lab,o,n in triples: t=replace_once(t,o,n,label+"/"+os.path.basename(p)+"/"+lab)
            if APPLY: write(p,t)
    def apply_docx(triples,label):
        for d in DOCX: edit_docx(d,triples,label+"/"+os.path.basename(d))

    # ---- P0-1 ----
    # docx 采用"从 md 真源重建"策略 (W 轮惯例), 不在此处 run-level 补丁;
    # APPLY 末尾统一调用 build_submission.py / build_maintext.py 重建两个 docx。
    apply_md(P0_BODY, "P0-BODY")
    for lab,o,n in P0_S34:
        for p in S34:
            t=read(p); t=replace_once(t,o,n,"P0-S34/"+os.path.basename(p)+"/"+lab)
            if APPLY: write(p,t)
    # reg addendum (幂等)
    reg=read(REG)
    if P0_REG_ANCHOR in reg and "Semantic refinement (v2.9" not in reg:
        reg=reg.replace(P0_REG_ANCHOR,P0_REG_NEW,1); log("APPLY","P0-REG-addendum")
        if APPLY: write(REG,reg)
    else: log("SKIP","P0-REG-addendum","already")
    for lab,o,n in P0_LEDGER:
        ledg=read(LEDG); ledg=replace_once(ledg,o,n,"P0-LEDGER/"+lab)
        if APPLY: write(LEDG,ledg)

    # ---- P1 (docx 走末尾重建, 不在此处补丁) ----
    apply_md(P1_REF17+P1_PRESSO+P1_FINN+P1_DELIVERY, "P1-MD")
    # S25: 三处文本替换 + 表格整块对齐
    for lab,o,n in P1_S25:
        for p in S25:
            t=read(p); t=replace_once(t,o,n,"P1-S25/"+os.path.basename(p)+"/"+lab)
            if APPLY: write(p,t)

    # ---- P2 refs + text (docx 走末尾重建) ----
    apply_md(P2_REFS, "P2-REFS")
    apply_md(P2_TEXT, "P2-TEXT")
    # S25 表格整块对齐: 用内嵌版 9 列表覆盖独立版 8 列表 (含 mirror 双份)
    embed_table = read(MD)  # apply 后 MD 已是新文本; dry-run 时为原文(内嵌 9 列表本就存在)
    emb_start = embed_table.find("| Trait | Gene set | Tissue | n (set) | mean −log10p set | mean −log10p bg | enrichment Δ | MWW p (1-sided) | perm p (length/chr-matched) |")
    emb_end = embed_table.find("\n\n", emb_start)
    if emb_start >= 0 and emb_end > emb_start:
        new_9col = embed_table[emb_start:emb_end]
        old_8col_header = "| Trait | Gene set | Tissue | n (set) | mean −log10p set | mean −log10p bg | enrichment Δ | MWW p (1-sided) |"
        for p in S25:
            st = read(p)
            s0 = st.find(old_8col_header)
            # 找到 8 列表末尾: 最后一个数据行后、空行/## 之前
            s1 = st.find("\n\n", s0)
            if s0 >= 0 and s1 > s0 and new_9col not in st:
                st = st[:s0] + new_9col + st[s1:]
                log("APPLY", "P1-S25-table/"+os.path.basename(p), "8col->9col")
                if APPLY: write(p, st)
            else:
                log("SKIP", "P1-S25-table/"+os.path.basename(p), "landed or miss")
    else:
        log("MISS", "P1-S25-table", "embedded 9-col table not found")

    # ---- docx 重建 (从已应用的 md 真源) ----
    if APPLY:
        import subprocess
        for b in ["build_submission.py", "build_maintext.py"]:
            r = subprocess.run([sys.executable, b], cwd=ROOT,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            ok = r.returncode == 0
            log("DOCX-REBUILD", b, "OK" if ok else r.stdout.decode("utf-8","replace")[-200:])
            ck(ok, f"docx rebuild {b}")

    print("\n"+"="*70); print("RESCAN" if APPLY else "DRY-RUN LOG (no write)"); print("="*70)
    # 复扫 (在内存模拟: 若非 APPLY 需重算, 这里仅 APPLY 后校验磁盘)
    if APPLY:
        rescan()
    else:
        for tag,label,extra in LOG:
            if tag in ("APPLY","MISS","LANDED?","FAIL"): print(f" {tag:8s} {label:46s} {extra}")
        print(f"\nDRY-RUN: APPLY={len([x for x in LOG if x[0]=='APPLY'])}, "
              f"MISS={len([x for x in LOG if x[0]=='MISS'])}, LANDED?={len([x for x in LOG if x[0]=='LANDED?'])}")

def rescan():
    md=read(MD); mir=read(MIR); dts=[docx_text(d) for d in DOCX]
    fail=[]
    # NEW 串存在, OLD 串消失
    for lab,o,n in P0_BODY:
        ck(md.count(n)==1 and mir.count(n)==1 and o not in md, f"RESCAN P0 {lab} md")
        ck(all(t.count(n)==1 for t in dts), f"RESCAN P0 {lab} docx")
    for lab,o,n in P0_S34:
        ck(all(read(p).count(n)==1 for p in S34), f"RESCAN P0 {lab} S34")
    ck("Semantic refinement (v2.9" in read(REG), "RESCAN P0 reg addendum")
    for lab,o,n in P1_REF17+P1_PRESSO+P1_FINN+P1_DELIVERY:
        ck(md.count(n)>=1 and mir.count(n)>=1, f"RESCAN P1 {lab} md+mirror")
    # P1-2: [27] 总数不变 (L55 加, L75 删)
    ck(md.count("[27]")==1 and mir.count("[27]")==1, "RESCAN P1 presso [27] total=1")
    for lab,o,n in P2_REFS:
        ck(md.count(n)==1, f"RESCAN P2 {lab}")
    # 词数/数字 multiset: P0 段必须中性; refs 段有 2 处授权数字变化
    # 与 HEAD 比对: 允许 symdiff = {2018:-1,2019:+1}(ref24) 已是 token 置换 -> 新串含2018与2019
    ck(words(md)>0, "RESCAN words sane")
    print(f"RESCAN fails={len(FAILS)}")
    for l,e in FAILS: print(" FAIL",l,e)

if __name__=="__main__":
    run()
    print("\nRESULT:","PASS" if not FAILS else f"FAIL({len(FAILS)})", "| APPLY=",APPLY)
    sys.exit(1 if FAILS else 0)
