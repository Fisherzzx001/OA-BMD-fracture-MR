# R24 对抗性统计/设计终审证据（投稿前，第 24 轮）

**日期**：2026-11-27
**性质**：只读取证 + 独立重算；本文是唯一被写入的文件（证据 artifact），**未修改任何稿件、补表、脚本、deposit 或 zip**。
**目标期刊阈值**：OAC / ARD / Bone（SCI Q1/Q2）。
**方法**：`docs/08` 全文逐行读完（675 个物理行，与任务书所说 669 行为计数口径差异）；从 `code/output/genetics/` 原始 CSV/JSON 独立重算，不采信门禁汇总或稿件陈述；对每条候选结论主动尝试证伪。

---

## (a) 基线核验（通过）

| 项目 | 任务书声明 | 实测 | 结论 |
|---|---|---|---|
| HEAD | `639f536` | `639f536474ce4581a2ccb03c83c90556efd51126` | ✓ |
| 工作树 | clean | `git status --short` 无输出 | ✓ |
| `docs/08` md5 | `5fe4abaf4ce382c98f74ffcba8fc5f94` | 一致 | ✓ |
| `Manuscript_Ready/01_Manuscript.md` md5 | 同上（字节相同） | 一致 | ✓ |
| 行数 | 669 | `wc -l` = 675（Read 工具显示 676 行） | 计数口径差异，非内容差异 |
| 字数 | abstract 349/350、body 3987/4000 | `code/output/wordcount_numeric_snapshot.json`: `word_like=3987`, `narrow_144_148=3747`, `delta=240` | ✓ |
| 数字多重集 | 锁 3965 | R24 canon 链（`code/r24_canon.py`, `code/505_emit_r24_canon.py`）在位；未改动 | ✓（未重跑门禁，本轮只读） |
| R23 已闭环项 | 4 P0 + 4 P1 + 9 P2 | `git diff 3561f33 639f536` 确认 54 文件改动、zip 重建脚本与 R24 canon 落地 | ✓；**以下仅报告修复本身引入或暴露的新问题** |

**重要前提**：R23 已裁决/披露的加权中位数 CI 不对称、Table 2 z/p、排除限 0.0899/0.0939/0.1044、refs 50/50、四载体 md5、ancestry/collider/winner's-curse 披露，本轮**不再作为发现重报**。

---

## (b) 新发现（R24-S1 … R24-S9）

### R24-S1 · **P1** · 头条"67–91% 身高非依赖"分解的 95% CI 覆盖 0% 衰减；deposit 已量化区间而正文写"interval not quantified"

**证据**
- `docs/08:27`（摘要）："so 67–91% of the joint effect is independent of height conditioning"
- `docs/08:81`："leaving 67–91% height-independent (**point-estimate decomposition; interval not quantified**…)"
- `docs/08:101`（结论）："67–91% is height-independent by point estimate"
- `code/output/genetics/r23_attenuation_delta_ci.json`：五站点 delta-method CI 已存在（文件时间 2026-11-26 11:50，早于终稿提交），全部包含 0：
  - BMD_total 19.06% [−21.78, 59.9]（RE [−60.70, 98.82]）
  - femoral neck 14.60% [−60.39, 89.60]（RE [−120.66, 149.87]）
  - lumbar 27.62% [−15.21, 70.45]（RE [−60.34, 115.58]）
  - arms 13.47% [−40.21, 67.14]（RE [−91.54, 118.47]）
  - legs 33.24% [−23.58, 90.06]（RE [−87.84, 154.31]）

**独立重算**（`mvmr_height_main.csv` 的 `ref_uni_beta/se` 与 `mvmr_beta/se`，一阶 delta、对角近似 `Var=100²(se_uni²+se_mvmr²)/β_uni²`）：

| 位点 | 点估计 | 我算的 95% CI（FE） |
|---|---|---|
| total | 19.06% | [−25.7, 63.8] |
| femoral neck | 14.60% | [−66.1, 95.3] |
| lumbar | 27.62% | [−21.2, 76.4] |
| arms | 13.47% | [−44.0, 70.9] |
| legs | 33.24% | [−33.2, 99.7] |

