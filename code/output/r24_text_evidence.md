# R24 对抗性投稿前文本/交付层证据报告

审计时间：2026-11-27　范围：只读证据收集（除本报告外未修改/新建/删除任何文件）
仓库：`C:/Users/Administrator/WorkBuddy/2026-09-08-22-17-40/OA_B_PROJECT`

---

## (a) 基线核验（已通过）

| 项目 | 核验方法 | 结果 |
| --- | --- | --- |
| HEAD / 工作树 | `git rev-parse HEAD`、`git status --short` | `639f536474ce4581a2ccb03c83c90556efd51126`，工作树干净 |
| 主稿件 md5 | `md5sum` | `docs/08_投稿稿_OA_BMD_fracture.md` = `5fe4abaf4ce382c98f74ffcba8fc5f94`；`Manuscript_Ready/01_Manuscript.md` 同值（字节一致） |
| 封面信 md5 | `md5sum` | `docs/cover_letter_OAC.md` = `Manuscript_Ready/02_Cover_letter.md` = `04f2493c94ee68646f186c1c2b95317a` |
| 词数 | `code/336_verify_wordcount_docx.py`、`code/output/wordcount_numeric_snapshot.json` | Word-like 正文 3987/4000，摘要 349/350；docx（zip 内 `Manuscript.docx`、`submission_package/Submission_MainText.docx`）同为 3987/349 |
| 数字 multiset / refs / display | `code/output/wordcount_numeric_snapshot.json`、`MANIFEST.txt` | multiset 3965；refs 50；display 8 |
| 参考文献 | 正则解析 `## References` 后 50 条 | 1–50 连续，50/50 全部在正文被引，无悬空引用 |
| Highlights | 逐条字符数 | 5 条，最长 83 字符（≤85） |
| Zip 结构 | Python `zipfile` | 107 members；`S37` 存在；`Governance` / `Audit_Trail.md` 不在 zip；39 个图件与 `Manuscript_Ready/Figures/` md5 全部一致 |
| Zip 文本载体 | md5 | `01_Manuscript.md`、`02_Cover_letter.md`、全部 31 个 `Supplementary/*` 成员与 `docs/` 磁盘源逐一 md5 一致 |
| MANIFEST SHA256 | 逐条重算 | 31 条全部匹配（但表头写 "first 12"，见 T12） |

说明：Read 工具显示的 `[truncated]` 是 >2000 字符长行的工具截断标记，文件中**不存在**该字面串（已用正则 `\[truncated\]` 全量扫描确认）。

---

## (b) 发现 R24-T1 … R24-T12

### R24-T1 — **P0 / Critical**：投稿 zip 内多份补充材料仍携带完整"审稿轮次—整改"轨迹

**证据（zip 成员与 `docs/Supplementary/` 逐字节同 md5，故行号一致）**

- `Supplementary/Table_S33_review_remediation.md`（zip 内 8150 B）全文即整改日志：
  - L3–L5：`recomputed by read-only scripts \`code/346\`, \`code/347\` and \`code/348\``
  - L19：`**Label correction.** The prior S14 note wrote "~12% on the 70%-of-BMD basis";`
  - L24：`Reproduce: \`python3 code/346_p1p2_overlap_dual_denominator.py --apply\`.`
  - L67：`Reproduce: \`python3 code/347_p1p3_ancestry_ldsc_sensitivity.py --apply\`.`
  - L78–L82：`excluded from the deliverable under the single-authoritative-table rule (P0-2)` / `Raw-scale values are retained only in the internal audit trail, not distributed.`
  - L84：`## Interpretive note (M4→X3): multiplicity families are analysis-defined`；L85 含中文路径 `docs/118_OSF预注册_OA_BMD_fracture.md` 及 `The main text previously described ...`
  - L87–L108：`## Interpretive note (D1-D3): three dispositions, full-text consistency`；`This revision addresses three Q1-level disclosure/boundary items from the design-dimension re-review`；`Phrasings "favouring a systemic..." were removed from the Discussion and Limitations`；`Abstract Objective changed from "quantified genetic sharing and causal direct-\nion" to "quantified genetic sharing and MR effect estimates"`。
