#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""500 · R22 P2 batch (docs/165, 12 items) — atomic remediation.

Scope
-----
P2-1  overlap denominators: all three for knee/self-reported OA in S14,
      endpoint-referenced declared governing; body names the table, no new digits.
P2-2  positive-control weighted median -0.364 -> -0.393 (cross-row mix-up).
P2-3  PP.H4 Wilcoxon p removed from body and Fig S18; archived in S17 as
      descriptive-only with an explicit no-sampling-interpretation warning.
P2-4  I2 inference rewritten (Egger intercept = balanced pleiotropy, I2 inflates SE).
P2-5  BMI attenuation sign fixed ("changed by -3.8% to +45.9%", one strengthened).
P2-6  S9 delta-method uncertainty record + body note "interval not quantified".
P2-7  Table-1 vs S30c h2 usage scope fixed in S30c notes.
P2-8  MRlap raw-scale non-comparability stated in body/S14/deposit README.
P2-9  abstract/conclusion CI envelope relabelled as site-specific CIs.
P2-10 PCA tautology removed; orthogonality retained only as neutral description.
P2-11 weighted-median magnitudes corrected (fell to one-third/two-fifths).
P2-12 cover letter inference claims corrected; stale F1 verdict corrected.

Carriers: docs/08 + byte mirror, both copies of every touched supplement, cover
letter md/mirror, deposit README/JSON, generators, and Figure S18 source.
The script is idempotent: every edit is an exact one-shot replacement; a
second run asserts that the old strings are already absent.
"""
from __future__ import annotations

import io
import json
import math
import os
import csv
import shutil
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def P(rel):
    return os.path.join(ROOT, rel.replace("/", os.sep))


def read(rel):
    with io.open(P(rel), encoding="utf-8", newline="") as f:
        return f.read()


def write(rel, text):
    path = P(rel)
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("[WRITE]", rel)


def apply_one(text, old, new, label, required=True):
    if old == "__APPEND_S14_P2__":
        marker = "**R22 P2-1/P2-8 — symmetric denominators and MRlap scale.**"
        if marker in text:
            print("[SKIP]", label, "(already appended)")
            return text
        print("[APPEND]", label)
        return text.rstrip() + "\n" + new
    n = text.count(old)
    if n == 0:
        if new == "" or (new and new in text):
            print("[SKIP]", label, "(already applied)")
            return text
        if required:
            raise AssertionError(f"{label}: old string absent (already applied?)")
        return text
    if n != 1:
        raise AssertionError(f"{label}: expected 1 occurrence, found {n}")
    print("[EDIT ]", label)
    return text.replace(old, new, 1)


def apply_many(rel, pairs):
    t = read(rel)
    for i, (old, new, label) in enumerate(pairs, 1):
        t = apply_one(t, old, new, f"{rel}#{i} {label}")
    write(rel, t)
    return t


MD = "docs/08_投稿稿_OA_BMD_fracture.md"
MIRROR = "Manuscript_Ready/01_Manuscript.md"

# ---------------------------------------------------------------------------
# 1. Main manuscript (single full-text pass; every replacement uniqueness-checked)
# ---------------------------------------------------------------------------
MD_EDITS = [
    # P2-9 abstract: envelope is not a point-estimate CI
    ("OR 1.060–1.150 per SD (95% CI 1.025–1.135)",
     "OR 1.060–1.150 across sites (site-specific 95% CIs 1.025–1.135)",
     "P2-9 abstract CI envelope"),
    # P2-5 abstract: negative attenuation = strengthening, not attenuation
    ("−3.8% to 45.9% attenuation",
     "−3.8% to +45.9%, one strengthened",
     "P2-5 abstract attenuation sign"),
    # word-neutral / saving compressions to pay for the P2 disclosures
    ("All four contribute sex-combined estimates, so all are sex-averaged;",
     "All are sex-averaged;",
     "compression: sex averaging"),
    ("The reported BMD-exposure MR estimates were computed on the deposited scale and needed no N-reconstruction.",
     "BMD-exposure MR used the deposited scale; no N-reconstruction was needed.",
     "compression: deposited scale"),
    ("Because height and BMI are themselves skeletal-system traits, conditioning on them can act as collider conditioning on the BMD→OA path and induce bias; we therefore read MVMR attenuation as a sensitivity bound on size mediation, not a deconfounded effect.",
     "Because height and BMI are skeletal traits, conditioning may collide on the BMD→OA path; we read MVMR attenuation as a sensitivity bound, not a deconfounded effect.",
     "compression: collider caveat"),
    # P2-1 body: three denominators live in S14; no new digit in the body
    ("Burgess overlap bias is ≤0.7% of the BMD→knee-OA estimate and ≤4.5% of the positive control on the fracture-referenced overlap (≤34% on the BMD-referenced basis; Table S14);",
     "Burgess overlap bias is ≤0.7% of the BMD→knee-OA estimate and ≤4.5% of the positive control on the endpoint-referenced overlap, with all three denominators for both endpoints in Table S14;",
     "P2-1 body denominator symmetry"),
    # P2-8 body: MRlap observed scale is not the Table-2 scale
    ("applied MRlap [21] v0.0.3.3 (default 500-kb pruning; 156 reverse instruments against 69 here) to all ten pairs;",
     "applied MRlap [21] v0.0.3.3 (default 500-kb pruning; 156 reverse instruments against 69 here; observed β on a different scale) to all ten pairs;",
     "P2-8 body scale warning"),
    # P2-10 PCA: orthogonality is a construction property, not a finding
    ("Spectral decomposition resolved two orthogonal axes —",
     "Spectral decomposition resolved two components —",
     "P2-10 results PCA"),
    ("BMD and the two OA definitions occupy two orthogonal genetic dimensions",
     "BMD and the two OA definitions occupy two distinct genetic dimensions",
     "P2-10 discussion PCA"),
    # P2-2 cross-row weighted-median mix-up
    ("weighted median agreed (−0.364)",
     "weighted median agreed (−0.393)",
     "P2-2 weighted median"),
    # P2-4 non sequitur: I2 equality cannot localise heterogeneity
    ("The positive control was comparably heterogeneous (I² 78–83%); its null Egger intercept (p=0.810) supports balanced pleiotropy.",
     "The positive control was comparably heterogeneous (I² 78–83%); its null Egger intercept (p=0.810) supports balanced pleiotropy, so I² inflates the SE rather than the point estimate.",
     "P2-4 I2 inference"),
    # P2-11 magnitude direction
    ("weighted medians matched the IVW sign but shrank ~one-third at arms/legs (legs CI spans zero; S17e)",
     "weighted medians matched the IVW sign but fell to about one-third and two-fifths of IVW at arms/legs (legs CI spans zero; S17e)",
     "P2-11 weighted-median magnitude"),
    # P2-3 remove the frequency-reading p from the body
    (" (median 0.153; unadjusted exploratory paired Wilcoxon one-sided p=0.0043, exact two-sided p=0.0086)",
     " (median 0.153)",
     "P2-3 body Wilcoxon p"),
    # P2-6 point-estimate decomposition has no quoted interval in the body
    ("leaving 67–91% height-independent by point estimate (under random effects only total-body survives, p=0.036)",
     "leaving 67–91% height-independent (point-estimate decomposition; interval not quantified; under random effects only total-body survives, p=0.036)",
     "P2-6 body uncertainty note"),
    # P2-5 body sign
    ("attenuating −3.8% to 45.9% — below",
     "changing by −3.8% to +45.9% (one strengthened) — below",
     "P2-5 body attenuation sign"),
    # further word-neutral/saving compressions
    ("They constitute an interpretive framework, not the central hypothesis of this study.",
     "They are an interpretive framework, not the central hypothesis.",
     "compression: SOS framework"),
    ("The pipeline detected colocalisation where expected: at WNT16, BMD versus fracture gave PP.H4=0.999–1.000.",
     "At WNT16, BMD versus fracture colocalised as expected (PP.H4=0.999–1.000).",
     "compression: WNT16 control"),
    ("orthogonality alone neither establishes nor refutes a single set-point",
     "this separation alone neither establishes nor refutes a single set-point",
     "P2-10 discussion neutrality"),
    # P2-9 conclusion
    ("95% CI 1.025–1.135 across sites",
     "site-specific 95% CIs 1.025–1.135",
     "P2-9 conclusion CI envelope"),
    # figure legends (outside counted zones, still in the byte-locked source)
    ("the two axes are orthogonal, so BMD and OA occupy distinct genetic dimensions; this orthogonality is a descriptive result",
     "the two components separate BMD from OA; this separation is a descriptive result",
     "P2-10 Fig S22 legend"),
    ("but orthogonality alone is neutral about a single set-point",
     "but this separation alone is neutral about a single set-point",
     "P2-10 Fig S23 legend"),
    (" A paired Wilcoxon signed-rank test (exact) gave one-sided p=0.0043 and two-sided p=0.0086, consistent with the instrument set sharing causal variants with bone but not joint under current power.",
     "",
     "P2-3 Fig S18 legend"),
]

md = apply_many(MD, MD_EDITS)
if md != read(MIRROR):
    write(MIRROR, md)
    print("[SYNC] mirror overwritten from md")

# ---------------------------------------------------------------------------
# 2. Supplementary tables (both carriers where a mirror exists)
# ---------------------------------------------------------------------------
S9_NEW = (
    "Under random effects only the total-body site survives at α=0.05 (p=0.036), "
    "so the 67–91% residual is a point-estimate decomposition, not a significance claim. "
    "A diagonal delta-method approximation (the univariable–MVMR covariance is not "
    "deposited) gives uncertainty intervals spanning −61% to +90% under fixed effects "
    "and −121% to +154% under random effects across the five sites; these are "
    "uncertainty diagnostics only, and the tabulated percentages remain point estimates "
    "(code/output/genetics/r23_attenuation_delta_ci.json)."
)
S14_NEW = """

