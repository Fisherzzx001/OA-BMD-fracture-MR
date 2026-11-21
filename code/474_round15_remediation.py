# -*- coding: utf-8 -*-
"""
code/474_round15_remediation.py — 第十五轮 (docs/158) 整改，原子落盘 + 闭环。

整改项：
  P1-1  deposit 结果文件语义诚信：
        (a) code/192 verdict 串 + L7_F1_hip_oa_final.json::adjudication.verdict
            改为与预注册 docs/118 §6 判据对齐的 "so P6 fails"；
        (b) L7_F1_per_snp_values.json 的 ivw_random / wmedian 两个早期实现字段
            统一到 code/192 终值，并加 _reconciliation 标记（数值属早期 bug 残留，
            从未被稿件引用，不动任何已报 β/SE/p/OR/CI）；
        (c) code/191 头部加 DEPOSIT NOTE，防重跑回潮。
  P2-1  r_g=+0.119 的 p/q 标签加 FDR / nominal 限定（零数字增量）。
  P2-2  67–91% 与 BMI 的错误绑定：Highlights L14、摘要结论 L29、正文结论 L101
        三处（报告只列两处，本脚本按全文扫描补齐第三处）。
  P2-3  S25 内嵌表注 + 独立补表双份加 "Δ computed on unrounded means" 零数字说明。
  P2-4  不改（149b 锁定的显示精度差异，记录即可）。

底线：字典化全文一次性扫描 -> 原子落盘 -> 复扫断言 -> 负向自检；
      正文词数 3994/4000、摘要 346/350、Highlights≤85 char、数字 multiset n=3776、
      refs 50、so P6 fails 等锁定串全程中性。

用法：默认 dry-run；APPLY=1 实际写入（并在最后从真源重建两份 docx）。
"""
import os, re, io, sys, json, subprocess, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(rel): return os.path.join(ROOT, rel)

MD   = P("docs/08_投稿稿_OA_BMD_fracture.md")
MIR  = P("Manuscript_Ready/01_Manuscript.md")
S25  = [P("docs/Supplementary/Table_S25_tissue_enrichment.md"),
        P("Manuscript_Ready/Supplementary/Table_S25_tissue_enrichment.md")]
C192 = P("code/192_l7_f1_final_adjudication.py")
C191 = P("code/191_l7_f1_hip_oa_mr.py")
FJ   = P("code/output/genetics/L7_F1_hip_oa_final.json")
PJ   = P("code/output/genetics/L7_F1_per_snp_values.json")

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
    """与 code/148/473 同口径：摘要区 + 正文计词区（剔除表格行、图注以后）。"""
    ai = t.find("**Objective.**"); ci = t.find("**Conclusions.**", ai)
    tail = t[ci:]; em = re.search(r"\n---", tail)
    ae = ci + (em.start() if em else len(tail))
    leg = t.find("## Figure legends")
    body = "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
    return t[ai:ae], body

def replace_exact(text, old, new, expected, label):
    """以 OLD 完整串的精确出现次数驱动；幂等靠 'new 已落地且 old 消失' 保证。"""
    c = text.count(old)
    if c == expected:
        log("APPLY" if APPLY else "DRY", label, f"old_hits={c}")
        return text.replace(old, new)
    if c == 0 and text.count(new) == expected:
        log("SKIP", label, "landed")
        return text
    log("MISS", label, f"old_hits={c} (expected {expected}) new_hits={text.count(new)}")
    return text

