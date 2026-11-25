# OSF 预注册文档（Retrospective Preregistration）

> 用途：上传至 OSF（osf.io）取得时间戳与 DOI，作为研究优先权与透明度的佐证。
> **诚实性声明（必须保留）**：本分析在撰写本预注册时**已经完成**。本文档是对已完成分析计划的**回溯性预注册（retrospective preregistration）**，用于公开完整分析口径、支持结果复核与研究优先权，**不具有验证性（confirmatory）注册的效力**。稿件中所有基于本计划的结果均已在正文中完整报告。
> ★ 标注条目为草拟，请作者确认。

---

## 1. Title

Genetically higher BMD is associated with higher knee-osteoarthritis risk yet lower fracture risk: pleiotropy-aware Mendelian-randomisation evidence

## 2. Contributors ★

Zhenxin Zheng¹, Song Chen¹, Shenbo Huang¹, Chao Qian¹, Hang Yuan¹, Huricha Bao¹\*, Qiuyan Jiang²\*
（¹ Orthopedics, ² Surgery — The Quzhou Affiliated Hospital of Wenzhou Medical University, Quzhou People's Hospital, Quzhou, China；\* corresponding contributors: baohuricha@126.com / after9951023@gmail.com）

## 3. Description（研究问题）

Osteoarthritis (OA), bone mineral density (BMD) and fracture are associated in observational studies, but whether their shared genetic architecture reflects causal pathways is unresolved. We ask three questions:

1. Do OA, BMD and fracture share genetic architecture (LDSC genetic correlations)?
2. Does genetically predicted BMD causally influence fracture risk and OA risk (two-sample MR)?
3. Does genetically predicted OA causally influence BMD or fracture (reverse MR; directionality)?

## 4. Hypotheses（预先声明）

- **H1（阳性对照）：** 遗传预测的较高 BMD 降低任意骨折风险（BMD→fracture β < 0；外部基准：GEFOS 每降 1 SD 股骨颈 BMD，OR=1.55，95%CI 1.48–1.63）。
- **H2：** OA 与 BMD 正向遗传相关（r_g > 0）。
- **H3：** 遗传预测的较高 BMD 因果性升高膝 OA 风险（BMD→OA β > 0）。
- **H4（方向性检验）：** 反向 MR（OA 作为暴露）对 BMD 与骨折均无因果效应（β 不显著）。
- **H5（补充）：** 两种 OA 定义与骨折的遗传相关方向可能不同；未作方向性预测（该草案已被 docs/118 回顾性注册取代）。

## 5. Data sources（公开汇总统计，全部可得）

| 表型 | 来源 | Accession / 标识 | N |
|---|---|---|---|
| Knee OA（影像学） | GO Consortium 2025（*Nature* 641:1217–1224） | PMID 40205036 | 1,208,397（膝 OA 子集） |
| Self-reported OA | IEU OpenGWAS | `ukb-b-14486` | 462,933（38,472/424,461） |
| BMD ×10 部位（DXA） | Qian 2025（*Genomics Proteomics Bioinformatics*） | GWAS Catalog GCST90568448–GCST90568458 | 30,449–32,017（欧洲 UKB，逐部位见稿件 §2.1） |
| Any-fracture | GEFOS 2018（Trajanoska, *BMJ* k3225） | PMID 30158200 | 264,973（37,857/227,116） |

祖先限定：欧洲血统。LD 参考面板：1000 Genomes Phase 3 EUR。

## 6. Analysis plan（分析口径，与稿件完全一致）

1. **QC 与 munge**：统一构建（CHR/BP/A1/A2/MAF/N/Z/P）；SNP 键合采用 chromosome + base-pair position（不使用 rs_id）；MAF 0.01–0.99。
2. **遗传相关**：LDSC（S-BOLT/LDSC 实现为 ldsc.py 流程），78 个表型对（13×13 去自相关），多重校正采用 Bonferroni 与 Benjamini–Hochberg（FDR q<0.05）；截距 1.01–1.07 视为无残余分层。
3. **工具变量**：暴露 GWAS 中 p<5×10⁻⁸；**主分析采用严格 PLINK 等价 clumping（1000G EUR，r²<0.001，10 Mb 窗口）**；1-Mb 近似窗口作为敏感性分析。
4. **两样本 MR**：IVW（固定效应，结局方差加权）为主估计；MR-Egger（截距检验水平多效性）、加权中位数、Cochran's Q/I²、radial 离群剔除（|z|>3）、留一法为稳健性诊断；**MR-PRESSO 全局（distortion）检验**（Bonferroni α=0.05/K 逐 SNP 离群检验）。
5. **效应量标度口径**：暴露侧 BMD 的 ×3.543 N-reconstruction 从未应用（deposited β 与独立 GEFOS 的中位比为 0.79）；OA 结局侧 3.389 为 case-control→log-OR 换算、已应用于 OA-outcome β/SE。两者语义不同，不得合并（见 §7 尺度裁定）。
6. **外部校验**：BMD→fracture 估计与 GEFOS 基准（OR=1.55/SD）比对，一致性带宽预设为"方向一致且 OR 量级在 2 倍以内"；实测落入 8–10% 差异。

## 7. Deviations from the plan（偏差披露，预注册诚实性关键项）

1. **尺度裁定（与定稿一致）**：BMD 暴露侧占位 N 不等于 deposited β 的标度；variant-level 对 GEFOS 检验显示中位 β 比 0.79（IQR 0.67–0.85），故排除 ×3.543 N-reconstruction 的实施——它从未施加于任何 β/SE/p/OR/CI。OA 结局侧 3.389（K=0.0964）是病例对照→log-OR 换算，已应用且独立于此。方向、p 与显著性不受该裁定影响。
2. **OA_selfrep N 校正**：munge 文件占位 N=350,000 → 真实 462,933（因子 ×0.8695），同样只影响效应量绝对值。
3. 除上述标度事项外，无其他偏离：clumping 策略、MR 方法组合、多重校正与假设集均按 §6 执行。

## 8. Exploratory（未预设的探索性分析，已在稿件中标注）

- 图 4 的易感性尺度 h² 转换（Lee 2011 Eq 23，K 取文献病例对照比例）；
- 图 5 因果网络概念图；
- 逐 SNP 散点/漏斗/留一法诊断图（图 6、图 7、补充图 S1–S2）。

## 9. Timeline ★

- 计划上传 OSF 并取得 DOI：稿件投稿（*Bone* / *Osteoporosis International*）之前或同日；
- 计划上传 medRxiv 预印本：OSF 注册后 7 日内（取得优先权时间戳）。
