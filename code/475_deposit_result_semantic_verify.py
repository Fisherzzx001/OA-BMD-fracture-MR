#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
code/475 - DEPOSIT RESULT-SEMANTIC INVARIANT verification (read-only).

第十五轮 docs/158 P1-1 的门禁固化：把"通用更正不变量"从补表层 (code/469)
推广到 deposit 机器可读结果层 (code/output/**/*.json)。

四类断言：
  A. verdict 语义：任何 deposited JSON 的 verdict/conclusion/decision/outcome 字段
     不得含已明令删除的裁决串 (F1 PASSES / P6 restored / ...)；final F1 JSON
     必须含 "so P6 fails" 且与预注册判据 "positive AND >= knee" 对齐。
  B. F1 双 JSON 统计量版本唯一：wmedian.beta 与 ivw_random.se 相等；
     per_snp 携带 superseded 标记；无 tau2=0 与 Q>>df 自相矛盾残留。
  C. deposit 与稿件对齐：稿件 so P6 fails、positive AND ≥ knee 仍在四载体；
     S27 已报 F1 值 (β/SE/OR/CI/p) 与 final JSON 一致（读数字，不写）。
  D. 负向自检：对整改前 git HEAD 快照 / 构造的旧 verdict，检测器必须 FIRE，
     防止空集假绿。