**为何是新问题且存活证伪**：
1. 我试图证伪"CI 很宽"——用 deposit 的精确 SE 独立重算，宽度与 deposit 同量级（半宽 45–81 个百分点），无法证伪。
2. 我试图证伪"区间未披露"——全文 `grep` 仅在 `docs/08:81` 出现"interval not quantified"，正文/补表均未给出任何衰减区间；而 deposit 已给出。因此"未量化"只在正文成立，在证据链上不成立。
3. 审稿人视角：数据在统计上**不能排除身高解释了 0% 的效应**（所有 CI 下界 <0），也不能排除解释了约 90%（多个 CI 上界 ≈90–150%）；"67–91% 身高非依赖"是纯点估计外推，作为摘要与结论的头条量化断言不稳。R22/R23 只把"delta-method 不确定度"作为披露项闭环（R23 报告 L182），并未把该区间带入正文，修复暴露了这一新张力。

---

### R24-S2 · **P1** · Results 段把阳性对照的 MR-Egger 截距 p 写成 0.810（该数实为 BMD→膝 OA 的截距 p），且"MR-Egger non-significance (p>0.24)"无 deposit 来源

**证据**
- `docs/08:69`："The positive control was comparably heterogeneous (I² 78–83%); its null Egger intercept (**p=0.810**) supports balanced pleiotropy…"
- `docs/08:163`（Table 2, BMD total→fracture）：Egger intercept p = **0.558**
- `docs/08:164`（BMD femoral neck→fracture）：Egger intercept p = **0.018**
- `docs/08:165`（BMD total→OA knee）：Egger intercept p = **0.810** ← 正是被误引的数
- 独立核对：`code/output/genetics/mr_results_corrected.csv` 行 2/3/4 的 `egger_intercept_p` 分别为 0.558064 / 0.018159 / 0.809878；`AUDIT_mr_recomputed.csv` 行 8/4/7 完全一致。

**附带问题**：同句 "MR-Egger non-significance (BMD→OA: p>0.24)…" 与 Table 2 的 Egger **斜率** p 不符——`AUDIT_mr_recomputed.csv` 的 `egger_p` 为 total 0.00709、lumbar 0.0245、arms 0.0803、legs 0.1282、femoral neck 0.0590，五个primary位点最大仅 0.128，7/10 位点斜率显著；全文与 deposit 中检索不到 p>0.24 的来源。

**为何存活证伪**：我曾验证 0.810 是否来自另一"阳性对照"版本（1-Mb 集、MRlap 集、S33 转移估计）——`grep 0.810` 在稿件中只命中 L69 与 Table 2 的 OA 行；deposit 中总骨折对照为 0.558 / 股骨颈 0.018。属确定的数字错配，且恰落在"阳性对照支持平衡多效性"这一论证节点上（真正的股骨颈对照截距 p=0.018 恰不支持），审稿人对照 Table 2 即可发现。P1 而非 P0：改用 0.558 后结论方向不变，但叙事强度下降。

---

### R24-S3 · **P1** · F1/P6 判定在同一补充文件内自相矛盾：X1 块仍写"P6 FAILED / 9/10 不变"，后文写"unresolved / 9/10 撤回"

**证据**（同一文件 `docs/Supplementary/01_predictions_and_falsification.md`）
- `:84-95` **X1**：标题 "F1 met its registered falsification condition; **P6 fails**"；正文 "P6 is now **scored FAILED** at the prediction level. The '**9/10' falsifying-test verdict is unchanged**…"
- `:20`（P6 行）："**Unresolved: the F1 criterion is non-discriminating (R22 adjudication)**… P6 is therefore neither supported nor falsified."
- `:26`（F1 行）："**Outcome: non-discriminating → P6 unresolved**… the rule is recorded as non-discriminating…"
- `:137-139`："P6 … recorded as **unresolved** under F1's non-discriminating rule. The aggregate tally is **withdrawn**…"
- `:141-150`："**F1 is recorded as non-discriminating, not met**… P6 is now *unresolved*."
- `:163-170`："The '**9/10' survival tally is withdrawn**…"
- 主稿 `docs/08:322` 与 `docs/08:607`（Data availability）现已统一为"non-discriminating / P6 unresolved"——R23 P1-3 只改了主稿这一处。

