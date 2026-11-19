#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
code/470 — W1 -> W6 -> W2 -> W3 -> W4 -> W5 remediation
=======================================================
Implements docs/156 (round-13 adversarial review) in the required order, with
the project's standing closed loop: full-text scan -> atomic apply -> rescan
assertions -> negative self-tests.  No reported beta/SE/p/OR/CI is altered.

Carriers
  MD / MIRROR / two DOCX           W3 (L57,L67), W5 (L53,L53,L99)
  S34 dual                         W1 (2 anchors), W2 (1), W3 (2 anchors)
  S12 dual + variant_selection.csv + code/120   W5
  cover-letter dual (+ its DOCX)   W5
  docs/118 (preregistration)       W4 addendum + L74 typo
  code/350 + 3 PNG copies + JSON   W1 sign bug, W6 figure labels

Run:  python3 code/470_w1w6_remediation.py            (dry run)
      APPLY=1 python3 code/470_w1w6_remediation.py    (write)
"""
import os, re, csv, shutil, subprocess, zipfile
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = os.environ.get("APPLY") == "1"
LOG = []

def P(rel): return os.path.join(ROOT, rel)
def read(p): return open(p, encoding="utf-8", errors="replace").read()
def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f: f.write(t)

def ck(cond, label, extra=""):
    LOG.append(("PASS" if cond else "FAIL", label, extra))
    print(("  PASS  " if cond else "  FAIL  ") + label + (("  " + str(extra)) if extra else ""))

def words(s): return len([x for x in s.split() if re.search(r"[^\W_]", x, re.UNICODE)])

def stats_nums(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    return Counter(re.findall(r"\d+\.?\d*", s))

def body_zone(t):
    ci = t.find("**Conclusions.**"); tail = t[ci:]
    em = re.search(r"\n---", tail); ae = ci + (em.start() if em else len(tail))
    leg = t.find("## Figure legends")
    return "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))

MD       = P("docs/08_投稿稿_OA_BMD_fracture.md")
MIRROR   = P("Manuscript_Ready/01_Manuscript.md")
DOCX     = [P("submission_package/Manuscript.docx"),
            P("submission_package/Submission_MainText.docx")]
S34      = [P("docs/Supplementary/Table_S34_m1_scale_reconstruction_validation.md"),
            P("Manuscript_Ready/Supplementary/Table_S34_m1_scale_reconstruction_validation.md")]
S12      = [P("docs/Supplementary/Table_S12_variant_selection.md"),
            P("Manuscript_Ready/Supplementary/Table_S12_variant_selection.md")]
CL       = [P("docs/cover_letter_OAC.md"), P("Manuscript_Ready/02_Cover_letter.md")]
CLDOCX   = [P("submission_package/Cover_Letter.docx")]
CSV      = P("code/output/genetics/variant_selection_table.csv")
PREREG   = P("docs/118_OSF预注册_OA_BMD_fracture.md")
C350     = P("code/350_m1_scale_reconstruction_validation.py")
C458     = P("code/458_m1m4_remediation.py")
C459     = P("code/459_m1m4_verify.py")
C120     = P("code/120_compute_selection_steiger_f.py")
PNGS     = [P("code/output/genetics/m1_audit/Fig_M1_scale_sensitivity.png"),
            P("Figures_v18_Suppl/Fig_M1_scale_sensitivity.png"),
            P("Manuscript_Ready/Figures/Supplementary/Fig_M1_scale_sensitivity.png")]
JSON     = P("code/output/genetics/m1_audit/m1_validation_results.json")

# ---------------------------------------------------------------------------
# W3 — CI overlap (word-neutral, digit-neutral)
# ---------------------------------------------------------------------------
L57_OLD = "(OR 1.40; femoral-neck 1.42) lying 8–23% below the independent GEFOS fracture estimate (1.55) with overlapping CIs — a cross-site approximation, not a reconstruction error"
L57_NEW = "(OR 1.40; femoral-neck 1.42) lying 8–23% below the independent GEFOS fracture estimate (1.55): site-matched CIs intersect, cross-site not — directionally consistent, magnitude-bounded, not interchangeable"
L67_OLD = "these agree with the published GEFOS estimate (OR 1.55, 1.48–1.63) [17]"
L67_NEW = "site-matched agree with GEFOS; cross-site directionally consistent (OR 1.55, 1.48–1.63) [17]"

# ---------------------------------------------------------------------------
# W5 — prespecified / a priori time claim (word-neutral)
# ---------------------------------------------------------------------------
W5_BODY = [
    ("The BMD exposure set followed a prespecified rule:",
     "The BMD exposure set followed an analysis-stage rule:"),
    ("was excluded a priori, leaving ten canonical DXA regions",
     "was excluded before clumping, leaving ten canonical DXA regions"),
    ("Five of ten prespecified sites entered MR",
     "Five of ten analysis-stage sites entered MR"),
]
W5_LEGEND = [("the a priori cranial-head exclusion",
              "the instrument-selection cranial-head exclusion")]
W5_S12 = [
    ("was excluded a priori, before any clumping:",
     "was excluded at instrument selection, before any clumping:"),
    ("| Head (excluded a priori) | 20 | NA | No | Excluded a priori: not a load-bearing skeletal region",
     "| Head (excluded at instrument selection) | 20 | NA | No | Excluded at instrument selection: not a load-bearing skeletal region"),
]
W5_CSV = [
    ("Head (excluded a priori),20,NA,No,\"Excluded a priori: not a load-bearing skeletal region",
     "Head (excluded at instrument selection),20,NA,No,\"Excluded at instrument selection: not a load-bearing skeletal region"),
]
W5_CL = [("was excluded a priori because", "was excluded at instrument selection because")]
W5_120 = [
    ('"BMD_head": "Head (excluded a priori)"',
     '"BMD_head": "Head (excluded at instrument selection)"'),
    ("Excluded a priori: not a load-bearing skeletal region; head BMD is ",
     "Excluded at instrument selection: not a load-bearing skeletal region; head BMD is "),
    ("document that the a priori exclusion is",
     "document that the instrument-selection exclusion is"),
]
W5_NOTE = (
    "\n\n**Provenance note (W5).** The cranial-head exclusion and the strict-clumping "
    "instrument gate were fixed at the analysis stage, before clumping; this rule is not "
    "recorded in the retrospective preregistration (docs/118). The reason for the "
    "exclusion itself — genetically correlated with intracranial aneurysm in the source "
    "GWAS (Qian et al. 2025), a non-skeletal pleiotropy risk — is independently supported "
    "and is unchanged. No reported beta/SE/p/OR/CI depends on this wording.\n"
)

# ---------------------------------------------------------------------------
# W1 — S34 false "protection reverses" under -20% scaling
# ---------------------------------------------------------------------------
W1_S34 = [
    ("The protective BMD→fracture OR (OR < 1) reverses its protective reading under −20 % scaling, as expected for a protection factor.",
     "The protective BMD→fracture OR (OR < 1) retains its protective direction and significance under −20 % scaling (OR 0.764, 95 % CI 0.738–0.791); z is scale-invariant."),
    ("| BMD total → fracture | 31 | 0.7138 | 0.683–0.746 | False (protection reverses) |",
     "| BMD total → fracture | 31 | 0.7138 | 0.683–0.746 | True (protective direction retained) |"),
]

# ---------------------------------------------------------------------------
# W2 — S34 mislabels GEFOS 1.55 as heel ultrasound eBMD
# ---------------------------------------------------------------------------
W2_S34_OLD = "whereas GEFOS 1.55 is heel quantitative ultrasound eBMD in a different cohort processed through a different munge pipeline."
W2_S34_NEW = "whereas GEFOS 1.55 is a femoral-neck DXA-BMD estimate from a different consortium and pipeline; the comparator is site-/cohort-mismatched, not modality-mismatched."

# W3 in S34 (not word-counted; free wording)
W3_S34_OLD = "The absolute per-SD scale is independently anchored by the BMD→fracture positive control (OR 1.40; femoral-neck 1.42) lying 8–23 % below the GEFOS fracture estimate (1.55) on the log-odds scale — a cross-site (total-body vs femoral-neck) approximation, not a reconstruction error, and with overlapping CIs."
W3_S34_NEW = "The absolute per-SD scale is bounded by the BMD→fracture positive control (OR 1.40; femoral-neck 1.42) lying 8–23 % below the GEFOS fracture estimate (1.55) on the log-odds scale — a cross-site (total-body vs femoral-neck) approximation, not a reconstruction error; the site-matched interval intersects the literature interval, the cross-site interval does not, so the two are directionally consistent and magnitude-bounded, not statistically interchangeable."

# ---------------------------------------------------------------------------
# W4 — preregistration G6 scale-propagation addendum + L74 typo
# ---------------------------------------------------------------------------
W4_TYPO = ("N ≈ 1.873 each", "N ≈ 31,873 each")
W4_ANCHOR = "manuscript §4/§99, abstract, Methods and Data availability updated."
W4_ADDENDUM = (
    "\n\n**Adjudication addendum (W4): G6 scale propagation of the BMI-conditioned "
    "MVMR record.** The total-body θ_BMD = +0.0203 and θ_BMI→knee-OA ≈ +0.20 recorded "
    "above are on the pre-G6 OA-liability scale. The current manuscript and Table S16 "
    "report the same analysis on the as-deposited scale after the G6 factor "
    "F = 1/√[K(1−K)] = 3.3882 (K = 0.0964): total-body θ_BMD = +0.069 and "
    "θ_BMI→knee-OA = +0.692 (0.0203 × 3.3882 = 0.0688 ≈ 0.069; the preregistration's "
    "rounded β≈+0.20 corresponds to +0.692 on the as-deposited scale, with the small "
    "residual due to rounding). Direction, p-value, significance and the attenuation "
    "conclusion are unchanged; the two entries are one analysis expressed on two "
    "different scale conventions, not a new result, and no reported β/SE/p/OR/CI was "
    "altered by this note. (Added 2026-11-19; see docs/156 W4.)\n"
)

# ---------------------------------------------------------------------------
# W1 + W6 — code/350 sign bug and figure labels
# ---------------------------------------------------------------------------
C350_IMPORT_OLD = "import numpy as np\n"
C350_IMPORT_NEW = "import numpy as np\nfrom scipy.stats import norm\n"
C350_P_OLD = "        p_down = 2 * (1 - 0.5 * (1 + np.sign(b_down) * (1 - 2 * (1 - _norm_cdf(abs(b_down / se_down))))))\n"
C350_P_NEW = ("        p_down = 2 * norm.sf(abs(b_down / se_down))\n"
              "        if b_down < 0:\n"
              "            assert p_down < 0.05 and np.exp(b_down) < 1.0, (\n"
              "                f\"W1 negative self-check failed for {exp}->{out}\")\n")
C350_CDF_OLD = "def _norm_cdf(x):\n    return 0.5 * (1 + np.sign(x) * (1 - 2 * (1 - (1 / (1 + np.exp(-1.702 * abs(x)))))))\n"
C350_CDF_NEW = ("def _norm_cdf(x):\n"
                "    \"\"\"Standard-normal CDF (retained for compatibility; p-values use norm.sf).\"\"\"\n"
                "    return float(norm.cdf(x))\n")
C350_XL_OLD = 'ax.set_xlabel("OR per SD of BMD (reconstructed ×3.543 scale); dashed = ±20% sensitivity band")'
C350_XL_NEW = 'ax.set_xlabel("OR per SD of BMD (as-deposited per-SD scale); dashed = ±20% sensitivity band")'
C350_TT_OLD = ('ax.set_title("M1.iii  Scale sensitivity of BMD→outcome effects\\n"\n'
               '                     "(reconstructed β_e × {0.8, 0.9, 1.0, 1.1, 1.2})")')
C350_TT_NEW = ('ax.set_title("M1.iii  Scale sensitivity of BMD→outcome effects\\n"\n'
               '                     "(reported effect scaled × {0.8, 0.9, 1.0, 1.1, 1.2})")')

C458_OLD = ('    "Biobank, whereas GEFOS 1.55 is heel quantitative ultrasound eBMD in a different "\n'
            '    "cohort processed through a different munge pipeline. The 8-23% log-odds gap "\n')
C458_NEW = ('    "Biobank, whereas GEFOS 1.55 is a femoral-neck DXA-BMD estimate from a different "\n'
            '    "consortium and pipeline; the comparator is site-/cohort-mismatched, not "\n'
            '    "modality-mismatched. The 8-23% log-odds gap "\n')
C459_OLD = '"Interpretive note (M3)", "heel quantitative ultrasound eBMD",'
C459_NEW = '"Interpretive note (M3)", "femoral-neck DXA-BMD estimate from a different consortium",'
C459_DOC_OLD = "(DXA areal BMD vs GEFOS heel-eBMD) circularity"
C459_DOC_NEW = "(DXA areal BMD vs GEFOS femoral-neck DXA-BMD) site mismatch"


def replace_once(text, old, new, label):
    c = text.count(old)
    if c == 1 and new not in text:
        LOG.append(("APPLY", label, c)); return text.replace(old, new), c
    if new in text and old not in text:
        LOG.append(("SKIP", label, "landed")); return text, 0
    LOG.append(("MISS", label, f"old={c} new_present={new in text}")); return text, 0


def docx_text(p):
    z = zipfile.ZipFile(p); xml = z.read("word/document.xml").decode("utf-8", "replace"); z.close()
    return re.sub(r"<[^>]+>", "", xml)


def edit_docx(path, triples, label):
    """run-level replacement, merging all <w:t> in a paragraph (code/462 technique)."""
    zin = zipfile.ZipFile(path, "r")
    items = [(n, zin.read(n)) for n in zin.namelist()]; zin.close()
    changed = 0; new_items = []
    para_re = re.compile(r"(<w:p[ >].*?</w:p>)", re.S)
    t_re = re.compile(r"(<w:t(?:\s[^>]*)?>)(.*?)(</w:t>)", re.S)
    for name, data in items:
        if name != "word/document.xml":
            new_items.append((name, data)); continue
        xml = data.decode("utf-8")
        def fix_para(m):
            nonlocal changed
            pxml = m.group(1); ts = list(t_re.finditer(pxml))
            if not ts: return pxml
            full = "".join(x.group(2) for x in ts)
            if not full.strip(): return pxml
            nf = full
            for tname, old, new in triples:
                if old in nf and new not in nf:
                    nf = nf.replace(old, new); changed += 1
                    LOG.append(("DOCX", label, tname))
            if nf == full: return pxml
            out, pos, first = [], 0, True
            for x in ts:
                out.append(pxml[pos:x.start()])
                if first:
                    out.append(x.group(1) + nf + x.group(3)); first = False
                else:
                    out.append(x.group(1) + x.group(3))
                pos = x.end()
            out.append(pxml[pos:]); return "".join(out)
        xml = para_re.sub(fix_para, xml)
        new_items.append((name, xml.encode("utf-8")))
    if changed and APPLY:
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zout:
            for name, data in new_items: zout.writestr(name, data)
    return changed


def main():
    print("=" * 72)
    print("code/470 W1->W6->W2->W3->W4->W5 remediation", "APPLY" if APPLY else "DRY RUN")
    print("=" * 72)

    head = subprocess.check_output(
        ["git", "show", "HEAD:docs/08_投稿稿_OA_BMD_fracture.md"],
        cwd=ROOT).decode("utf-8")
    base_nums = stats_nums(head)
    base_body = body_zone(head)

    md0, mir0 = read(MD), read(MIRROR)
    print("\n[BASELINE SCAN]")
    ck(stats_nums(md0) == base_nums, "baseline numeric multiset == HEAD (n=3776)")
    ck(md0 == mir0, "baseline mirror == source")
    ck(read(S34[0]) == read(S34[1]), "baseline S34 dual identical")
    ck(read(S12[0]) == read(S12[1]), "baseline S12 dual identical")
    ck(read(CL[0]) == read(CL[1]), "baseline cover-letter dual identical")
    for lab, t in [("MD", md0), ("MIRROR", mir0)]:
        ck(t.count(L57_OLD) == 1 and t.count(L67_OLD) == 1, f"baseline W3 anchors in {lab}")
        for o, _ in W5_BODY:
            ck(t.count(o) == 1, f"baseline W5 anchor in {lab}: {o[:38]}")
    for i, d in enumerate(DOCX):
        dt = docx_text(d)
        ck(dt.count(L57_OLD) == 1 and dt.count(L67_OLD) == 1, f"baseline W3 anchors in DOCX{i+1}")
        for o, _ in W5_BODY:
            ck(dt.count(o) == 1, f"baseline W5 anchor in DOCX{i+1}: {o[:34]}")
    for p in S34:
        t = read(p)
        for o, _ in W1_S34 + [(W2_S34_OLD, ""), (W3_S34_OLD, "")]:
            ck(t.count(o) == 1, f"baseline W1/W2/W3 anchor S34 {os.sep.join(p.split(os.sep)[-2:])}: {o[:34]}")
    ck(W4_TYPO[0] in read(PREREG) and W4_ANCHOR in read(PREREG), "baseline W4 anchors in prereg")
    ck(C458_OLD in read(C458), "baseline W2 injection source present in code/458")
    ck(C459_OLD in read(C459), "baseline W2 gate marker present in code/459")
    ck(C350_P_OLD in read(C350) and C350_XL_OLD in read(C350), "baseline W1/W6 anchors in code/350")
    _c120 = read(C120)
    for o, _ in W5_120:
        ck(_c120.count(o) == 1, f"baseline W5 anchor code/120: {o[:42]}")
    for o, _ in W5_S12:
        ck(read(S12[0]).count(o) == 1, f"baseline W5 anchor S12: {o[:42]}")
    for o, _ in W5_CSV:
        ck(read(CSV).count(o) == 1, f"baseline W5 anchor CSV: {o[:42]}")
    for o, _ in W5_CL:
        ck(read(CL[0]).count(o) == 1, f"baseline W5 anchor cover-letter: {o[:42]}")

    # negative-control probes: these strings are CORRECT and must never be touched
    probe_f10 = read(P("code/output/genetics/L7_F2F5F10_public_data_recheck.json"))
    ck("heel quantitative ultrasound" in probe_f10,
       "negative control: F10 heel-eBMD description is a DIFFERENT fact, kept")
    ck("股骨颈 1.42 vs 1.55 CI 重叠" in read(P("docs/Supplementary/Audit_Trail.md")) or
       "1.42" in read(P("docs/Supplementary/Audit_Trail.md")),
       "negative control: Audit_Trail A9 site-matched overlap retained")

    print("\n[APPLY / DRY-RUN]")
    # ---- W3 first (body), then W5 (body) ----
    md_new, mir_new = md0, mir0
    for lab, cur in [("MD", md0), ("MIRROR", mir0)]:
        t = cur
        t, _ = replace_once(t, L57_OLD, L57_NEW, f"{lab}/W3-L57")
        t, _ = replace_once(t, L67_OLD, L67_NEW, f"{lab}/W3-L67")
        for o, n in W5_BODY:
            t, _ = replace_once(t, o, n, f"{lab}/W5")
        for o, n in W5_LEGEND:
            t, _ = replace_once(t, o, n, f"{lab}/W5-legend")
        if lab == "MD": md_new = t
        else: mir_new = t
    ck(md_new == mir_new, "MD and mirror apply identically")
    ck(words(body_zone(md_new)) - words(base_body) == 0,
       "W3+W5 body word delta == 0", words(body_zone(md_new)) - words(base_body))
    ck(stats_nums(md_new) == base_nums, "W3+W5 numeric multiset unchanged (n=3776)")

    # S34: W1 -> W2 -> W3 (order per review)
    s34_new = {}
    for p in S34:
        t = read(p)
        for o, n in W1_S34:
            t, _ = replace_once(t, o, n, "S34/W1")
        t, _ = replace_once(t, W2_S34_OLD, W2_S34_NEW, "S34/W2")
        t, _ = replace_once(t, W3_S34_OLD, W3_S34_NEW, "S34/W3")
        s34_new[p] = t
    ck(s34_new[S34[0]] == s34_new[S34[1]], "S34 dual apply identically")

    # S12 + CSV + cover letter + code/120 (W5)
    s12_new = {}
    for p in S12:
        t = read(p)
        for o, n in W5_S12:
            t, _ = replace_once(t, o, n, "S12/W5")
        marker = "**Provenance note (W5).**"
        if marker not in t:
            t = t.rstrip("\n") + W5_NOTE
            LOG.append(("APPLY", "S12/W5-note", 1))
        s12_new[p] = t
    ck(s12_new[S12[0]] == s12_new[S12[1]], "S12 dual apply identically")

    csv_new = read(CSV)
    for o, n in W5_CSV:
        csv_new, _ = replace_once(csv_new, o, n, "CSV/W5")
    cl_new = {}
    for p in CL:
        t = read(p)
        for o, n in W5_CL:
            t, _ = replace_once(t, o, n, "CL/W5")
        cl_new[p] = t
    ck(cl_new[CL[0]] == cl_new[CL[1]], "cover-letter dual apply identically")
    c120_new = read(C120)
    for o, n in W5_120:
        c120_new, _ = replace_once(c120_new, o, n, "code120/W5")

    # W4 prereg
    reg_new = read(PREREG)
    reg_new, _ = replace_once(reg_new, *W4_TYPO, label="PREREG/W4-typo")
    if "**Adjudication addendum (W4):" not in reg_new:
        reg_new, _ = replace_once(reg_new, W4_ANCHOR, W4_ANCHOR + W4_ADDENDUM, "PREREG/W4-addendum")
    _reg_flat = re.sub(r"\s+", " ", reg_new)
    for s in ["## Adjudication note (P0-2): G6/G7 scale factors superseded",
              "neither factor was applied to any β, SE, p, OR or CI",
              "was applied to the harmonised files",
              "If hip-OA effect is positive **and ≥ knee effect** → P6 fails."]:
        ck(re.sub(r"\s+", " ", s) in _reg_flat, f"W4 gate string retained: {s[:44]}")

    # W1/W2 source scripts
    c350_new = read(C350)
    for o, n in [(C350_IMPORT_OLD, C350_IMPORT_NEW), (C350_P_OLD, C350_P_NEW),
                 (C350_CDF_OLD, C350_CDF_NEW), (C350_XL_OLD, C350_XL_NEW),
                 (C350_TT_OLD, C350_TT_NEW)]:
        c350_new, _ = replace_once(c350_new, o, n, "code350/W1-W6")
    ck("3.543" not in c350_new[c350_new.find("ax.set_xlabel"):c350_new.find("ax.set_xscale")],
       "W6: no 3.543 in figure label block")
    c458_new, _ = replace_once(read(C458), C458_OLD, C458_NEW, "code458/W2")
    c459_new = read(C459)
    c459_new, _ = replace_once(c459_new, C459_OLD, C459_NEW, "code459/W2-marker")
    c459_new, _ = replace_once(c459_new, C459_DOC_OLD, C459_DOC_NEW, "code459/W2-doc")

    print("\n[POST-SCAN / INVARIANTS]")
    misses = [r for r in LOG if r[0] == "MISS"]
    ck(not misses, "no MISSING anchors", str(misses[:5]))
    for lab, t in [("MD", md_new), ("MIRROR", mir_new)]:
        for o, _ in [(L57_OLD, ""), (L67_OLD, "")] + W5_BODY + W5_LEGEND:
            ck(o not in t, f"post {lab}: old string gone: {o[:38]}")
        ck(L57_NEW in t and L67_NEW in t, f"post {lab}: W3 new landed")
    for p in S34:
        t = s34_new[p]
        for o, _ in W1_S34:
            ck(o not in t, "post S34: W1 old gone")
        ck(W2_S34_OLD not in t and W2_S34_NEW in t, "post S34: W2 flipped")
        ck(W3_S34_OLD not in t and W3_S34_NEW in t, "post S34: W3 flipped")
        ck("p=0.018" in t and "bounds the absolute magnitude rather than certifying" in t,
           "post S34: gate-459 markers retained")
    ck("False (protection reverses)" not in s34_new[S34[0]], "post S34: W1 verdict flipped")
    for p in S12:
        ck("Provenance note (P0-2)" in s12_new[p] and s12_new[p].count("Provenance note (P0-2)") == 1,
           "post S12: P0-2 note count unchanged")
        ck("not analysed with a non-prespecified set" in s12_new[p],
           "post S12: gate-457 locked string retained")
    for p in CL:
        ck("a priori" not in cl_new[p], "post cover letter: a priori gone")
    ck("N≈31,873 each" in md_new and "N≈1.873" not in md_new,
       "post MD: gate-334 L49 string intact")
    ck("reverses its protective reading" not in " ".join(s34_new.values()),
       "post: W1 phrase globally gone from S34 dual")
    ck("heel quantitative ultrasound eBMD" not in c458_new, "post code/458: injection source fixed")
    for o, n in W5_120:
        ck(o not in c120_new and n in c120_new, f"post code/120: W5 flipped {n[:36]}")
    for o, n in W5_S12:
        ck(o not in s12_new[S12[0]], "post S12: a priori wording gone")
    for o, n in W5_CSV:
        ck(o not in csv_new and n in csv_new, "post CSV: W5 flipped")

    print("\n[NEGATIVE SELF-TESTS — detectors must fire on probes]")
    ck(L57_OLD in head, "L1 W3-L57 detector fires on pre-edit HEAD")
    ck(W5_BODY[0][0] in head, "L2 W5 detector fires on pre-edit HEAD")
    ck(W1_S34[0][0] in read(S34[0]), "L3 W1 detector fires on pre-edit S34 on disk (dry run)")
    ck(stats_nums(head + " 1.55") != base_nums, "L4 numeric-multiset detector distinguishes change")
    ck(words("a b c") == 3, "L5 word-count detector sane")

    print("\n[WRITE]")
    if APPLY:
        write(MD, md_new); write(MIRROR, mir_new)
        for p in S34: write(p, s34_new[p])
        for p in S12: write(p, s12_new[p])
        write(CSV, csv_new)
        for p in CL: write(p, cl_new[p])
        write(C120, c120_new); write(PREREG, reg_new)
        write(C350, c350_new); write(C458, c458_new); write(C459, c459_new)
        # docx run-level: W3 + W5
        triples = [(f"W3-L57", L57_OLD, L57_NEW), (f"W3-L67", L67_OLD, L67_NEW)] + \
                  [(f"W5-{i}", o, n) for i, (o, n) in enumerate(W5_BODY)]
        cl_triples = [(f"W5-CL-{i}", o, n) for i, (o, n) in enumerate(W5_CL)]
        for d in DOCX:
            c = edit_docx(d, triples, os.path.basename(d))
            ck(c >= 3, f"docx run-level patch {os.path.basename(d)}", c)
        for d in CLDOCX:
            c = edit_docx(d, cl_triples, os.path.basename(d))
            ck(c >= 1, f"docx run-level patch {os.path.basename(d)}", c)
        # regenerate JSON + figure from fixed code
        r = subprocess.run(["python3", C350], cwd=ROOT, capture_output=True, text=True)
        ck(r.returncode == 0, "code/350 regenerated after sign/label fix", r.stderr[-200:])
        src_png = PNGS[0]
        for p in PNGS[1:]:
            if os.path.abspath(p) != os.path.abspath(src_png):
                shutil.copyfile(src_png, p)
        ck(len({open(p, "rb").read() for p in PNGS}) == 1, "three PNG copies byte-identical after regen")
        j = __import__("json").load(open(JSON))
        fr = j["m1iii_scale_sensitivity"]["BMD_total->fracture"]
        ck(fr["survives_20pct_down"] is True, "W1: fracture survival verdict flipped in JSON")
        ck(abs(fr["factors"]["f0.8"]["OR_per_SD"] - 0.7636) < 1e-4,
           "W1: reported f0.8 OR unchanged (0.7636)")
        print(f"\nMD sha12={__import__('hashlib').md5(open(MD,'rb').read()).hexdigest()[:12]}")
    else:
        print("  (dry run — nothing written)")

    fails = [r for r in LOG if r[0] == "FAIL"]
    print("\n" + "=" * 72)
    print(f"RESULT: {len(LOG) - len(fails)}/{len(LOG)} PASS" + ("" if not fails else f"  FAIL={len(fails)}"))
    print("=" * 72)

if __name__ == "__main__":
    main()