- `Supplementary/01_predictions_and_falsification.md`：L39 `## Interpretive note (D1-D3)`；L42 `superseded by R22-2:`；L138/L163 `withdrawn`；L173 `**R22-4 - extension sites are reported, not promoted.**`
- `Supplementary/02_mvmr_height_grid.md`：L69 `> **Note (2026-10-20 audit).**`
- `Supplementary/Table_S12_variant_selection.md`：L7 `**Provenance note (R22).**`；L14 `code/494_deferred_bmd_sites.py`
- `Supplementary/Table_S14_ancestry.md`：L29 `**R22 P2-1/P2-8 — symmetric denominators and MRlap scale.**`
- `Supplementary/Table_S17_sensitivity.md`：L29 `**R22 extension ... previously deferred sites**`；L79 `### S17-g. Three statistical distinctions behind the N3/N4/N5/N6 remediation`；L81/L85 `remediation`
- `Supplementary/Table_S37_extended_bmd_sites.md`：L24 `analysed after the round-22 review ... post-hoc expansion ... (S11, R22-2)`

**为何能存活（证伪失败）**：R23 声称"audit-trail phrases stripped"只作用于主稿件；上述 7 个文件是 R23 重建 zip 时**实际装入**的成员（`zipfile` 已列出，`md5` 已与磁盘源比对一致）。`R22-2/R22-4`、`P0-2`、`Q1-level`、`re-review`、`code/...`、`Abstract Objective changed from … to …` 均不可能是科学内容；敌意编辑下载附件即可见，等同于自曝多轮对抗审稿与逐句改写历史。

**建议 before/after**：把 `Table_S33_review_remediation.md` 改名为 `Table_S33_overlap_ancestry_attrition.md` 并**删除** L19–L24、L67、L78–L85、L87–L108 全部"label correction / interpretive note / revision"段；其余 6 个文件按同样规则去除轮次标签与 `code/...` 复现命令，仅保留可执行科学内容；随后重建 zip 并同步 `docs/` 与 `Manuscript_Ready/Supplementary/` 双载体。

---

### R24-T2 — **P0 / Critical**：`.zenodo.json`（公开 deposit 元数据）内嵌完整内部审校日志

**证据**：`.zenodo.json` L5 `description` 与 L30 `notes`：
- `five Reviewer-2 mandatory items, and the eighth-round P0 N1/N2 fixes with nine P1/P2 items`
- `The v2.8 delta resolves five MAJOR statistical defects: (N3) ... (N4) ... (N5) ... (N6) ... (N7) ...`
- `Two new verification scripts ... code/448 (141 cross-carrier assertions) and code/450 (an eighth gate of 65 ...)`
- `Nine verification checks remain green (148 COMPLIANT ... 336 docx Word-like 3997/4000 ... code/448 141/141; code/450 65/65)`
- `Two local commits since tag v2.7 (d745824, 4537d4c)`；`Manuscript SHA256 3fd452b300ff03a65fa8097ba63d050f479cd9b29d80ffd9cd7ecaf1593164f4`

**为何能存活**：`.zenodo.json` 虽不在 zip 内，但它是 minted Zenodo 记录的公开 description/notes，读者可见；用户明确将其列为交付层审计对象。`Reviewer-2`、`P0 N1/N2`、`MAJOR statistical defects`、`eighth gate`、commit hash、内部 check 计数与文件 SHA256 全部是内部流程痕迹，与"公开复现材料"元数据不相称。

**建议 before/after**：`description` 仅保留"analysis code + reproduction material; LDSC/MR/MVMR/coloc/MRlap 流水线"等科学描述；`notes` 删除全部 remediation/gate/commit/check/SHA256 字段，只保留 `v2.8` 版本与 DOI 说明。

---

### R24-T3 — **P1 / High**：family-2 "prespecified / deferred / post-hoc" 定义在主稿件与 S11/S12/S17/S37 之间直接互斥

**证据（主稿件侧）**
- `docs/08` L53：`all ten entered the prespecified family-2 panel (Table S37); five completed strict clumping later under the identical rule, so no site is deferred for scope.`
- L99：`family 2: the ten primary MR pairs (Bonferroni α=0.005 ...)`；`All ten sites entered MR under one rule (S12/S37), so the site panel carries no deferred-site scope limitation.`
- L179：`† Extension sites ... they are part of the prespecified ten-pair family-2 panel and are evaluated at the same α=0.005.`
- L663：`All ten sites belong to the prespecified ten-pair family-2 multiplicity set (α=0.005)`.
- L110（Fig 2 图例）：`five prespecified family-2 sites plus five extension sites`；L29：`OR 1.06–1.10 at the five prespecified sites`；L101：`all ten prespecified sites`。