**为何存活证伪**：我核对 `git diff 3561f33 639f536` 确认 R23 确实改了 F1 行与 P6 行，但 X1 块（84–95）原样保留；四载体同步门禁只覆盖正文与部分补表，未覆盖该 register 的内部一致性。审稿人按 pre-registration 核验 F1 时必然同时读到两个相反判决，属"整改末端没跟上"的新证据（与 R23 自身指出的盲区同类，但位置不同）。

---

### R24-S4 · **P2** · F1 髋−膝差值 SE=0.0200 用"独立结局"近似；共享 31 个仪器与同一 GWAS 的结局相关 ≈0.50，协方差校正后 SE≈0.014–0.015，z≈1.2–1.3

**证据**
- `docs/08:318`："Difference in IVW log-odds (hip minus knee) = +0.0188; **SE under an independent-outcome approximation = 0.0200**; z = +0.94, two-sided p = 0.35."
- R23 P2-1 曾要求删"conservative"并补协方差范围；当前文本删了"conservative"但**未补范围**。
- `code/output/genetics/L7_F1_per_snp_values.json` 的 `per_snp[]` 同时含 `hip_lnOR` 与 `harm_beta_o`（膝），可计算：corr(hip, knee)=0.498；corr(per-SNP z)=0.522。

**独立重算**：用 per-SNP 相关 ρ≈0.50–0.52 与报告 SE（hip 0.0157、knee 0.0124）：
`SE_cov = √(0.0157²+0.0124²−2ρ·0.0157·0.0124) ≈ 0.0144–0.0153`；`z = 0.0188/SE_cov ≈ 1.23–1.30`（p≈0.19–0.22），而独立近似给 z=0.94（p=0.35）。

**为何存活证伪**：我尝试用 r_g 推导与 per-SNP 两条路径互相证伪，结果都落在 SE≈0.014–0.015 区间（R23 P2-1 也估过 0.014），方向一致。结论（不显著）稳健，**但报告 SE 高估约 30–39%**，且"非判别"的得出过程未披露这一可用的协方差信息。P2：不改变裁决，改变可复现性与表述严谨性。

---

### R24-S5 · **P2** · R23 修复新增的 `RG_H2_SCALE_README.md` 含算术错误，并与正文"不可按 1/N 互换"直接冲突；另有 2 个未披露的占位 N

**证据**
- `code/output/genetics/RG_H2_SCALE_README.md:3`（本文件由 639f536 新增）："h2=0.0313 at placeholder N=400,000 … replacing the placeholder by the verified N=31,873 **recovers h2=0.3479 (Table S30c)**."
- `code/output/genetics/rg_h2.csv:5`：`BMD_total,h2=0.0312996,N=400000`
- `docs/08:157`：Table1 vs S30c "**not inter-convertible by inverse-N scaling**; their difference reflects method and SNP-set choice"
- `docs/08:146`：`BMD total h²=0.391`；`docs/08:481`（S30c）：`0.3479`

**独立重算**：`0.0312996 × 400000 / 31873 = 0.39280`（用 N=31,986 为 0.39142）。这**接近 Table 1 的 0.391，而非 S30c 的 0.3479**。README 的 N-缩放论证与自己的"不同回归对象"声明自相矛盾：若真按 1/N 缩放，恢复的是 Table 1 的量级。
**额外未披露占位符**：`rg_h2.csv:3` `OA_selfrep,N=350000,h2=0.02769`；`:4` `fracture,N=400000,h2=0.01740`。全文 `grep "350,000|350000"` 零命中；正文 `docs/08:157` 只说 OA_selfrep "N confirmed at 462,933"、fracture "adopted as 264,973"。主 13×13 r_g 矩阵输入仍带这两个占位 N（r_g 对 N 不变，结论无碍，但复核者打开 deposit 会看到与正文差 1.5–12 倍的 h²/N）。

