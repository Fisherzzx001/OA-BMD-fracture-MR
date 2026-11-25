# -*- coding: utf-8 -*-
"""R20 authorized remediation: full-scan -> staged -> pre-assert -> atomic write.

Scope (10 P1 + selected P2), all word/digit-neutral on the counted zones:
  P1-1  MRlap difference p downgraded (L55 counted, L119 legend) + deposit audit
  P1-2  F2 conditional-F wording (L101 counted, L410/L412 legend)
  P1-3  S31 directionally-protective removed (L239 legend)
  P1-4  preprint title unified to source (01 + 02)
  P1-5  cover causal claim -> associated/nominal (cover dual)
  P1-6  docx title duplicate -- FIXED IN GENERATORS (P1-6 generator edit already landed)
  P1-7  docs/118 F1/F3/F10 status aligned
  P1-8  CRediT Funding-acquisition ticks removed (docs/08 table)
  P1-9  cover BMI-mediation aligned to "not BMI-mediated" (cover dual + preprint)
  P1-10 preprint OSF N-reconstruction wording aligned to scale ruling
  P2-8  cover date + Steiger "confirmed" downgrade (cover dual)

Run:  python code/489_r20_remediation.py            (dry-run)
      APPLY=1 python code/489_r20_remediation.py    (atomic write)
"""
import os, sys, re
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = os.environ.get("APPLY") == "1"

def P(rel): return os.path.join(ROOT, rel)
def read(rel): return open(P(rel), encoding="utf-8").read()