Run: python3 code/475_deposit_result_semantic_verify.py   (exit 0 = all PASS)
"""
import os, re, sys, glob, json, subprocess, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(rel): return os.path.join(ROOT, rel)

MD     = P("docs/08_投稿稿_OA_BMD_fracture.md")
MIRROR = P("Manuscript_Ready/01_Manuscript.md")
DOCX   = [P("submission_package/Manuscript.docx"),
          P("submission_package/Submission_MainText.docx")]
FJ     = P("code/output/genetics/L7_F1_hip_oa_final.json")
PJ     = P("code/output/genetics/L7_F1_per_snp_values.json")
C192   = P("code/192_l7_f1_final_adjudication.py")

BAD_MARKERS = ["F1 PASSES", "P6 restored", "P6 passes", "restored by F1",
               "P6 is restored", "P6 PASSES", "within the magnitude band spanned"]
VERDICT_KEYS = ("verdict", "conclusion", "decision", "outcome", "verdict_text")

PASS = FAIL = 0
def ck(cond, label, extra=""):
    global PASS, FAIL
    if cond: PASS += 1; print(f"  PASS  {label}")
    else: FAIL += 1; print(f"  FAIL  {label}  {extra}")

def read(p): return open(p, encoding="utf-8", errors="replace").read()
def docx_text(p):
    z = zipfile.ZipFile(p); xml = z.read("word/document.xml").decode("utf-8", "replace"); z.close()
    return re.sub(r"<[^>]+>", "", xml)

def walk_strings(obj):
    """递归产出 (json_pointer, str_value)：所有字符串叶子。"""
    out = []
    def rec(o, path):
        if isinstance(o, dict):
            for k, v in o.items(): rec(v, path + "/" + k)
        elif isinstance(o, list):
            for i, v in enumerate(o): rec(v, path + f"/{i}")
        elif isinstance(o, str): out.append((path, o))
    rec(obj, "")
    return out

def verdict_strings(obj):
    """只取 verdict/conclusion/decision/outcome 类字段的字符串值（含嵌套）。"""
    out = []
    def rec(o, path=""):
        if isinstance(o, dict):
            for k, v in o.items():
                np = path + "/" + k
                if k.lower() in VERDICT_KEYS and isinstance(v, str): out.append((np, v))
                rec(v, np)
        elif isinstance(o, list):
            for i, v in enumerate(o): rec(v, path + f"/{i}")
    rec(obj)
    return out

def bad_hits(obj):
    hits = []
    for path, s in verdict_strings(obj):
        for m in BAD_MARKERS:
            if m in s: hits.append((path, m, s[:80]))
    return hits

def main():
    print("=" * 78)
    print("code/475 — DEPOSIT RESULT-SEMANTIC INVARIANT")
    print("=" * 78)

    fj = json.load(open(FJ, encoding="utf-8"))
    pj = json.load(open(PJ, encoding="utf-8"))

    # ---------- A. verdict 语义 ----------
    print("\n[A. deposited verdict semantics]")
    all_json = sorted(glob.glob(P("code/output/**/*.json"), recursive=True))
    ck(len(all_json) >= 20, f"A0 deposit JSON corpus discovered (n={len(all_json)})")
    total_bad = []
    for jf in all_json:
        try: obj = json.load(open(jf, encoding="utf-8"))
        except Exception: continue
        for h in bad_hits(obj): total_bad.append((os.path.relpath(jf, ROOT),) + h)
    ck(not total_bad, "A1 no bad verdict marker in ANY deposited JSON", total_bad[:5])

    v = fj["adjudication"]["verdict"]
    ck("P6 is unresolved" in v, "A2 final F1 verdict records P6 unresolved", v[:90])
    ck("positive AND >= knee" in v or ("positive" in v and ">= knee" in v),
       "A3 final F1 verdict cites preregister conjunctive criterion", v[:90])
    ck("P6 is unresolved" in read(C192), "A4 generator code/192 carries the R22 verdict")
    ck("F1 PASSES" not in read(C192), "A5 generator code/192 free of old PASS string")

    # ---------- B. F1 双 JSON 版本唯一 ----------
    print("\n[B. F1 dual-JSON statistic version uniqueness]")
    w_f = fj["hip"]["wmedian"]["beta"]; w_p = pj["F1"]["wmedian"]["beta"]
    s_f = fj["hip"]["ivw_random"]["se"]; s_p = pj["F1"]["ivw_random"]["se"]
    ck(abs(w_f - w_p) < 1e-12, "B1 wmedian.beta identical across two JSON", f"{w_f:.6f} vs {w_p:.6f}")
    ck(abs(s_f - s_p) < 1e-12, "B2 ivw_random.se identical across two JSON", f"{s_f:.6f} vs {s_p:.6f}")
    ck(pj.get("_reconciliation", {}).get("status") == "superseded_by_L7_F1_hip_oa_final.json",
       "B3 per_snp JSON carries superseded marker")
    ck(abs(w_p - 0.095624) < 1e-3, "B4 wmedian uses authoritative final value (not 0.1578)", w_p)
    Q, df = fj["hip"]["Q"], fj["hip"]["Q_df"]
    ck(Q > 3 * df and s_f > 1.5 * fj["hip"]["ivw_fixed"]["se"],
       "B5 random SE reflects Q>>df (no tau2=0 contradiction)", f"Q/df={Q/df:.2f}")
    ck(abs(pj["F1"]["ivw_random"]["tau2"] - Q/df) < 1e-9 or
       ("_convention" in pj["F1"]["ivw_random"]),
       "B6 per_snp random-effects convention annotated")

    # ---------- C. deposit 与稿件对齐（读数字，不写） ----------
    print("\n[C. deposit <-> manuscript alignment]")
    md = read(MD); mir = read(MIRROR)
    carriers = [("md", md), ("mirror", mir)] + [(os.path.basename(p), docx_text(p)) for p in DOCX]
    for nm, t in carriers:
        ck("so P6 is unresolved" in t, f"C1 [{nm}] manuscript records P6 unresolved")
        # docx 剥离补表块，只含正文小写 "positive and ≥ knee"（md 大写版在 S27 补表 Decision L312）；
        # 故此处大小写不敏感匹配，两载体任一形态均应命中。
        tl = t.lower()
        ck("positive and ≥ knee" in tl or "positive and >= knee" in tl,
           f"C2 [{nm}] manuscript cites prereg criterion (case-insensitive)")
    hip = fj["hip"]["ivw_fixed"]
    ck(abs(hip["beta"] - 0.0968837) < 1e-5 and abs(hip["se"] - 0.0156893) < 1e-5,
       "C3 final JSON hip IVW beta/SE match reported S27", f"{hip['beta']:.6f}/{hip['se']:.6f}")
    ck(abs(hip["OR"] - 1.10173) < 1e-4 and abs(hip["lo"] - 1.06837) < 1e-4 and abs(hip["hi"] - 1.13614) < 1e-4,
       "C4 final JSON hip OR/CI match reported S27")
    ck(f"β=+0.097" in md and "1.068–1.136" in md,
       "C5 manuscript S27 reported values retained")
    # Round-19 P1-C: machine-readable layer must reject physically invalid R2.
    for side in ("hip", "knee"):
        re_, ro_ = fj[side]["R2_exposure"], fj[side]["R2_outcome"]
        ck(0.0 <= re_ <= 1.0 and 0.0 <= ro_ <= 1.0,
           f"C6 [{side}] F1 deposit R2 values lie in [0,1]", f"{re_:.4f}/{ro_:.4f}")

    # ---------- D. 负向自检（检测器活着） ----------
    print("\n[D. negative self-tests — detectors must FIRE on old states]")
    old_verdict = ("F1 PASSES (conjunctive): hip effect positive and magnitude statistically "
                   "indistinguishable from knee; hip is 24% ABOVE knee")
    ck(bad_hits({"adjudication": {"verdict": old_verdict}}),
       "D1 detector FIRES on old F1 PASSES verdict")
    ck(not bad_hits(fj), "D2 detector SILENT on current final F1 JSON")
    probe = {"x": {"conclusion": "P6 restored by F1"}}
    ck(bad_hits(probe), "D3 detector FIRES on embedded 'P6 restored' conclusion")
    ck(any(k in VERDICT_KEYS for k in ["verdict", "conclusion"]), "D4 verdict-key set non-empty")
    # 非空洞证明：遍历 git 历史，找到最后一个仍带旧 verdict 的提交（整改前状态），
    # 对那个快照检测器必须 FIRE。固定 HEAD^ 会在本轮第二次提交后指向已整改版本而假 FAIL。
    pre_fired = False
    pre_used = None
    try:
        commits = subprocess.check_output(
            ["git", "log", "--format=%H", "--", "code/output/genetics/L7_F1_hip_oa_final.json"],
            cwd=ROOT, stderr=subprocess.DEVNULL).decode("utf-8").split()
        for csha in commits:
            blob = subprocess.check_output(
                ["git", "show", f"{csha}:code/output/genetics/L7_F1_hip_oa_final.json"],
                cwd=ROOT, stderr=subprocess.DEVNULL).decode("utf-8")
            try: obj = json.loads(blob)
            except Exception: continue
            if bad_hits(obj):
                pre_fired = True; pre_used = csha[:8]; break
    except Exception as e:
        print(f"  INFO  git-history probe unavailable ({type(e).__name__})")
    ck(pre_fired, "D5 detector FIRES on pre-remediation git snapshot (non-vacuous)",
       f"pre_remed_commit={pre_used}")

    # ---- E. R20 P1-1: MRlap p_difference triangle-bound audit is disclosed ----
    print("\n[E. R20 MRlap p_floor audit — honest disclosure of an invalid deposit statistic]")
    audit_path = P("code/output/mrlap_p_floor_audit.json")
    ck(os.path.isfile(audit_path), "E1 mrlap_p_floor_audit.json deposited")
    if os.path.isfile(audit_path):
        aud = json.load(open(audit_path, encoding="utf-8"))
        ck(aud.get("n_pairs") == 10, "E2 audit covers all 10 pairs")
        ck(aud.get("n_violations") == 3, "E3 audit records exactly 3 triangle-bound violations")
        viol = [x for x in aud.get("pairs", []) if x.get("violates")]
        # independently re-derive the floor from the deposited CSV, do not trust JSON
        import csv as _csv
        from statistics import NormalDist as _ND
        z = _ND()
        recomputed = 0
        with open(P("code/output/mrlap_overlap_results.csv"), newline="") as f:
            for r in _csv.DictReader(f):
                try:
                    d = abs(float(r["corrected_effect"]) - float(r["observed_effect"]))
                    so = float(r["observed_effect_se"]); sc = float(r["corrected_effect_se"])
                    p = float(r["p_difference"])
                except (ValueError, KeyError):
                    continue
                mn = abs(sc - so)
                pf = 0.0 if mn <= 0 else 2 * (1 - z.cdf(d / mn))
                if p < pf:
                    recomputed += 1
        ck(recomputed == 3, "E4 independent CSV re-derivation finds 3 violations",
           f"recomputed={recomputed}")
        ck(len(viol) == recomputed, "E5 audit JSON matches independent re-derivation")
    src = read(MD)
    ck("were p<0.05 for 6/10 pairs" in src,
       "E6 manuscript downgrades the difference to 6/10")
    ck("the observed-versus-corrected difference was nominally significant at 6/10 pairs, excluding three below the SE bound" in src,
       "E7 Figure 5 legend downgrades the difference claim")
    ck("difference is significant for 9/10 pairs" not in src and
       "difference 9/10, p<0.05 unstable" not in src,
       "E8 old 'difference significant for 9/10' claim is GONE")

    print("\n[F. R21 oa_h2_liability column naming — direction must match the label]")
    h2p = P("code/output/genetics/oa_h2_liability.csv")
    ck(os.path.isfile(h2p), "F0 oa_h2_liability.csv deposited")
    if os.path.isfile(h2p):
        rows = [r.split(",") for r in read(h2p).strip().splitlines()]
        head, body = rows[0], rows[1:]
        ck("h2_liab_atK0.08" in head and "h2_liab_atK0.30" in head,
           "F1 K-indexed column names present (label states the K, not a ranking)",
           ",".join(head))
        ck(all(("min(" not in h) and ("max(" not in h) for h in head),
           "F2 no min/max naming survives — h2_liab rises as K falls, so min/max read backwards",
           ",".join(head))
        i08, ip, i30 = (head.index("h2_liab_atK0.08"), head.index("h2_liab_primary"),
                        head.index("h2_liab_atK0.30"))
        ok = all(float(r[i08]) > float(r[ip]) > float(r[i30]) for r in body)
        ck(ok, "F3 every row obeys K=0.08 > primary > K=0.30 (direction of the transform)",
           str([(r[0], r[i08], r[ip], r[i30]) for r in body][:1]))

    print("\n" + "=" * 78)
    print(f"TOTAL: {PASS} PASS / {FAIL} FAIL")
    print("VERDICT:", "DEPOSIT SEMANTICS CONSISTENT" if FAIL == 0 else "FAILURES PRESENT")
    return 0 if FAIL == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