# ============================================================
# 1. P1-1 verdict 新串（与 docs/118 §6 "positive AND ≥ knee -> P6 fails" 对齐）
# ============================================================
OLD192 = (
    'verdict = ("F1 PASSES (conjunctive): hip effect positive (p=%.3g) and magnitude statistically "\n'
    '           "indistinguishable from knee (difference z=%.2f, p=%.2f); hip is %.0f%% ABOVE knee, "\n'
    '           "i.e. within the magnitude band spanned by the only prior same-pipeline comparison (Hartley, 27%% below)."\n'
    '           % (h[\'ivw_fixed\'][\'p\'], d / se_indep, p_two(d, se_indep), abs(d / k[\'ivw_fixed\'][\'beta\']) * 100))'
)
NEW192 = (
    'verdict = ("F1 MET its pre-registered falsification condition (hip effect positive AND >= knee): "\n'
    '           "hip effect positive (p=%.3g); hip is %.0f%% ABOVE knee; the conjunctive criterion is met, "\n'
    '           "so P6 fails."\n'
    '           % (h[\'ivw_fixed\'][\'p\'], abs(d / k[\'ivw_fixed\'][\'beta\']) * 100))'
)

OLD191_HEAD = ("# L7 F1/F2 MR analysis: BMD (exposure) -> hip-OA (F1) and knee-OA (validation/independent replication)\n")
NEW191_HEAD = (
    "# L7 F1/F2 MR analysis: BMD (exposure) -> hip-OA (F1) and knee-OA (validation/independent replication)\n"
    "# DEPOSIT NOTE (round 15): this early implementation writes only to the cache path below. Its\n"
    "# delta-method ivw_random (tau2=0) and simple weighted median are SUPERSEDED for the deposited F1\n"
    "# record by code/192 -> L7_F1_hip_oa_final.json; see L7_F1_per_snp_values.json::_reconciliation.\n"
)

BAD_VERDICT_MARKERS = ["F1 PASSES", "P6 restored", "P6 passes", "restored by F1", "P6 is restored"]
def has_bad_verdict(s): return any(m in s for m in BAD_VERDICT_MARKERS)

# ============================================================
# 2. 正文 / 补表文本替换（全部零数字增量）
# ============================================================
TEXT_OPS = [
    # P2-1：同一 r_g 的 p/q 标签限定（数字字面量完全不变）
    ("P2-1a FDR-q label", "r_g=+0.119, q=3.3×10⁻⁹",
     "r_g=+0.119, FDR q=3.3×10⁻⁹", 2, [MD, MIR]),
    ("P2-1b nominal-p label", "r_g=+0.119, p=3.1×10⁻⁹",
     "r_g=+0.119, nominal p=3.1×10⁻⁹", 1, [MD, MIR]),
    # P2-2：Highlights（84->83 char，仍≤85）；摘要结论 +2 词；正文结论 +2 词
    ("P2-2a Highlights BMI binding",
     "Height bounds size pathway to 9.5–33.2%; 67–91% is neither height- nor BMI-mediated.",
     "Height bounds size pathway: 9.5–33.2%; 67–91% height-independent, not BMI-mediated.",
     1, [MD, MIR]),
    ("P2-2b Abstract conclusion BMI binding",
     "67–91% survives height/BMI conditioning as a collider-prone sensitivity bound.",
     "67–91% survives height conditioning; BMI leaves it positive (collider-prone bound).",
     1, [MD, MIR]),
    ("P2-2c Main conclusion BMI binding",
     "67–91% is height-/BMI-independent (collider-prone sensitivity bound)",
     "67–91% is height-independent, not BMI-mediated (collider-prone sensitivity bound)",
     1, [MD, MIR]),
    # P2-3：内嵌 S25 注（零数字措辞，避免破坏 multiset）
    ("P2-3a embedded S25 note",
     "MWW columns are retained unchanged for audit continuity; perm p supersedes them for inference.",
     "MWW columns are retained unchanged for audit continuity; perm p supersedes them for inference. "
     "Enrichment Δ is computed on unrounded means, so recomputing it from the rounded mean columns can "
     "differ in the last tabulated digit.",
     1, [MD, MIR]),
    # P2-3：独立补表双份（Y3 note 末尾，零数字）
    ("P2-3b standalone S25 note",
     "These counts are context for an exploratory diagnostic, not a new confirmatory claim; no reported p value is changed.",
     "These counts are context for an exploratory diagnostic, not a new confirmatory claim; no reported p value is changed. "
     "Enrichment Δ is computed on unrounded means, so recomputing it from the rounded mean columns can "
     "differ in the last tabulated digit.",
     1, S25),
]