**证据（补充材料侧）**
- `Table_S37_extended_bmd_sites.md` L22：`The five extension sites do not enter the prespecified family-2 multiplicity panel`；L24：`post-hoc expansion of the site panel, not a prespecified analysis`
- `01_predictions_and_falsification.md` L153：`five deferred sites (femoral total, spine total, pelvis, rib, trunk)`；L173–L176：`R22-4 - extension sites are reported, not promoted ... the prespecified family-2 panel (ten primary MR pairs...) is unchanged`
- `Table_S17_sensitivity.md` L29：`**R22 extension ... five previously deferred sites**`
- `Table_S12_variant_selection.md` L14：`deferred sites reach 229–345 GWS loci`
- `Table_S33_review_remediation.md` L85：`family 2 (ten primary MR pairs...) ... analysis-defined, not prospectively preregistered`

**证伪失败**：不能解释为"五个进入 Table 2、五个后补"的口径差异——主稿件明确把 family-2 定义为**十个** pair 且断言"no site is deferred"，而 S37 明确写"do not enter the prespecified family-2 panel"且"not a prespecified analysis"。两者对同一统计家族给出互斥定义，并影响 Bonferroni 解释（10 检验 α=0.005 对 5 检验 α=0.005 含义不同）。

**建议**：统一为一句可辩护的表述，例如"family 2 = 10 prespecified pairs, all strict-clumped under one rule; 5 entered the primary table first and 5 were added later under the identical prespecified rule"，并同步上述全部行（见 (d)）。

---

### R24-T4 — **P1 / High**：摘要自相矛盾——"MR in seven phenotypes"与同句括号列示的 12 个表型/Table 2 的 15 对不符

**证据**
- `docs/08` L23：`We quantified genetic sharing across 13 phenotypes, with MR in seven`
- L25：`MR ran in seven phenotypes with clumped instruments (ten BMD sites, knee OA, any-fracture)`
- 同句括号列出 10 + 1 + 1 = **12** 个表型；Table 2（L163–L177）实际含 **15** 对 MR（2 BMD→fracture + 10 BMD→OA + 3 reverse）；Table 3 同为 15 行。
- L125 另处 `seven well-powered pairs`（与 Table 3 的 12 个 powered 项亦不一致，见 T11）。

**证伪失败**："seven"无法解释为"七个 BMD 位点"（有 10 个）、也无法解释为"七对"（摘要用词是 phenotypes 且括号自相矛盾）。这是从早期 5 位点+fracture+OA=7 表型方案遗留到 10 位点方案的陈旧数字。

**建议**：L23 → `with MR across ten BMD sites, knee OA and any-fracture (15 pairwise estimates)`；L25 → `MR covered 12 phenotypes (10 BMD sites, knee OA, any-fracture) in 15 pairs`。同步封面信 L15（其写的是"ten regional BMD sites"，本身正确，无需改）。

---

### R24-T5 — **P1 / High**：摘要与结论把"五站点 CI 包络"写成"十站点 CI 包络"

**证据**
- `docs/08` L27：`OR 1.060–1.150 across sites (site-specific 95% CIs 1.025–1.135)`
- L101：`OR 1.060–1.150 per SD higher BMD, site-specific 95% CIs 1.025–1.135, ±20% scale`
- Table 2 十站点 CI：L166 `1.064–1.135`、L169 `1.025–1.095`、L170 `1.077–1.144`、L171 `1.113–1.188`、L172 `1.096–1.162`、L173 `1.083–1.167`、L174 `1.098–1.163`。真实十站点包络为 **1.025–1.188**；`1.025–1.135` 恰为五个主站点包络（L165–L169）。

**证伪失败**：括号紧接"all ten sites — OR 1.060–1.150 across sites"，读者必然把 CI 区间读成同一（十站点）集合；而被引用的上限 OR 1.150（spine total）自身 CI 上限就是 1.188，因此该括注对同一句话中的最大值都不成立。

**建议**：L27/L101 改为 `site-specific 95% CIs 1.025–1.188 across all ten sites (1.025–1.135 at the five primary sites)`，并同步 Table 2 注、Fig 2 图例与 S37。

---

### R24-T6 — **P1 / High**：Highlights 用因果动词，与标题/摘要/图例的关联-谨慎措辞冲突