**R22 P2-1/P2-8 — symmetric denominators and MRlap scale.** The endpoint-referenced
overlap fraction governs the reported headline bounds for every pair; the
geometric-mean and exposure-referenced denominators are worst-case diagnostics,
not alternatives used selectively by endpoint. For BMD→OA_knee (endpoint fraction
2.6%) the three Burgess bounds are 0.3–0.7%, 1.9–4.1% (geometric mean 16.2%) and
11.7–25.0% (BMD-referenced 100%); for BMD→OA_selfrep (endpoint fraction 6.9%) they
are 0.8–1.7%, 3.1–6.6% (geometric mean 26.3%) and 11.7–25.0%; for the two fracture
pairs they are 3.4–4.5%, 11.8–12.4% and 34–36% (Table S33 Part A). MRlap inputs are
on its own unstandardised raw-beta scale: its `observed_effect` is 0.29–0.42× the
primary-table β for the seven BMD-exposure pairs and 1.4–8.8× for the three
OA-exposure pairs because MRlap re-clumps and prunes at 500 kb. Only relative
displacement (%) is transported across scales; `observed_effect` must not be read
as the primary-table estimate (deposit README:
`code/output/MR_LAP_SCALE_README.md`).
"""
S17_NEW = (
    "Accordingly the 9/31-versus-0/31 endpoint split is a descriptive count, not "
    "multiplicity-adjusted inference. The archived paired-Wilcoxon statistics "
    "(one-sided 0.0043, exact two-sided 0.0086) are retained only as a descriptive "
    "record: PP.H4 values are locus-specific posteriors rather than sampled "
    "observations, so no sampling null distribution exists and the p values carry "
    "no frequentist interpretation; they are not used in §2/§3 or in any conclusion. "
    "No colocalisation claim is a confirmatory test."
)
S30_NEW = (
    "Usage of the two h² estimates: the rounded-N value in Table 1 is a descriptive "
    "single-trait diagnostic; all r_g estimates (the main matrix and S30) and all MR "
    "estimates use the officially re-munged SNP set and verified N documented in "
    "S30c. Neither h² value enters instrument selection, so the 12% numerical gap "
    "does not propagate into any reported causal estimate."
)

SUPP_EDITS = {
    "Table_S9_mvmr_height.md": [
        ("Under random effects only the total-body site survives at α=0.05 (p=0.036), so the 67–91% residual is a point-estimate decomposition, not a significance claim.",
         S9_NEW, "P2-6 S9 uncertainty record"),
    ],
    "Table_S14_ancestry.md": [
        ("__APPEND_S14_P2__", S14_NEW, "P2-1/P2-8 S14 denominators and scale"),
    ],
    "Table_S17_sensitivity.md": [
        ("Accordingly the 9/31-versus-0/31 endpoint split and its paired Wilcoxon p value (one-sided 0.0043, exact two-sided 0.0086) are unadjusted, exploratory descriptive summaries, not multiplicity-adjusted inference, and are labelled as such in §2/§3. No colocalisation claim is a confirmatory test.",
         S17_NEW, "P2-3 S17 descriptive-only archive"),
        ("Weighted-median point estimates shrink to ~one-third of IVW at arms/legs,",
         "Weighted-median point estimates fall to about one-third (arms) and two-fifths (legs) of IVW,",
         "P2-11 S17 magnitude"),
    ],
    "Table_S30_ldsc_site_rg.md": [
        ("They are distinct regression objects on different SNP sets and software and are not inter-convertible by inverse-N scaling: the implied slopes differ by about 12%, reflecting method and SNP-set choice rather than a data inconsistency.",
         "They are distinct regression objects on different SNP sets and software and are not inter-convertible by inverse-N scaling: the implied slopes differ by about 12%, reflecting method and SNP-set choice rather than a data inconsistency. "
         + S30_NEW, "P2-7 S30c usage scope"),
    ],
}

for fn, edits in SUPP_EDITS.items():
    for base in ("docs/Supplementary", "Manuscript_Ready/Supplementary"):
        rel = f"{base}/{fn}"
        if not os.path.exists(P(rel)):
            raise AssertionError(f"missing supplement carrier: {rel}")
        apply_many(rel, edits)

# ---------------------------------------------------------------------------
# 3. Cover letter (source + mirror; docx rebuilt by code/180 after this script)
# ---------------------------------------------------------------------------
COVER_EDITS = [
    ("no well-powered evidence supports reverse causation or an OA→fracture pathway",
     "did not detect reverse causation or an OA→fracture pathway",
     "P2-12 cover reverse wording"),
    ("In the secondary BMI-conditioned MVMR (Table S16) the height-independent residual was not BMI-mediated. This is stated in the Methods (§2) and Strengths and limitations (§4).",
     "The secondary BMI-conditioned MVMR (Table S16) is reported as a sensitivity bound with random-effects survival at three sites, as stated in the Methods (§2) and Strengths and limitations (§4).",
     "P2-12 cover BMI claim"),
    ("is, to our knowledge, the first MR to report opposing endpoint consequences",
     "is, to our knowledge, among the first MR reports of opposing endpoint consequences",
     "P2-12 cover novelty claim"),
    ("F1 was executed and met its falsification rule,",
     "F1 was executed but its ordering rule was non-discriminating, leaving P6 unresolved,",
     "P2-12 cover stale F1 verdict"),
]
for rel in ("docs/cover_letter_OAC.md", "Manuscript_Ready/02_Cover_letter.md"):
    apply_many(rel, COVER_EDITS)

# ---------------------------------------------------------------------------
# 4. Generators: prevent regeneration from reverting the P2 text
# ---------------------------------------------------------------------------
apply_many("code/151_render_supp_tables.py", [
    ("\"β per 1 SD on the as-deposited scale.\",",
     "\"β per 1 SD on the as-deposited scale. \"\n    \"A diagonal delta-method approximation (covariance not deposited) gives uncertainty \"\n    \"intervals of −61% to +90% (fixed) and −121% to +154% (random) across the five sites; \"\n    \"percentages remain point-estimate decompositions.\",",
     "generator S9 P2-6"),
    ("\"This ancestry mismatch is a primary limitation (§4). The OA_knee percentages are taken from the GWAS \"\n    \"Catalog entry and the originating Nature report of the multi-ancestry meta-analysis.\",",
     "\"This ancestry mismatch is a primary limitation (§4). The OA_knee percentages are taken from the GWAS \"\n    \"Catalog entry and the originating Nature report of the multi-ancestry meta-analysis. \"\n    \"Endpoint-referenced overlap governs the reported bounds; geometric-mean and exposure-referenced \"\n    \"denominators are given for every pair in S14/S33. MRlap's raw observed_effect is on its own scale \"\n    \"(0.29–0.42x the primary-table beta for BMD exposures, 1.4–8.8x for OA exposures); only relative \"\n    \"displacement is transported across scales.\",",
     "generator S14 P2-1/P2-8"),
])
apply_many("code/135_build_manuscript_ready.py", [
    ("(body 3998/4000 words on the Word-compatible count that INCLUDES numerals; abstract 345/350;",
     "(body 3987/4000 words on the Word-compatible count that INCLUDES numerals; abstract 347/350;",
     "generator README word budget"),
])
apply_many("code/263_build_proposed_figs.py", [
    ("    # 计数 + Wilcoxon 放左上空白区（顶部骨折高 PP.H4 条左侧 x<0.8 为空）\n",
     "    # 计数放左上空白区；Wilcoxon p 已移出正文/图件（P2-3，见 Table S17）\n",
     "Fig S18 source comment"),
    ("    w = wilcoxon(c.PP4_BMD_OA, c.PP4_BMD_fracture, alternative=\"two-sided\", method=\"exact\")\n"
     "    wo = wilcoxon(c.PP4_BMD_OA, c.PP4_BMD_fracture, alternative=\"less\", method=\"exact\")\n"
     "    ax.text(0.02, len(c) - 2.6,\n"
     "            \"paired Wilcoxon signed-rank (exact): one-sided p = %.4f, two-sided p = %.4f\"\n"
     "            % (wo.pvalue, w.pvalue), fontsize=7.5, ha=\"left\", color=OI[\"black\"],\n"
     "            bbox=dict(facecolor=\"white\", alpha=0.85, edgecolor=\"none\", pad=2.0))\n",
     "",
     "Fig S18 source Wilcoxon removal"),
    ("    print(\"[NEW-B-31] kneeOA %d/31, fracture %d/31, Wilcoxon one-sided p=%.4f\"\n"
     "          % (n_oa, n_fx, wo.pvalue))\n",
     "    print(\"[NEW-B-31] kneeOA %d/31, fracture %d/31 (Wilcoxon p archived in S17 only)\"\n"
     "          % (n_oa, n_fx))\n",
     "Fig S18 source print"),
])

# ---------------------------------------------------------------------------
# 5. Deposits required by P2-6 / P2-8
# ---------------------------------------------------------------------------
height_rows = [r for r in csv.DictReader(open(P("code/output/genetics/mvmr_height_main.csv")))
               if r["spec"] == "EUR|n_h=100" and "OA_knee" in r["outcome"]]
assert len(height_rows) == 5
delta = []
for r in height_rows:
    u, su = float(r["ref_uni_beta"]), float(r["ref_uni_se"])
    m = float(r["mvmr_beta"])
    item = {"exposure": r["exposure"], "outcome": r["outcome"],
            "attenuation_point_pct": round(100.0 * (1.0 - m / u), 2)}
    for tag, se_key in (("fixed", "mvmr_se"), ("random", "mvmr_se_re")):
        s = float(r[se_key])
        a = 100.0 * (1.0 - m / u)
        v = (100.0 * m / (u * u)) ** 2 * su * su + (100.0 / u) ** 2 * s * s
        half = 1.96 * math.sqrt(v)
        item[f"delta_ci_{tag}"] = [round(a - half, 2), round(a + half, 2)]
    delta.append(item)
write("code/output/genetics/r23_attenuation_delta_ci.json",
      json.dumps({
          "purpose": "R22 P2-6: uncertainty of the height-conditioning attenuation percentages",
          "method": "first-order delta method, diagonal covariance approximation; the univariable-MVMR covariance is not deposited",
          "caveat": "uncertainty diagnostic only; reported percentages remain point-estimate decompositions",
          "rows": delta,
      }, indent=2, ensure_ascii=False) + "\n")

write("code/output/MR_LAP_SCALE_README.md", """# MRlap deposit — scale warning (R22 P2-8)