# ============================================================
# 3. deposit JSON 操作
# ============================================================
def patch_final_json():
    d = json.load(io.open(FJ, encoding="utf-8"))
    old_v = d["adjudication"]["verdict"]
    p_str = "%.3g" % d["hip"]["ivw_fixed"]["p"]
    ratio = d["adjudication"]["ratio"]
    new_v = ("F1 MET its pre-registered falsification condition (hip effect positive AND >= knee): "
             "hip effect positive (p=%s); hip is %.0f%% ABOVE knee; the conjunctive criterion is met, "
             "so P6 fails." % (p_str, round((ratio - 1.0) * 100)))
    if old_v == new_v:
        log("SKIP", "P1-1 final.json verdict", "landed"); return fj
    if not has_bad_verdict(old_v):
        log("MISS", "P1-1 final.json verdict", f"unexpected current verdict: {old_v[:60]!r}"); return fj
    if has_bad_verdict(new_v):
        log("MISS", "P1-1 final.json verdict", "new verdict still carries bad marker"); return fj
    d["adjudication"]["verdict"] = new_v
    if APPLY:
        json.dump(d, io.open(FJ, "w", encoding="utf-8", newline="\n"), indent=2, ensure_ascii=False)
    log("APPLY" if APPLY else "DRY", "P1-1 final.json verdict", "V new=" + new_v[:70])
    return d

def patch_persnp_json():
    d = json.load(io.open(PJ, encoding="utf-8"))
    fin = json.load(io.open(FJ, encoding="utf-8"))["hip"]
    old_w = d["F1"]["wmedian"]["beta"]
    old_se = d["F1"]["ivw_random"]["se"]
    new_w = fin["wmedian"]["beta"]           # 0.09562399930206139
    new_w_or = fin["wmedian"]["OR"]          # 1.100345255618649
    new_se = fin["ivw_random"]["se"]         # 0.028159456856561998
    q, df = fin["Q"], fin["Q_df"]
    new_tau2 = q / df                        # multiplicative overdispersion 3.221371...
    if abs(old_w - new_w) < 1e-12 and abs(old_se - new_se) < 1e-12 and "_reconciliation" in d:
        log("SKIP", "P1-1 per_snp.json reconcile", "landed"); return pj
    d["F1"]["wmedian"].update(beta=new_w, OR_sd=new_w_or,
        _convention="bootstrap weighted median (10000 draws); authoritative CI in L7_F1_hip_oa_final.json")
    d["F1"]["ivw_random"].update(se=new_se, tau2=new_tau2,
        _convention="multiplicative random effects (Q/df); SE matches L7_F1_hip_oa_final.json")
    d["_reconciliation"] = {
        "status": "superseded_by_L7_F1_hip_oa_final.json",
        "note": ("F1 ivw_random and wmedian fields above were aligned to the authoritative "
                 "final-adjudication values in L7_F1_hip_oa_final.json. The earlier delta-method "
                 "tau2=0 and simple weighted-median beta=0.1578 are superseded. No reported "
                 "manuscript statistic is changed."),
    }
    if APPLY:
        json.dump(d, io.open(PJ, "w", encoding="utf-8", newline="\n"), indent=2, ensure_ascii=False)
    log("APPLY" if APPLY else "DRY", "P1-1 per_snp.json reconcile",
        f"wmedian {old_w:.6f}->{new_w:.6f}; randomSE {old_se:.6f}->{new_se:.6f}; tau2={new_tau2:.6f}")
    return d