**为何存活证伪**：我试过用 S30c 自述的起点 h²=0.0278 去凑（0.0278×12.51=0.3478，成立），但那是**另一个回归对象**的起点，不是 rg_h2.csv 的 0.0313；README 把两者混为一谈。属修复动作本身引入的新错误（文件在 639f536 才出现），P2。

---

### R24-S6 · **P2** · 共定位功效句"genome-wide significance would need ~4×10⁶ participants"取自单个最强位点；deposit 中位数为 3.5×10⁷，0/31 位点 ≤4×10⁶

**证据**
- `docs/08:79`："MR-expected knee-OA z is 1.0 at the median locus and 2.9 at the strongest, and genome-wide significance would need **~4×10⁶ participants**."
- `code/output/genetics/coloc_power.csv`：`N_oa_needed` 列 31 个值。

**独立重算**：median = **3.5×10⁷**（35,000,000）；min = 4.37×10⁶（rs3779381，即文中"最强 z=2.9"位点）；max = 4.72×10⁷；`N_oa_needed ≤ 4×10⁶` 的位点数 = **0/31**。中位数 |z_oa_exp| = 1.013、max = 2.866，与正文前半句吻合。

**为何存活证伪**：我验证 4×10⁶ 是否可能是"下界"表述——语法上 "would need ~4×10⁶" 是点估计口吻；即便按"下界"读，也是把单个最强位点当整体需求，低估约 9 倍。讽刺的是这会**低估**"0/31 共定位"的功效局限而非夸大，故不影响方向结论，但属可核实的定量错误。P2。

---

### R24-S7 · **P2** · deposit `AUDIT_170_from_scratch.json` 对头条对报告 OR 1.023，与 Table 2 的 1.081 冲突；比值恰为未记录的 case-control 转换因子 3.389

**证据**
- `code/output/genetics/AUDIT_170_from_scratch.json:106-114`：`BMD_total__OA_knee` → `beta=0.02312122148498096`, `se=0.003693644`, `z=6.2597`, `p=3.856e-10`, `OR_str="1.023(1.016-1.031)"`
- `code/output/genetics/mr_results_corrected.csv:4` / `docs/08:165`：beta=0.078340104, se=0.01251493, OR=1.081

**独立重算**：0.078340104 / 0.023121221 = **3.38872** = `1/√[K(1−K)]`，K=0.0964（`P1_4_K_bootstrap.json:6-7` 的 scale_factor_point=3.38872）。两者 z/p/Q/I² 完全一致，仅绝对尺度不同。AUDIT_170 把未转换的观察尺度 β 直接指数化为"OR"且文件无任何尺度标注。

**为何存活证伪**：我检查这是否是另一预设尺度（如 Table S17a 的 "Reconstructed" 行）——S17a 明确 reconstructed 是乘 3.389 后的量；AUDIT_170 是乘之前。文件名"from_scratch"最易被复核者当作独立验证打开，看到一个与正文不同的 OR。P2（不推翻结论，因 z/p 不变；但破坏 deposit 自洽与尺度叙事）。

---

### R24-S8 · **P2** · "MRlap 十对均远离零（中位 +20.5%）"是把不同仪器集/不同尺度的相对位移**移植**到主表，移植不变性假设未在任何地方检验或披露

**证据**
- `docs/08:55`：MRlap "156 reverse instruments against 69 here; observed β on a different scale"，"joint correction moved every estimate from the null (median +20.5%)"
- `docs/08:119`（Fig.5 图注）："every pair moves away from the null (median +20.5%)"
- `code/output/genetics/P1_2_overlap_dual_denominator.json:70`："We transfer the **scale-free ratio corrected/observed onto the Table 2 IVW beta**, which **assumes the RELATIVE overlap displacement is approximately instrument-set invariant**"；`:70` 同段还写明 MRlap 用 48/34 仪器而主表用 31/25。
- `code/output/MR_LAP_SCALE_README.md:7-11`：MRlap `observed_effect` 对主表 β 的比例为 0.29–0.42×（BMD 暴露）、1.41×（OA→骨折）、6.23–8.76×（反向）。
- `code/output/mrlap_p_floor_audit.json`：3/10 对的 `p_difference` 低于 SE-triangle 数学下界（如 BMD_lumbar→OA_knee：reported 2.94e-107 vs floor 4.57e-4）。