**证据**
- L11：`- Higher BMD **raises** knee-OA risk (7/10 nominal) and lowers fracture.`
- 对照：标题（L1）`is associated with higher knee-osteoarthritis risk`；L27 `pleiotropy-aware estimators bound the causal reading`；L75 `The IVW estimate is not read as a single clean causal parameter`；L110（Fig 2 图例）`causal interpretation limited by horizontal pleiotropy`；L99/L101 `7/10 nominal`。
- 封面信 L19 用 `was associated with`，与标题一致——Highlights 是唯一使用 `raises/lowers` 的读者可见位置。

**证伪失败**：在 MR 语境下 `raises/lowers` 是标准因果动词，且同一条 bullet 自己标注"7/10 nominal"；敌意编辑可指"摘要/图例都说因果解释受限，唯独 Highlights 断言因果"。

**建议**：L11 → `- Genetically higher BMD associates with higher knee-OA risk (7/10 nominal) and lower fracture risk.`

---

### R24-T7 — **P1 / High**：Data availability 同段内"可复现"自相矛盾，并含中文内部路径与项目黑话

**证据**：`docs/08` L607 同一段：
- `The deposit contains the analysis scripts, result tables and source data needed to regenerate the reported values.`
- 紧接着：`Some analyses additionally use environment-specific cache paths and intermediate files that are not archived; a complete re-run therefore requires those files to be obtained separately.`
- 同段：`distinct from the archived comorbidity-network protocol of the OA project — is deposited in the repository (\`docs/118_OSF预注册_OA_BMD_fracture.md\`)`（中文文件名 + 内部仓库路径 + "the OA project" 读者不可解）。
- 封面信 L35 只说 `deposited ... and archived`，未作"足以复现"承诺；但 `Zenodo description`（T2）称 `derived outputs needed to reproduce every table and figure`。

**证伪失败**："needed to regenerate the reported values"与"a complete re-run therefore requires those files to be obtained separately"针对同一"reported values"给出相反答复，不能被解释为"核心 vs 完整"两个层级而仍保持前句的字面承诺。中文路径出现在读者可见的 Data availability 中，属明确的轨迹/内部路径残留。

**建议**：前句改为 `The deposit contains the analysis scripts and result tables for the primary analyses`；后句保留并前置；中文路径改为 `the OSF registration (DOI 10.17605/OSF.IO/CSMP7)`，删除 "the OA project" 从句。

---

### R24-T8 — **P2 / Medium**：README 与 .zenodo.json 的词数互相漂移

**证据**
- `README.md` L17：`IMRaD body 3,994 words; abstract 344 words`（R19/R22 旧值）
- `SUBMISSION.md` L10–L11、`MANIFEST.txt`、`Manuscript_Ready/README.md` L24、`code/336`：均为 3987/349
- `.zenodo.json` L5/L30 同段内并存 `body 3987/4000` 与 `336 docx Word-like 3997/4000 COMPLIANT`（后者脚本实测已为 3987，见 `code/336` 运行输出）

**证伪失败**：README L5 声称其描述的是"the manuscript submitted to OAC"，无版本限定；`.zenodo.json` 的两个数字出现在同一 notes 里且未说明口径差异。属交付层陈旧数字，敌意编辑可据此质疑合规声明可靠性。

**建议**：README L17 → `body 3,987 / 4,000 words; abstract 349 / 350 words`；`.zenodo.json` 的 `3997` → `3987`，`344` → `349`。

---

### R24-T9 — **P2 / Medium**：交付清单遗漏 S37、并列出不存在的 Table 4

**证据**
- `SUBMISSION.md` L25：`S8, S9, S12–S17, S25–S36 (S18–S24 retired)`——无 S37；但 `MANIFEST.txt`/zip/`docs/08` L663 均含 S37。
- `README.md` L18：`S8–S9, S12–S17, S25–S36`——同样漏 S37。
- `Manuscript_Ready/README.md` L16：`Tables 1–4`——主稿件只有 Table 1/2/3（MANIFEST：`Figure 1-5 + Table 1-3 = 8`），无 Table 4。

**证伪失败**：S37 已由 R23 加入 zip，清单未同步；"Tables 1–4"无法映射到任何存在的表（S18–S24 已 retired）。

**建议**：两处表清单补 `S37`；`Tables 1–4` → `Tables 1–3`。

---

### R24-T10 — **P2 / Medium**：display item 计数口径在两份交付文件间不一致

**证据**
- `SUBMISSION.md` L14：`Display items: Figure 1–5 + Graphical Abstract; Supplementary figures S1–S24`
- `MANIFEST.txt`：`Display items: Figure 1-5 + Table 1-3 = 8 (OAC cap 8)`（Graphic Abstract 未计入）