# ============================================================
# 4. 主流程
# ============================================================
def main():
    print("=" * 78)
    print("ROUND-15 REMEDIATION — " + ("APPLY" if APPLY else "DRY-RUN"))
    print("=" * 78)

    # 基线：用正文计词区口径（与 148/473 一致），不是全文
    md_raw = read(MD)
    base_abs, base_body = body_zone(md_raw)
    base_bw = words(base_body); base_aw = words(base_abs)
    base_nums = stats_nums(md_raw)
    hl0 = [len(x.strip("- ")) for x in md_raw.split("## Highlights",1)[1].split("**Keywords.**",1)[0].splitlines()
           if x.strip().startswith("- ")]
    print(f"baseline: abstract={base_aw}; body={base_bw}; multiset n={sum(base_nums.values())}; highlights={hl0}")

    # ---- 全文一次性扫描：先汇总所有 OLD 命中 ----
    print("\n[SCAN] full-text target inventory")
    inventory = []
    for label, old, new, exp, targets in TEXT_OPS:
        for p in targets:
            c = read(p).count(old)
            inventory.append((label, os.path.basename(p), c, exp))
            print(f"  {label:38s} {os.path.basename(p)[:32]:32s} old_hits={c}/{exp}")
    for label, src, oldv, exp in [("P1-1 code/192 verdict", C192, OLD192, 1),
                                   ("P1-1 code/191 head note", C191, OLD191_HEAD, 1)]:
        c = read(src).count(oldv)
        print(f"  {label:38s} {os.path.basename(src)[:32]:32s} old_hits={c}/{exp}")

    # ---- 原子落盘：先在内存计算全部结果，再一次性写 ----
    staged = {}
    for path in set([MD, MIR] + S25 + [C191, C192]):
        staged[path] = read(path)
    for label, old, new, exp, targets in TEXT_OPS:
        for p in targets:
            staged[p] = replace_exact(staged[p], old, new, exp, label)
    staged[C192] = replace_exact(staged[C192], OLD192, NEW192, 1, "P1-1 code/192 verdict")
    staged[C191] = replace_exact(staged[C191], OLD191_HEAD, NEW191_HEAD, 1, "P1-1 code/191 deposit note")

    misses = [x for x in LOG if x[0] == "MISS"]
    if misses:
        print("\n[ABORT] scan found MISS targets; no files written:")
        for t, l, e in misses: print("   MISS", l, e)
        return 1

    # JSON patch 在内存计算（dry-run 也返回新态供验真），仅 APPLY 时写盘
    fj_new = patch_final_json()
    pj_new = patch_persnp_json()

    if APPLY:
        for p, s in staged.items(): write(p, s)
        print("\n[APPLY] rebuilding docx from rewritten source of truth ...")
        for b in ["build_submission.py", "build_maintext.py"]:
            r = subprocess.run([sys.executable, P("code/" + b) if os.path.exists(P("code/"+b)) else P(b)],
                               cwd=ROOT, capture_output=True, text=True)
            print(f"   {b}: rc={r.returncode} {r.stdout.strip()[-120:]}")
            if r.returncode != 0:
                print("   STDERR:", r.stderr.strip()[-400:]); return 1

    # ---- 复扫断言 ----
    print("\n[RESCAN] post-apply invariants")
    md = staged[MD] if not APPLY else read(MD)
    mir = staged[MIR] if not APPLY else read(MIR)
    fails = []
    def chk(cond, label, extra=""):
        print(("  PASS  " if cond else "  FAIL  ") + label + ("" if cond else "  " + str(extra)))
        if not cond: fails.append(label)

    chk(md == mir, "R1 md==mirror byte-identical")
    chk(stats_nums(md) == base_nums, "R2 numeric multiset unchanged",
        dict(stats_nums(md) - base_nums))
    abs_new, body_new = body_zone(md)
    aw_new, bw_new = words(abs_new), words(body_new)
    # 摘要 P2-2b 净 +1 词；正文 P2-1a(L65, +1)+P2-1b(+1)+P2-2c(+2)=+4；P2-3 在计词区外零增量
    chk(aw_new == base_aw + 1, "R3a abstract word delta == +1", f"{base_aw}->{aw_new}")
    chk(bw_new == base_bw + 4, "R3b body word delta == +4", f"{base_bw}->{bw_new}")
    chk(aw_new <= 350 and bw_new <= 4000, "R3c word limits respected", f"{aw_new}/350 {bw_new}/4000")
    hl1 = [len(x.strip("- ")) for x in md.split("## Highlights",1)[1].split("**Keywords.**",1)[0].splitlines()
           if x.strip().startswith("- ")]
    chk(all(h <= 85 for h in hl1), "R4 Highlights each <=85 char", hl1)
    chk("so P6 fails" in md and "positive AND ≥ knee" in md, "R5 P6 verdict retained")
    for label, old, new, exp, targets in TEXT_OPS:
        for p in targets:
            t = staged[p]
            # 方向性规则（工作记忆 Z1-Z2 锁定）：old 是 new 前缀时（P2-3），
            # 替换后 old 仍作为 new 的子串命中；此时以 new 出现次数为准判定落地。
            prefix_case = new.startswith(old)
            landed = (t.count(new) == exp) and (prefix_case or t.count(old) == 0)
            chk(landed, f"R6 {label} @ {os.path.basename(p)[:24]}",
                f"old={t.count(old)} new={t.count(new)} prefix={prefix_case}")

    c192 = staged[C192]
    chk(c192.count(NEW192) == 1 and c192.count(OLD192) == 0, "R7 code/192 verdict rewritten")
    chk("so P6 fails" in NEW192, "R8 code/192 verdict aligned with prereg")
    c191 = staged[C191]
    chk(c191.count(NEW191_HEAD) == 1 and "SUPERSEDED" in c191, "R9 code/191 deposit note landed")

    fj = fj_new
    pj = pj_new
    chk("so P6 fails" in fj["adjudication"]["verdict"], "R10 final.json verdict aligned")
    chk(not has_bad_verdict(fj["adjudication"]["verdict"]), "R11 final.json no bad marker")
    chk(abs(pj["F1"]["wmedian"]["beta"] - fj["hip"]["wmedian"]["beta"]) < 1e-12,
        "R12 F1 wmedian unified across both JSON")
    chk(abs(pj["F1"]["ivw_random"]["se"] - fj["hip"]["ivw_random"]["se"]) < 1e-12,
        "R13 F1 random SE unified across both JSON")
    chk(pj.get("_reconciliation", {}).get("status") == "superseded_by_L7_F1_hip_oa_final.json",
        "R14 per_snp.json carries superseded marker")

    # ---- 负向自检：证明检测器活着 ----
    print("\n[NEGATIVE SELF-TEST] detectors must fire on old states")
    chk(has_bad_verdict("F1 PASSES (conjunctive): hip effect positive"), "G1 old verdict detector fires")
    chk(not has_bad_verdict(fj["adjudication"]["verdict"]), "G2 new verdict not flagged")
    chk("neither height- nor BMI-mediated" in md_raw and "neither height- nor BMI-mediated" not in md,
        "G3 old BMI-binding detector fires")
    chk("height-/BMI-independent" in md_raw and "height-/BMI-independent" not in md,
        "G4 old conclusion detector fires")
    chk("r_g=+0.119, p=3.1×10⁻⁹" in md_raw and "r_g=+0.119, p=3.1×10⁻⁹" not in md,
        "G5 old p-label detector fires")

    print("\n" + "=" * 78)
    print(f"RESCAN: {'ALL PASS' if not fails else str(len(fails)) + ' FAILURES'}")
    for f in fails: print("  FAILED:", f)
    print("VERDICT:", "ROUND-15 EDITS LANDED AND VERIFIED" if (APPLY and not fails)
          else ("DRY-RUN OK" if not fails else "FAILURES PRESENT"))
    return 0 if not fails else 1

if __name__ == "__main__":
    sys.exit(main())