def nums(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    return Counter(re.findall(r"\d+\.?\d*", s))

def wlike(s): return len([t for t in s.split() if re.search(r"[^\W_]", t, re.UNICODE)])
def narrow(s): return len(re.findall(r"[A-Za-z][A-Za-z0-9'\-]*", s))

MD = "docs/08_投稿稿_OA_BMD_fracture.md"
MIRROR = "Manuscript_Ready/01_Manuscript.md"
COVER_A = "docs/cover_letter_OAC.md"
COVER_B = "Manuscript_Ready/02_Cover_letter.md"
PRE01 = "preprint_package/01_medRxiv_标题页与必填声明.md"
PRE02 = "preprint_package/02_OSF预注册_PREREG.md"
REG = "docs/118_OSF预注册_OA_BMD_fracture.md"
R19C = "code/r19_canon.py"
README = "README.md"

TRUE_TITLE = "Genetically higher BMD is associated with higher knee-osteoarthritis risk yet lower fracture risk: pleiotropy-aware Mendelian-randomisation evidence"

# ---- replacements keyed by carrier; each is (old, new, required_occurrences) ----
MD_EDITS = [
    # P1-1 counted body (word/digit neutral, in r20_canon)
    ("observed-versus-corrected difference p<0.05 for 9/10",
     "observed-versus-corrected difference 9/10, p<0.05 unstable", 1),
    # P1-2 counted body (word/digit neutral, in r20_canon)
    ("conditional F below 4 in all but one mode",
     "conditional F below 4 in most of the modes", 1),
    # P1-1 legend Figure 5 (digit neutral)
    ("the observed-versus-corrected difference is significant for 9/10 pairs",
     "the observed-versus-corrected difference was nominally significant at 9/10 pairs but unstable under the SE bound", 1),
    # P1-2 legend S28 Part B (digit neutral)
    ("the two best-powered modes (HSM8, HSM10, n=5 and 4 with the largest instrument-correlation F) are both clearly positive and significant (p=0.0013 and 3.4e-06)",
     "the modes with the largest instrument-correlation F (HSM8, HSM10, n=5 and 4) were numerically positive (p=0.0013 and 3.4e-06), but under the recomputed Sanderson conditional F they are weak and non-informative for direction", 1),
    # P1-3 legend S31 (digit neutral)
    ("BMD shows a directionally protective estimate (θ_BMD|OA β=−0.223, 95% CI −0.394 to −0.051; OR 0.80 per SD higher BMD) that is direction-consistent with, but not magnitude-matched to, the univariate positive control and is not credibly instrumented (see conditional-F diagnostic).",
     "BMD shows a numerically negative estimate (θ_BMD|OA β=−0.223, 95% CI −0.394 to −0.051; OR 0.80 per SD higher BMD) that is uninterpretable under weak conditional instruments and is not credibly instrumented (see the deposited conditional-F diagnostic); the interval is shown only for transparency and is not used for inference.", 1),
    # P1-8 CRediT: remove Funding-acquisition tick (cell 5) for both authors.
    # Funding is None (L596); ticking acquisition is a hard self-contradiction.
    ("| Huricha Bao¹*   |         ✓         |               |                 |          ✓          |               |      ✓      |            ✓           |           |          |      ✓      |            |               |                          |              ✓             |",
     "| Huricha Bao¹*   |         ✓         |               |                 |                     |               |      ✓      |            ✓           |           |          |      ✓      |            |               |                          |              ✓             |", 1),
    ("| Qiuyan Jiang²*  |         ✓         |               |                 |          ✓          |               |      ✓      |            ✓           |           |          |      ✓      |            |               |                          |              ✓             |",
     "| Qiuyan Jiang²*  |         ✓         |               |                 |                     |               |      ✓      |            ✓           |           |          |      ✓      |            |               |                          |              ✓             |", 1),
]

COVER_EDITS = [
    # P1-5 causal claim downgrade
    ("2. On pleiotropy-robust MR, genetically higher BMD raises knee-OA risk (β +0.058 to +0.095 per SD; p_IVW ≤ 6.4×10⁻⁴) while protecting against fracture (OR 1.40 per SD lower BMD; p = 3.7×10⁻⁵¹).",
     "2. On pleiotropy-aware MR, genetically higher BMD was associated with higher knee-OA risk (β +0.058 to +0.095 per SD; 2/5 nominal under random effects, family-wise unconfirmed) while protecting against fracture (OR 1.40 per SD lower BMD; p = 3.7×10⁻⁵¹).", 1),
    # P1-9 BMI mediation alignment
    ("The height-independent residual may therefore still contain a BMI-mediated component.",
     "In the secondary BMI-conditioned MVMR (Table S16) the height-independent residual was not BMI-mediated.", 1),
    # P2-8 Steiger over-certainty
    ("directionality was confirmed by the Steiger test (Supplementary Table S13).",
     "directionality was assessed with a Steiger-directionality check (Supplementary Table S13).", 1),
    # P2-8 date
    ("**Date:** 21 October 2026", "**Date:** 25 November 2026", 1),
]

PRE01_EDITS = [
    ("Bone Mineral Density and Osteoarthritis Share Genetic Architecture but Not Causal Pathways to Fracture: A Cross-Trait Analysis of 13 Skeletal Phenotypes",
     TRUE_TITLE, 1),
]

PRE02_EDITS = [
    ("Genetic architecture and causal direction of the osteoarthritis–bone mineral density–fracture triangle: a cross-trait LDSC and two-sample Mendelian randomisation study of 13 skeletal phenotypes",
     TRUE_TITLE, 1),
    # P1-10: N-reconstruction wording -> scale ruling
    ("5. **效应量标度重构**：munge 数据仅含 Z/N/MAF，按 SE=1/√(N·2p(1−p))、β=Z·SE 重构。**N 标度校验为预注册时已知的必要步骤**（见 §7 偏差说明）。",
     "5. **效应量标度口径**：暴露侧 BMD 的 ×3.543 N-reconstruction 从未应用（deposited β 与独立 GEFOS 的中位比为 0.79）；OA 结局侧 3.389 为 case-control→log-OR 换算、已应用于 OA-outcome β/SE。两者语义不同，不得合并（见 §7 尺度裁定）。", 1),
    ("1. **N 标度校正在分析过程中发现并实施**：BMD munge 文件携带占位 N=400,000，真实逐部位 N 为 30,449–32,017（GWAS Catalog 已核验）。重构 β 因此被低估 √(N真/400,000) 倍（≈3.54×），已统一校正（对 headline OR 的影响 <0.3%；lumbar 最大 2.3%）。该校正只改变效应量绝对值，z/p/方向/显著性为 N 不变量。",
     "1. **尺度裁定（与定稿一致）**：BMD 暴露侧占位 N 不等于 deposited β 的标度；variant-level 对 GEFOS 检验显示中位 β 比 0.79（IQR 0.67–0.85），故排除 ×3.543 N-reconstruction 的实施——它从未施加于任何 β/SE/p/OR/CI。OA 结局侧 3.389（K=0.0964）是病例对照→log-OR 换算，已应用且独立于此。方向、p 与显著性不受该裁定影响。", 1),
]

REG_EDITS = [
    # P1-7 F1 status
    ("| **F1** Site pathway dominance | Repeat the ten-site design with **hip OA** as outcome. | If hip-OA effect is positive **and ≥ knee effect** → P6 fails. | **Registered extension** (prospective; needs hip-OA GWAS). |",
     "| **F1** Site pathway dominance | Repeat the ten-site design with **hip OA** as outcome. | If hip-OA effect is positive **and ≥ knee effect** → P6 fails. | **Executed** (retrospectively declared; hip-OA GWAS GCST90566798); falsification condition met, P6 fails. |", 1),
    # F3 status (distinguished by its GCP-billing clause)
    ("anonymous download impossible regardless of network (needs GCP billing, ~$0.05-0.36 for 2.4 GB). Not performed. |",
     "anonymous download impossible regardless of network (needs GCP billing, ~$0.05-0.36 for 2.4 GB). Not performed (tissue-eQTL weights unavailable); see §7b surrogate arms. |", 1),
    # F10 status
    ("Not performed. |\n\n## 7b.", "Not performed as registered cross-ancestry replication; an ancestry-composition robustness proxy was executed (S32). |\n\n## 7b.", 1),
]

README_EDITS = [
    ("  - Effect-scale reconstruction (placeholder N=400,000 → true ≈31,873; ×0.2823)",
     "  - BMD exposure on deposited per-SD scale (no N-reconstruction applied); OA-outcome log-OR conversion applied", 1),
    ("- `docs/08_投稿稿_OA_BMD_fracture.md` — the OAC-compliant full-length manuscript (IMRaD body 2,359 words; abstract 207 words; 5 Highlights).",
     "- `docs/08_投稿稿_OA_BMD_fracture.md` — the OAC-compliant full-length manuscript (IMRaD body 3,994 words; abstract 344 words; 5 Highlights).", 1),
]

R19C_EDITS = [
    ("at 3776 / 344 / 3994.  Idempotent: safe before and after the R19 commit.",
     "at 3776 / 344 / 3994 (counted-zone text tokens); the narrow regex that excludes numeric-only tokens yields 3761.  Idempotent: safe before and after the R19 commit.", 1),
]

CARRIERS = [
    (MD, MD_EDITS, True),
    (COVER_A, COVER_EDITS, False),
    (COVER_B, COVER_EDITS, False),
    (PRE01, PRE01_EDITS, False),
    (PRE02, PRE02_EDITS, False),
    (REG, REG_EDITS, False),
    (README, README_EDITS, False),
    (R19C, R19C_EDITS, False),
]

def main():
    print("=== R20 remediation", "APPLY" if APPLY else "DRY-RUN", "===")
    # ---- pre-scan: load all carriers, assert occurrences ----
    staged = {}
    for rel, edits, check_inv in CARRIERS:
        t = read(rel)
        for old, new, n in edits:
            c = t.count(old)
            if c != n:
                print(f"  FAIL occurrence {rel}: expected {n}, found {c} for {old[:52]!r}")
                sys.exit(2)
            if new in t:
                print(f"  NOTE already-landed marker in {rel}: {new[:52]!r}")
            t = t.replace(old, new)
        staged[rel] = t

    # ---- mirror: source byte-identical ----
    if staged[MD] != staged.get(MIRROR, read(MIRROR)):
        # mirror must become byte-identical to the remediated source
        staged[MIRROR] = staged[MD]

    # ---- invariants: multiset over FULL text; words over COUNTED ZONES only ----
    def counted_zones(t):
        ai = t.find("**Objective.**"); ci = t.find("**Conclusions.**", ai)
        tail = t[ci:]; em = re.search(r"\n---", tail)
        ae = ci + (em.start() if em else len(tail))
        leg = t.find("## Figure legends")
        abstract = t[ai:ae]
        body = "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
        return abstract, body

    src0 = read(MD); src1 = staged[MD]
    ck_nums = nums(src0) == nums(src1)                       # full-text digit multiset
    a0, b0 = counted_zones(src0); a1, b1 = counted_zones(src1)
    ck_wlike = wlike(a1) == wlike(a0) and wlike(b1) == wlike(b0)
    ck_narrow = narrow(a1) == narrow(a0) and narrow(b1) == narrow(b0)
    ck_910 = src0.count("9/10") == src1.count("9/10")
    print(f"  numeric multiset neutral (full text): {ck_nums} (n={sum(nums(src1).values())})")
    print(f"  counted zones wordlike neutral: {ck_wlike}  narrow neutral: {ck_narrow}")
    print(f"  9/10 count neutral: {ck_910} ({src1.count('9/10')})")
    if not (ck_nums and ck_wlike and ck_narrow and ck_910):
        print("  ABORT: counted-zone invariant violated")
        sys.exit(3)

    # ---- post-scan assertions on staged text ----
    checks = [
        (MD, "observed-versus-corrected difference 9/10, p<0.05 unstable"),
        (MD, "conditional F below 4 in most of the modes"),
        (MD, "nominally significant at 9/10 pairs but unstable under the SE bound"),
        (MD, "numerically positive (p=0.0013 and 3.4e-06), but under the recomputed Sanderson conditional F they are weak"),
        (MD, "numerically negative estimate (θ_BMD|OA β=−0.223"),
        (MD, "BMD shows a directionally protective estimate", False),
        (COVER_A, "family-wise unconfirmed"),
        (COVER_A, "was not BMI-mediated"),
        (COVER_A, "assessed with a Steiger-directionality check"),
        (COVER_A, "**Date:** 25 November 2026"),
        (PRE01, TRUE_TITLE),
        (PRE02, TRUE_TITLE),
        (PRE02, "×3.543 N-reconstruction 从未应用"),
        (MD, "not BMI-mediated"),
        (MD, "| Huricha Bao¹*   |         ✓         |               |                 |                     |", True),
        (MD, "| Qiuyan Jiang²*  |         ✓         |               |                 |                     |", True),
    ]
    for item in checks:
        rel, frag = item[0], item[1]
        want = item[2] if len(item) > 2 else True
        got = frag in staged[rel]
        if got != want:
            print(f"  FAIL post-scan {rel}: {frag[:48]!r} present={got} want={want}")
            sys.exit(4)
    print("  post-scan assertions: OK")

    # ---- atomic write ----
    if APPLY:
        for rel, t in staged.items():
            open(P(rel), "w", encoding="utf-8").write(t)
        print(f"  wrote {len(staged)} files")
    else:
        print(f"  dry-run: {len(staged)} files staged (set APPLY=1 to write)")

if __name__ == "__main__":
    main()