**证伪失败**：若 Graphical Abstract 计入 display items，则为 9 > OAC cap 8；不计入则 SUBMISSION.md 的措辞误导。至少两份文件口径不统一。

**建议**：统一为 `Figure 1–5 + Table 1–3 = 8 display items; Graphical Abstract supplied separately`。

---

### R24-T11 — **P2 / Low**：悬空章节交叉引用与 S16 陈旧配对数

**证据**
- `docs/08` L39：`(all ten entered MR; §2.3)`——Methods §2（L45–L61）无 2.1/2.2/2.3 编号小节。
- `Supplementary/Table_S17_sensitivity.md` L81：`the two analysis-defined families in §5 (the 78 LDSC pairs and the ten primary MR pairs)`——主稿件无 §5（止于 §4 Discussion）。
- `docs/08` L125（Fig S16 图例）：`Filled blue circles are the seven well-powered pairs; red open circles the three null pairs`——共 10 对；Table 2/3 实为 15 对（12 powered + 3 underpowered）。

**证伪失败**：§2.3/§5 无对应标题；S16 的 7+3=10 与 15 对设计不符，属早期 10 对方案遗留。

**建议**：§2.3 → §2（MR 段）；§5 → §4（Strengths and limitations）；S16 图例改为 `twelve well-powered pairs; three underpowered null pairs`。

---

### R24-T12 — **P2 / Low**：Supplementary Figure S23 图例 579 词，实质内容藏于图例以规避正文词数上限

**证据**：`docs/08` L135 `**Supplementary Figure S23.**` 图例实测 **579 词 / 4063 字符**（主图图例最长仅 78 词）；其中含 `withdrawn as an aggregate`、`F1's ordering rule is non-discriminating`、`ρ̂=−0.13 ... rejecting the strict ...` 等完整结果/讨论内容。`code/49_oac_wordcount.py` 将 `Figure legends` 整段标为 `[EXCLUDED]`，正文因此只计 3987 词。

**证伪失败**：图例承载独立统计结论与判定，而非仅说明图元素；且其中包含审计式措辞（withdrawn），既规避词数又泄露流程。

**建议**：把 L135 的判定性内容移入 §4 或 Table S11，图例压缩至 ≤150 词并只描述图中元素；若移入正文，需按 (d) 重新配平词数（当前 headroom 仅 13 词）。

---

## (c) 已尽力证伪并**排除**的候选

| 候选 | 证伪理由（证据） |
| --- | --- |
| "established/confirmed" 过度断言残留 | 全文 11 处 `establish*` 均为否定/限定（`neither establishes nor refutes`、`not established absence`、`without establishing`、`not demonstrated`）；`confirmed` 用于 `5/10 family-wise confirmed`、GEFOS 尺度核对、F8 方向一致性，均有方法学依据。R23 的软化生效。 |
| F1 判定前后矛盾 | L89、L97、L101、L322（S27）、L135（S23）、L607 一致写 `P6 unresolved / non-discriminating (z=0.94, p=0.35)`；`9/10` 总数在 S11 L138/L163 与 S33 L104 一致声明 `withdrawn`。 |
| "first / novel" 新颖性过度 | L97 `To our knowledge, this is among the first direct MR tests...`；封面信 L24 `to our knowledge, among the first ... without establishing a single shared set-point`。双重限定，足以证伪。 |
| OR 范围 1.060–1.150 vs 1.06–1.10 冲突 | 分别明确标注 `all ten sites`（L27/L69/L101）与 `the five prespecified sites`（L29）；L91 `1.060–1.099` 亦为五主站点。不同集合，非矛盾。 |
| "2/5 under random effects" vs "none under random effects" vs "5 of 5" | S17 L29 明确 `Significant at p<0.05 ... 2/5 under the multiplicative convention`；主稿件 L99 的 `none under random effects` 指 family-wise α=0.005（total-body p=0.006、lumbar p=0.017 均未达 0.005）；S37 L22 的 `5 of 5` 指 extension sites。阈值/集合不同，可共存（但 S33 L85 未标明阈值，属表达含糊，不构成独立发现）。 |
| 正文词数 3973 vs 3987 | `code/49_oac_wordcount.py` 用更窄 tokenizer 得 3973；`wordcount_numeric_snapshot.json` 记录 `word_like=3987, narrow=3747, delta=240`（数值令牌口径差）；`code/336` 与 MANIFEST 均为 3987。基线 3987 成立。 |
| MANIFEST SHA256 / 载体 md5 不一致 | 31 条 SHA256 全部重算匹配；manuscript/cover/31 个 supplement/39 个图件 md5 全匹配。 |
| inline vs standalone 补充表数字漂移 | S9/S15/S25/S26/S27/S29/S30/S31/S32/S35 表格行数字令牌**完全一致**；S14 仅缺"UK Biobank participants"列、S32 仅在 Analysis 列标签多写 `n=16/15/21`，结果数值无冲突；S8/S28/S36 inline 为文字摘要、独立文件为全表，属设计而非漂移。 |
| zip 缺 S37 或混入 Governance / Audit_Trail | namelist 检查：S37 `True`，Governance `False`，Audit_Trail `False`。 |
| 字面 `[truncated]` 残留 | 全量正则扫描为 0；Read 工具的长行截断是显示层产物。 |
| Highlights 超 85 字符 | 最长 83（L14 的 83 字符条目）。 |
| 参考文献 1–50 不连续 / 未全引 | 实测 50/50 连续且全部被引。 |