**独立重算**：从 `mrlap_overlap_results.csv` 重算相对位移 = 15.26/19.42/17.91/21.55/21.81/21.98/19.50/3.43/25.29/23.08%，中位 **20.52%** ✓；p<0.05 共 9 对，扣除 3 对不可能值后为 6 对 ✓。数值本身无误。

**为何存活证伪**：我试图证伪"未披露移植假设"——全文 `grep "invariant|移植|ratio"` 未出现该假设；正文只说"observed β on a different scale"和"sensitivity bound"。审稿人若打开 deposit 会发现 +20.5% 并非 MRlap 在主表尺度上的直接输出，而是跨 48/34/156 仪器集的相对量移植，且 3/10 位移 p 值数学上不可能。P2（正文已降格为 sensitivity bound，故不致命）。

---

### R24-S9 · **P2** · Methods 承诺 Table S16 给出 conditional F，实际表格只给 marginal F；条件 F 只在 deposit，且 n_bmi=800 时 Fc(BMD)=3.5–5.6 < 10

**证据**
- `docs/08:61`："A second MVMR conditioned on BMI … conditional F and estimates are in **Table S16**."
- 正文未内嵌 S16；唯一表格为 `docs/Supplementary/Table_S16_mvmr_bmi.md`，其 `:3` 明写 "F(BMD) and F(BMI) are marginal instrument-strength F (**NOT conditional F**)."（`docs/08:211` 是 S9 表头，仅列 Fc(BMD)/Fc(H)，不是 S16）
- `code/output/genetics/mvmr_bmi_main.csv`：primary n_bmi=100 的 `Fcond_bmd` = 22.47/13.38/16.39/16.58/18.65（均 >10，故主配置结论不受影响）；n_bmi=800 配置为 5.61/3.52/4.11/4.01/4.59，全部 <10。

**为何存活证伪**：我核对主配置条件 F 确实 >10，故"BMI 非中介"不是由弱工具直接驱动——这一点证伪了更严重的版本，因此只报 P2。问题限于"方法承诺与表格列名不符"，且_grid 的弱工具边界未进正文（正文只说"n_bmi=800 时 Fc 降到 5.6"于 S16 notes，属补表披露）。

---

## (c) 主动证伪的候选（不成立，故不列为发现）

1. **Table 2 的 z/p/OR/CI/SE 与 deposit 不自洽** —— 证伪。从 `mr_results_corrected.csv` 重算 15 对：β、SE、z、p、exp(β±1.96SE)、I² 与正文逐位吻合（例：total→OA knee z=6.2597, p=3.86e-10, OR 1.081 (1.0553–1.1083)）。L179 已声明 SE 为展示取整。
2. **加权中位数 CI 极端不对称 = bootstrap bug** —— 证伪（R23 已裁决，本轮复核同意）：次序统计量 bootstrap 的内在离散性；5/5 点估计落在 CI 内。
3. **排除限 0.0899/0.0939/0.1044 错误 / 0.09 低估** —— 证伪：正文 L201 已用 full precision 给出 0.0897/0.0937/0.1047（取整一致）并明确区分 MDE/排除限/post-hoc power。
4. **MRlap "6/10 显著"矛盾** —— 证伪：deposit 中 9/10 的 p_difference<0.05，其中 3 对低于 SE 数学下界，9−3=6，与正文一致。
5. **共定位 0/31（膝 OA）与 9/31（骨折）计数错误** —— 证伪：`AUDIT_105_coloc_threshold.json`（max 0.7994、6 个 PP.H3≥0.8、中位 0.0052）与 `coloc_screen_fracture_all_loci.csv`（前 9 行 PP4≥0.83）均吻合。
6. **F2 条件 F "every <4" 与 deposit 冲突** —— 证伪：`L8_F2_conditional_F_recomputed.json` 最高 Sanderson F=5.97（HSM2）、5.56（HSM10），全部 <10；正文 L101 已改为"F<10 in every estimable mode (below 4 in most)"。
7. **身高衰减点估计本身算错** —— 证伪：从 `mvmr_height_main.csv` 重算 19.06/14.60/27.62/13.47/33.24%，与 Table S9 逐位吻合。问题在其**不确定度**（S1），不在点值。
8. **阳性对照 Egger 截距 0.558 本身错** —— 证伪：`docs/08:67` 的 0.558 与 deposit 一致；只有 L69 的 0.810 错配（S2）。
9. **OA_knee h² 三个 K 约定（0.0964/0.096/0.12）互相矛盾** —— 证伪：`P1_4_K_bootstrap.json:21-25`、`oa_h2_liability.csv`、`docs/08:157` 分别对应 GWAS case-fraction、截距换算取整、人群患病率，已充分区分。
10. **数字多重集被本轮审计破坏** —— 证伪：本轮只写 `code/output/r24_stat_evidence.md`，未触碰稿件；基线 md5 与 HEAD 均未变。