`code/output/mrlap_overlap_results.csv` was produced by MRlap v0.0.3.3 with its
default 500-kb pruning. It re-clumps the instruments and reports beta on its own
unstandardised raw scale; `observed_effect` is **not** the primary-table IVW beta.

| pair class | observed_effect / primary-table beta |
| --- | --- |
| seven BMD-exposure pairs | 0.29–0.42× |
| OA_knee → fracture | 1.41× |
| OA_knee → BMD_total / femoral neck | 6.23× / 8.76× |

Only **relative** displacement (corrected/observed, in percent) is transported
onto the primary-table estimates, as in Table S33 Part B. Never quote
`observed_effect` or `corrected_effect` as a primary-table effect size. The
instrument-set difference (156 vs 69 for the reverse pairs) is reported in the
manuscript; it, not the overlap correction, drives the nominal reverse signals.
""")

# ---------------------------------------------------------------------------
# 6. Verdict: counts and byte identity; fail loudly before any downstream rebuild
# ---------------------------------------------------------------------------
import re
from collections import Counter


def words(s):
    return len([x for x in s.split() if re.search(r"[^\W_]", x, re.UNICODE)])


def stats_nums(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    return Counter(re.findall(r"\d+\.?\d*", s))


def zones(t):
    ai = t.find("**Objective.**")
    ci = t.find("**Conclusions.**", ai)
    tail = t[ci:]
    em = re.search(r"\n---", tail)
    ae = ci + (em.start() if em else len(tail))
    leg = t.find("## Figure legends")
    return t[ai:ae], "\n".join(l for l in t[ae:leg].splitlines()
                               if not l.strip().startswith("|"))


cur = read(MD)
assert cur == read(MIRROR), "mirror drift after remediation"
a, b = zones(cur)
print(f"[CHECK] abstract {words(a)}/350; body {words(b)}/4000")
assert words(a) <= 350 and words(b) <= 4000
n = stats_nums(cur)
print(f"[CHECK] numeric multiset n={sum(n.values())}")
assert sum(n.values()) == 3973, sum(n.values())
_head_txt = subprocess.check_output(
    ["git", "show", "HEAD:docs/08_投稿稿_OA_BMD_fracture.md"],
    cwd=ROOT).decode("utf-8")
_hn = stats_nums(_head_txt)
_lost, _gained = _hn - n, n - _hn
assert dict(_lost) == {"34": 1, "0.364": 1, "0.0043": 2, "0.0086": 2}, dict(_lost)
assert dict(_gained) == {"0.393": 1}, dict(_gained)
for banned in ("shrank ~one-third", "orthogonal genetic dimensions",
               "random-effects-significant at two"):
    assert banned not in cur, banned
print("[OK] R22 P2 remediation staged; next: r23 canon + gate advance + carrier rebuild")