---

## (d) 若修改文本，需同步"重定位"的数字与载体

| 触发修改 | 必须同步的位置（数字/措辞） |
| --- | --- |
| 修 T5（CI 包络 1.025–1.135 → 1.025–1.188） | `docs/08` L27、L101；Table 2 L166/L169/L170/L171/L172/L173/L174 的 CI；Fig 2 图例 L110；`Table_S37_extended_bmd_sites.md` L7–L16；主稿件 L663 的 S37 索引描述。 |
| 修 T4（`MR in seven phenotypes` → 12 表型/15 对） | `docs/08` L23、L25；Table 2（L163–L177，15 行）；Table 3（L185–L199，15 行）；Fig S16 图例 L125；摘要 349 词与正文 3987 词需重新配平（正文 headroom 仅 13 词）。 |
| 修 T3（family-2 定义） | `docs/08` L29、L53、L99、L101、L110、L179、L663；`01_predictions_and_falsification.md` L153、L173–L176；`Table_S12_variant_selection.md` L7、L14；`Table_S17_sensitivity.md` L29；`Table_S37_extended_bmd_sites.md` L3、L22、L24；`Table_S33_review_remediation.md` L85；封面信 L19（`5/10 family-wise confirmed`）。同步 `α=0.005` 的 family size 解释。 |
| 修 T1（补表去轨迹） | 7 份 `docs/Supplementary/*.md` + `Manuscript_Ready/Supplementary/` 镜像 + zip 成员三处；重建 zip 并更新 `MANIFEST.txt`（107 members、31 SHA256、built 时间戳）。 |
| 修 T2/T8（`.zenodo.json` 去轨迹、统一词数） | `.zenodo.json` L5、L30（`3987`/`3997`/`349`/`344`/SHA256 `3fd452b3...`）；`README.md` L17；`SUBMISSION.md` L10–L11；`Manuscript_Ready/README.md` L24；`MANIFEST.txt` 词数行。注：`.zenodo.json` 声称的 manuscript SHA256 `3fd452b3…` 与当前 `f2e3b462…`（及所有 .bak）均不符——Data availability L607 已披露"versioned snapshot, revisions not retroactively in deposit"，但若保留该哈希应标注"as of v2.8 snapshot"。 |
| 修 T7（Data availability） | `docs/08` L607；封面信 L35；`.zenodo.json` L5 的 `needed to reproduce every table and figure`。 |
| 修 T11/T12（图例） | `docs/08` L39（§2.3 → §2）、L125（S16 7+3 → 12+3）、L135（S23 579 词压缩）；`Table_S17_sensitivity.md` L81（§5 → §4）。若 S23 判定性内容移入正文，正文 3987 词需重新配平（会超出 4000 上限，须从 Methods/Results 等量删减）。 |

---

## 一句话结论

基线与 zip 机械完整性（md5/SHA256/成员/S37/无 Governance）全部成立；但 R23 的"审计轨迹已清除"只对主稿件生效——**zip 内 7 份补充材料与公开 `.zenodo.json` 仍完整携带多轮对抗审稿/整改日志**，且存在 family-2 定义互斥、摘要表型数与 CI 包络错误、Highlights 因果越界、README/.zenodo 词数陈旧等新缺陷。其中 T1/T2 为投稿前必须修复的 P0。