---

## (d) 建议移入补表的数字（**不要**把新阿拉伯数字写进正文）

正文已接近字数上限（body 3987/4000），且新增阿拉伯数字会破坏锁定的 3965 多重集。以下为"若修则只进补表/只改文本"的建议：

| 建议内容 | 去处 | 备注 |
|---|---|---|
| 身高衰减的 delta-method 95% CI（S1 五对区间） | `Table_S10_mvmr_height.md` / S17 新子节 | 正文 `docs/08:81` 的"interval not quantified"需改为指向补表（纯文字，不增数字） |
| F1 协方差校正 z≈1.2–1.3、SE≈0.014–0.015 及 ρ≈0.50 | `Table_S27_hip_oa_replication.md` | 正文 `docs/08:318` 只需把"independent-outcome approximation"改为"approximation; covariance-aware range in S27"（不增数字） |
| 共定位 `N_oa_needed` 的中位数 3.5×10⁷ 与全部分布 | `Table_S8_colocalisation.md` / S8 图注 | 正文 `docs/08:79` 的"~4×10⁶"改为"lower bound at the strongest locus; full distribution in S8"（不增数字） |
| MRlap 移植假设与 3/10 SE-floor 违反的明细 | `Table_S33_review_remediation.md` | 正文已写"sensitivity bound"，只需补一句"relative-displacement transfer; see S33"（不增数字） |
| `rg_h2.csv` 三个占位 N（BMD 400,000 / fracture 400,000 / OA_selfrep 350,000）及各自 1/N 换算 | `RG_H2_SCALE_README.md`（改错） | 该 README 是 deposit 文件，不计入稿件字数；**修正 0.3479 → 0.3928 的错算** |
| `AUDIT_170_from_scratch.json` 的尺度注记（×3.38872） | 该文件内加 `scale` 键 | deposit 文件；不改变任何稿件数字 |

**明确不建议**：把上述任何数值新增到 `docs/08` 正文；`docs/08:69` 的 0.810 应直接替换为 0.558（等位数替换，不破坏多重集）；`docs/Supplementary/01_predictions_and_falsification.md:84-95` 的 X1 块应删除或改写为非数字表述，与同文件 `:141-170` 一致。

---

## 总裁决

未发现新的 P0（无 desk-reject 级统计硬伤，Table 2 全链路重算无误）。但发现 **3 项 P1**（S1 头条分解的不确定性被隐藏且其 CI 覆盖 0；S2 Results 数字错配；S3 补充登记册 F1/P6 判决自相矛盾）与 **6 项 P2**（S4–S9）。其中 S1 与 S3 是"上一轮整改只改前端、未改末端/未把新证据带入正文"的典型，建议投稿前处理；S2 是 30 秒可核实的数字错误，必须修。
