#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""X1-X6 remediation (final adversarial review, docs/152) -- ATOMIC, full-text scan.

X1 [P0] F1 pre-registered falsification condition WAS met (hip +0.097 >= knee
        +0.078) -> P6 FAILS.  Undo the outcome-directed criterion switch:
        "F1 passes / P6 restored / restoring P6's pre-registered direction"
        -> "F1 met its registered falsification rule / P6 fails".  Restore the
        registered criterion wording (>= knee, not "knee-like magnitude").
        Verdict 9/10 (falsifying-test kernel non-refutation) kept verbatim; P6's
        derived-prediction status is disclosed separately as FAILED.
X2 [P1] F2 conditional MVMR is NON-INFORMATIVE under weak conditional
        instruments; remove "does not absorb / survives conditioning / formally
        upgrades / not the transmission path"; S21 "all" -> "four of five".
X3 [P1] multiplicity families are ANALYSIS-DEFINED (register is retrospective,
        P1-P6 post-hoc derived); revert M4's preregistered upgrade.
X4 [P2] overlap denominator is endpoint-dependent, not a blanket <=2.6%.
X5 [P2] weighted-median bootstrap CI asymmetry: state inferential boundary.
X6 [P2] S29 exposure label total femur -> total body (31 BMD_total instruments).

DESIGN (user requirement: never a local patch that leaves a contradiction):
  * FULL-TEXT SCAN BEFORE/AFTER across four carriers + dual-copy supplements;
    every OLD phrasing must reach 0, every NEW phrasing must be present.
  * NEGATIVE self-tests: scanner must fire on injected old phrasings.
  * WORD BUDGET: body-region net delta <= 0 in BOTH tokenisers (Word-like and
    narrow).  Abstract/refs untouched.
  * NUMERIC MULTISET: the whole-manuscript digit multiset (457口径) must be
    IDENTICAL before/after -- no reported beta/SE/p/OR/CI/label digit changes.
  * LOCKED strings preserved (statistical 9/10, F2 decisive-arm, F6 Q=6.92...).
  * Gate flip: code/310 and code/459 assertions updated in the same transaction.

Idempotent.  Dry-run by default; pass --apply to write.
Usage: python3 code/462_x1x6_remediation.py [--apply]
"""
import io
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs", "08_投稿稿_OA_BMD_fracture.md")
MIRROR = os.path.join(ROOT, "Manuscript_Ready", "01_Manuscript.md")
DOCX = [
    os.path.join(ROOT, "submission_package", "Manuscript.docx"),
    os.path.join(ROOT, "submission_package", "Submission_MainText.docx"),
]
FIGSCRIPT = os.path.join(ROOT, "code", "300_fig_S23_sos_framework.py")
G310_PATH = os.path.join(ROOT, "code", "310_assert_no_regression.py")
G459_PATH = os.path.join(ROOT, "code", "459_m1m4_verify.py")

SUP_DIRS = [os.path.join(ROOT, "docs", "Supplementary"),
            os.path.join(ROOT, "Manuscript_Ready", "Supplementary")]


def read(p):
    return io.open(p, encoding="utf-8").read()


def write(p, t):
    io.open(p, "w", encoding="utf-8", newline="").write(t)


# ===========================================================================
# BODY triples -- counted by 148 (before "## Figure legends"); also in docx.
# Net word delta must be <= 0 in both tokenisers.  Digit multiset preserved.
# ===========================================================================
BODY = [
    # X3 - Methods L51
    ("X3-L51", "correction family 1 of two preregistered multiplicity families",
     "correction family 1 of two analysis-defined multiplicity families"),
    # X1 - Results L89: restore the REGISTERED criterion (>= knee), then the
    #       honest verdict.  P6 count unchanged (old had P6's, new has P6).
    ("X1-L89a", "and F1 demands a knee-like hip effect.",
     "and F1's registered test requires hip ≥ knee."),
    ("X1-L89b", "positive and knee-like, restoring P6's pre-registered direction.",
     "positive and ≥ knee, so P6 fails."),
    # X2 - Discussion L93: conditional-F non-informativity, no new digits
    #       (S28B is stripped by 457's S\d+ filter).
    ("X2-L93",
     "a BMD-plus-hip-shape MVMR leaves the knee-OA conditional BMD effect positive in the better-powered modes (geometry does not absorb it), whereas hip-OA estimates are heterogeneous and sign-flipping and the volumetric arm is untested.",
     "a BMD-plus-hip-shape MVMR is non-informative for direction under weak conditional instruments (Table S28B), so whether geometry absorbs the effect is undetermined; hip-OA estimates are heterogeneous and the volumetric arm is untested."),
    # X3 - Limitations L99
    ("X3-L99", "multiplicity was controlled within two preregistered families",
     "multiplicity was controlled within two analysis-defined families"),
    # X4 - Limitations L99: endpoint-dependent denominator, no new digits
    #       (S14 stripped by 457's S\d+ filter).
    ("X4-L99", "and residual overlap (≤2.6%) cannot be removed with summary data.",
     "and overlap (≤2.6% at knee; S14) is not removable with summary data."),
]

# ===========================================================================
# LEGEND triples -- after "## Figure legends" (not word-counted) but PRESENT
# in both docx.  Digit multiset preserved.
# ===========================================================================
LEGEND = [
    # X2 - S21 legend L130: "all" -> "four of five" + non-informative caveat
    ("X2-S21",
     "knee-OA conditional BMD effect positive in all estimable modes, hip-OA heterogeneous",
     "knee-OA conditional BMD effect positive in four of five estimable modes but non-informative for direction under weak conditional instruments, hip-OA heterogeneous"),
    # X1 - S23 legend L135: disclose P6 failed without touching 9/10
    ("X1-S23",
     'so "9/10" denotes survival among executed tests, not completeness of the register',
     'so "9/10" denotes survival among executed tests, not completeness of the register (F1 met its registered falsification rule and its derived prediction is scored as failing; survival denotes falsifying tests that did not refute the SOS discriminating kernel, a count separate from any one derived prediction)'),
]

# ===========================================================================
# EMBEDDED triples -- in docs/08 after "## Figure legends" (not word-counted,
# stripped from docx).  Digit multiset preserved.
# ===========================================================================
EMBEDDED = [
    # X1 - embedded S27 intro L301
    ("X1-s27-intro",
     "with a conjunctive criterion: the hip effect must be positive AND of knee-like magnitude.",
     "with the pre-registered conjunctive criterion: the hip effect must be positive AND at least as large as the knee effect."),
    # X1 - embedded S27 decision L312 (all reported digits preserved)
    ("X1-s27-decision",
     "**Decision.** F1 passes its conjunctive criterion. The prospective same-pipeline hip estimate is positive (p = 6.6e-10) and statistically indistinguishable from the knee estimate (z = 0.94, p = 0.35); the hip estimate lies 24% above the knee estimate, within the magnitude band spanned by the only prior same-pipeline comparison (Hartley et al., hip 27% below knee). P6 is therefore restored to its pre-registered directional form.",
     "**Decision.** F1's pre-registered falsification condition (positive AND ≥ knee) was met: the prospective same-pipeline hip estimate is positive (p = 6.6e-10) and lies 24% above the knee estimate, with the two statistically indistinguishable (z = 0.94, p = 0.35), within the magnitude band spanned by the only prior same-pipeline comparison (Hartley et al., hip 27% below knee). P6 therefore fails under the registered rule."),
    # X2 - embedded S28 reading L410
    ("X2-s28-reading",
     "Because conditioning on hip-shape geometry leaves the BMD->knee-OA effect intact and positive, bone geometry does not absorb (mediate) the BMD signal — this formally upgrades F2 from a single-variable null screen to a conditional test.",
     "Because the conditional instrument strength is weak (low conditional F, few instruments per mode, and several significant Egger intercepts), the conditional BMD coefficients are non-informative for direction: the present data cannot determine whether geometry absorbs (mediates) the BMD signal, and the conditional MVMR does not upgrade F2 to a directionally decisive test."),
    # X2 - embedded S28 conclusion L414
    ("X2-s28-concl",
     "for knee OA the BMD effect survives geometry conditioning, so bone geometry is not the transmission path;",
     "for knee OA the conditional BMD coefficients are non-informative under weak conditional instruments, so the available data cannot establish whether bone geometry is the transmission path;"),
    # X6 - embedded S29 L418
    ("X6-s29-label",
     "ORs are per SD higher genetically determined areal BMD (total femur).",
     "ORs are per SD higher genetically determined areal BMD (total body)."),
    # X1 - Data availability L597: no new P6 digit (P6 not introduced)
    ("X1-data-avail",
     "F1 executed prospectively against a pre-registered conjunctive criterion and passed",
     "F1 executed prospectively against a pre-registered conjunctive criterion, whose falsification condition was met"),
]

# ===========================================================================
# SUPPLEMENT triples (dual copies).  Reported digits preserved.
# ===========================================================================
S11 = [
    ("X1-s11-p6",
     "**Restored to the pre-registered directional form.** The hip evidence was internally contradictory (protective [10] vs harmful [12, 34]), which had forced P6 down to a magnitude claim; the prospective estimate removes that objection, and cross-site homogeneity (F6, τ²=0) is a consistency check, not independent evidence for a single systemic set-point",
     "**Fails its pre-registered criterion (F1).** P6 predicted hip reversal/attenuation against a positive knee; the prospective same-pipeline hip estimate is positive and ≥ knee (β=+0.097 vs +0.078), which is exactly the registered falsification condition. The earlier contradictory hip literature (protective [10] vs harmful [12, 34]) had forced P6 down to a magnitude claim; under the registered rule that claim is now falsified. Cross-site homogeneity (F6, τ²=0) is a consistency check, not independent evidence for a single systemic set-point"),
    ("X1-s11-f1",
     "If the hip effect is positive **and** of knee-like magnitude → P6 fails (the set-point would be whole-joint systemic, not knee-pathway-dominant). **Outcome: F1 passes**",
     "If the hip effect is positive **and ≥ knee** → P6 fails (the set-point would be whole-joint systemic, not knee-pathway-dominant). **Outcome: pre-registered falsification condition met → P6 fails**"),
]
S27 = [
    ("X1-s27p-intro",
     "with a conjunctive criterion: the hip effect must be positive AND of knee-like magnitude.",
     "with the pre-registered conjunctive criterion: the hip effect must be positive AND at least as large as the knee effect."),
    ("X1-s27p-decision",
     "**Decision.** F1 passes its conjunctive criterion. The prospective same-pipeline hip estimate is positive (p = 6.6e-10) and statistically indistinguishable from the knee estimate (z = 0.94, p = 0.35); the hip estimate lies 24% above the knee estimate, within the magnitude band spanned by the only prior same-pipeline comparison (Hartley et al., hip 27% below knee). P6 is therefore restored to its pre-registered directional form.",
     "**Decision.** F1's pre-registered falsification condition (positive AND ≥ knee) was met: the prospective same-pipeline hip estimate is positive (p = 6.6e-10) and lies 24% above the knee estimate, with the two statistically indistinguishable (z = 0.94, p = 0.35), within the magnitude band spanned by the only prior same-pipeline comparison (Hartley et al., hip 27% below knee). P6 therefore fails under the registered rule."),
]
S28 = [
    ("X2-s28p-reading",
     "Because conditioning on hip-shape geometry leaves the BMD->knee-OA effect intact and positive, bone geometry does not absorb (mediate) the BMD signal — this formally upgrades F2 from a single-variable null screen to a conditional test.",
     "Because the conditional instrument strength is weak (low conditional F, few instruments per mode, and several significant Egger intercepts), the conditional BMD coefficients are non-informative for direction: the present data cannot determine whether geometry absorbs (mediates) the BMD signal, and the conditional MVMR does not upgrade F2 to a directionally decisive test."),
    ("X2-s28p-concl",
     "for knee OA the BMD effect survives geometry conditioning, so bone geometry is not the transmission path;",
     "for knee OA the conditional BMD coefficients are non-informative under weak conditional instruments, so the available data cannot establish whether bone geometry is the transmission path;"),
]
S29 = [
    ("X6-s29p-label",
     "ORs are per SD higher genetically determined areal BMD (total femur).",
     "ORs are per SD higher genetically determined areal BMD (total body)."),
]
S33 = [
    ("X3-s33-title",
     "## Interpretive note (M4): multiplicity families were preregistered",
     "## Interpretive note (M4→X3): multiplicity families are analysis-defined"),
    ("X3-s33-body",
     "The two correction families are therefore preregistered, not selected after seeing the results.",
     "The two correction families are therefore analysis-defined, not prospectively preregistered: the register itself states that the genetic analyses were completed before the document was written (retrospective format) and that P1–P6 are derived post-hoc predictions. The FDR/Bonferroni thresholds fixed in section 8 document the analysis convention, not a prospective registration."),
]

NOTE_S11 = """

## Interpretive note (X1-X6): final adversarial review disposition

**X1 - F1 met its registered falsification condition; P6 fails (2026-11-17).**
The pre-registered F1 rule (`docs/118`, section 6) is: hip positive AND >= knee
-> P6 fails. The prospective same-pipeline hip estimate (beta +0.097) is positive
and exceeds the knee estimate (+0.078); the condition is met. The earlier
support-oriented reading of F1/P6 reversed a falsification into a support and
switched the criterion to a weaker magnitude band; all such phrasings are
removed from the manuscript, its embedded table and this register. P6 is now
scored FAILED at the prediction
level. The "9/10" falsifying-test verdict is unchanged and counts only tests
that did not refute the SOS discriminating kernel (one variant set fixing
opposite signs); it is a different quantity from any single derived
prediction's status. No reported beta/SE/p/OR/CI is changed.

**X2 - F2 conditional MVMR is non-informative (2026-11-17).** Conditional
instrument strength is weak in most modes, per-mode n is small and several
Egger intercepts are significant, so the conditional BMD coefficients do not
support a directional reading. The claims that geometry "does not absorb" the
effect, that the effect "survives conditioning", that F2 is "formally upgraded",
and that geometry is "not the transmission path" are removed from the Results,
the S21 legend and this table; S21 now reads "four of five estimable modes"
with an explicit non-informative caveat. The volume arm remains untested.

**X3 - multiplicity families are analysis-defined (2026-11-17).** M4 had
upgraded "analysis-defined" to "preregistered" on the basis that `docs/118`
section 8 fixes FDR/Bonferroni thresholds. That upgrade is reverted: the same
register states the analyses were completed before the document was written
(retrospective format) and P1-P6 are derived post-hoc predictions, so a fixed
threshold documents the analysis convention, not prospective preregistration.

**X4 - overlap denominator is endpoint-dependent (2026-11-17).** The <=2.6%
figure is the knee-OA overlap upper bound only; self-reported OA and fracture
use their own (larger) denominators (Table S14, S33 Part A). The main-text
limitations now say so explicitly.

**X5 - weighted-median bootstrap CI (2026-11-17).** See S17 interpretive note.

**X6 - S29 exposure label (2026-11-17).** The 31 instruments are total-body BMD;
the "total femur" label was a phenotype mislabel and is corrected to total body.
No estimate changes.
"""

NOTE_S17 = """

## Interpretive note (X5): weighted-median bootstrap-CI asymmetry

S17-e discloses that the percentile bootstrap intervals for the weighted median
are right-skewed (point estimate near the lower bound, e.g. arms +0.026 with
0.019-0.217; legs interval crossing zero). The inferential boundary is now
stated: with 16-31 instruments the Bowden weights (beta_exposure/SE_outcome)^2
are highly uneven, so a few instruments dominate and the percentile bootstrap
distribution acquires a long right tail; a point estimate lying near the lower
bound is a small-instrument-number property, not evidence of a second effect
direction. The asymmetry is a property of the bootstrap distribution, so the
intervals are reported as computed and are not forced to symmetry. Because the
legs interval includes zero while IVW is significant, direction agreement across
estimators establishes only that no estimate reverses sign; it establishes
neither magnitude nor significance stability and is not offered as robustness
evidence. These intervals are not re-computed here and no reported value changes.
"""

NOTE_S14 = """

## Interpretive note (X4): overlap denominators are endpoint-specific

The main-text limitations previously wrote a blanket "residual overlap
(<=2.6%)", which reads as though every pair has small overlap. The 2.6% figure
is the knee-OA overlap UPPER BOUND (31,873 / 1,208,397) only. The other pairs use
their own denominators: self-reported OA ~6.9%, and fracture 8.4% of the
fracture sample or up to 70% of the BMD sample (Table S33 Part A tabulates all
three fracture denominators and biases side by side). The main text now says
"overlap (<=2.6% at knee; S14)" and this note supplies the full denominator set.
No reported value changes.
"""

NOTES = {
    "01_predictions_and_falsification.md": ("## Interpretive note (X1-X6)", NOTE_S11),
    "Table_S14_ancestry.md": ("## Interpretive note (X4)", NOTE_S14),
    "Table_S17_sensitivity.md": ("## Interpretive note (X5)", NOTE_S17),
}

# gate assertion flips (exact strings), applied atomically with the manuscript
G310 = [
    ('    "P2-5 hip 改 cross-site 同研究": "restoring P6\'s pre-registered direction",',
     '    "X1 F1 hits registered falsification rule -> P6 fails": "so P6 fails",'),
]
G459 = [
    ('    "two analysis-defined families",\n    "two analysis-defined multiplicity families",\n',
     ''),
    ('    "within two preregistered families",\n    "correction family 1 of two preregistered multiplicity families",',
     '    "within two analysis-defined families",\n    "correction family 1 of two analysis-defined multiplicity families",'),
    ('BAD_BODY = [\n',
     'BAD_BODY = [\n    "two preregistered families",\n    "correction family 1 of two preregistered multiplicity families",\n'),
    ('        for s in ["collider-prone", "two preregistered", "stature proxy",',
     '        for s in ["collider-prone", "two analysis-defined", "stature proxy",'),
    ('"alpha = 0.005 for the ten pairwise contrasts", "preregistered, not selected"]),',
     '"alpha = 0.005 for the ten pairwise contrasts", "analysis-defined, not prospectively preregistered"]),'),
    ('    ck("analysis-defined" in "x analysis-defined y", "F1 detector fires on bad phrase")',
     '    ck("preregistered" in "x preregistered y", "F1 detector fires on bad phrase")'),
    ('  M4  Both multiplicity families are now "preregistered" in Methods L51 and',
     '  M4  Both multiplicity families are now "analysis-defined" in Methods L51 and'),
    ('("S33", S33, ["Interpretive note (M4)", "docs/118_OSF预注册",',
     '("S33", S33, ["Interpretive note (M4→X3)", "docs/118_OSF预注册",'),
]

# figure-script flips (P6/F1 colour+label, verdict disclosure); 9/10 untouched
FIG = [
    ('("P6", "Site-pathway\\ndominance", ["Restored by F1;", "cross-site t2=0"], GREEN, GREEN_F),',
     '("P6", "Site-pathway\\ndominance", ["F1 refutes P6;", "cross-site t2=0"], AMBER, AMBER_F),'),
    ('("F1", "Hip-OA replication", "tests P6",\n        ["b=+0.097;", "OR 1.102", "(1.068-1.136)"], GREEN, GREEN_F, 5),',
     '("F1", "Hip-OA replication", "tests P6",\n        ["b=+0.097 >= knee;", "OR 1.102", "(1.068-1.136)"], AMBER, AMBER_F, 5),'),
    ('        "Verdict: 9/10 executed tests do not refute SOS (F2 partial \\u2014 volume arm untested; "',
     '        "Verdict: 9/10 falsifying tests do not refute the SOS kernel (F2 partial \\u2014 volume arm untested; "'),
]

# ===========================================================================
# FULL-TEXT OLD patterns -- all must reach 0 after apply.
# ===========================================================================
OLD_PATTERNS = {
    "X1-criterion-switch": [
        "F1 demands a knee-like hip effect.",
        "P6's pre-registered direction.",
        "F1 passes its conjunctive criterion.",
        "P6 is therefore restored to its pre-registered directional form.",
        "Restored to the pre-registered directional form",
        "Outcome: F1 passes",
        "of knee-like magnitude",
        "restoring P6",
        "and passed",
    ],
    "X2-geometry-claim": [
        "geometry does not absorb it",
        "does not absorb (mediate) the BMD signal — this formally upgrades F2",
        "the BMD effect survives geometry conditioning, so bone geometry is not the transmission path",
        "knee-OA conditional BMD effect positive in all estimable modes",
    ],
    "X3-preregistered": [
        "two preregistered families",
        "two preregistered multiplicity families",
        "multiplicity families were preregistered",
    ],
    "X4-overlap": ["residual overlap (≤2.6%)"],
    "X6-femur": ["areal BMD (total femur)"],
}

NEW_REQUIRED = [
    "and F1's registered test requires hip ≥ knee.",
    "positive and ≥ knee, so P6 fails.",
    "F1's pre-registered falsification condition (positive AND ≥ knee) was met",
    "multiplicity was controlled within two analysis-defined families",
    "correction family 1 of two analysis-defined multiplicity families",
    "non-informative for direction under weak conditional instruments",
    "positive in four of five estimable modes",
    "and overlap (≤2.6% at knee; S14) is not removable with summary data.",
    "areal BMD (total body).",
    "whose falsification condition was met",
]

SUPP_REQUIRED = {
    "01_predictions_and_falsification.md": [
        "**Fails its pre-registered criterion (F1).**",
        "Outcome: pre-registered falsification condition met → P6 fails",
        "## Interpretive note (X1-X6)",
    ],
    "Table_S14_ancestry.md": ["## Interpretive note (X4)"],
    "Table_S17_sensitivity.md": ["## Interpretive note (X5)"],
}

# statistical / locked strings that MUST remain byte-identical
STAT_LOCK = [
    "observed-versus-corrected difference p<0.05 for 9/10",
    "MR-PRESSO distortion test was significant for 9/10 pairs",
    "the 9/10 significant PRESSO distortion tests",
    'so "9/10" denotes survival among executed tests',
    "F2's decisive arm is unexecuted",
    "Q=6.92, 4 df, p=0.14, τ²=0",
    "conditional F below 4 in all but one mode",
    "β=+0.097", "β=+0.078", "OR 1.102, 1.068–1.136",
]


def words_wl(s):
    return [t for t in s.split() if re.search(r"[^\W_]", t, re.UNICODE)]


def words_narrow(s):
    return re.findall(r"[A-Za-z][A-Za-z0-9'\-]*", s)


def stats_nums(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    return sorted(re.findall(r"\d+\.?\d*", s))


def body_region(t):
    ai = t.find("**Objective.**")
    ci = t.find("**Conclusions.**", ai)
    tail = t[ci:]
    em = re.search(r"\n---", tail)
    ae = ci + (em.start() if em else len(tail))
    leg = t.find("## Figure legends")
    return t[ae:leg]


def apply_triples(text, triples, label, log):
    changed = 0
    for name, old, new in triples:
        if new in text:
            continue  # already applied; also covers prefix-overlapping replacements
        hits = text.count(old)
        if hits == 0:
            log.append(("MISSING", label, name))
            continue
        text = text.replace(old, new)
        changed += hits
        log.append(("APPLIED", label, name, hits))
    return text, changed


def edit_docx(path, triples, label, log):
    zin = zipfile.ZipFile(path, "r")
    items = [(n, zin.read(n)) for n in zin.namelist()]
    zin.close()
    changed = 0
    new_items = []
    para_re = re.compile(r"(<w:p[ >].*?</w:p>)", re.S)
    t_re = re.compile(r"(<w:t(?:\s[^>]*)?>)(.*?)(</w:t>)", re.S)
    for name, data in items:
        if name != "word/document.xml":
            new_items.append((name, data))
            continue
        xml = data.decode("utf-8")

        def fix_para(m):
            nonlocal changed
            pxml = m.group(1)
            ts = list(t_re.finditer(pxml))
            if not ts:
                return pxml
            full = "".join(x.group(2) for x in ts)
            if not full.strip():
                return pxml
            new_full = full
            for tname, old, new in triples:
                if old in new_full and new not in new_full:
                    new_full = new_full.replace(old, new)
                    changed += 1
                    log.append(("DOCX", label, tname))
            if new_full == full:
                return pxml
            first = True
            out = []
            pos = 0
            for x in ts:
                out.append(pxml[pos:x.start()])
                if first:
                    out.append(x.group(1) + new_full + x.group(3))
                    first = False
                else:
                    out.append(x.group(1) + x.group(3))
                pos = x.end()
            out.append(pxml[pos:])
            return "".join(out)

        xml = para_re.sub(fix_para, xml)
        new_items.append((name, xml.encode("utf-8")))
    if changed:
        zout = zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED)
        for name, data in new_items:
            zout.writestr(name, data)
        zout.close()
    return changed


def scan(text):
    out = []
    for group, pats in OLD_PATTERNS.items():
        for p in pats:
            n = text.count(p)
            if n:
                out.append((group, p, n))
    return out


def main():
    apply = "--apply" in sys.argv
    log = []
    src0 = read(SRC)
    mir0 = read(MIRROR)

    # ---- preconditions ----
    assert src0 == mir0, "PRECOND: mirror != source"
    assert ("restoring P6's pre-registered direction" in src0 or
            "positive and ≥ knee, so P6 fails." in src0), "PRECOND: X1 anchor missing"
    assert ("two preregistered families" in src0 or
            "two analysis-defined families" in src0), "PRECOND: X3 anchor missing"

    # ---- baseline full-text scan (source) ----
    base_hits = scan(src0)
    print("[BASELINE] old-pattern hits in docs/08:", len(base_hits))
    for g, p, n in base_hits:
        print("   ", g, "x%d" % n, repr(p[:60]))

    # ---- word/number baseline ----
    b0 = body_region(src0)
    w0_wl, w0_na = len(words_wl(b0)), len(words_narrow(b0))
    n0 = stats_nums(src0)

    # ================= APPLY (working copies) =================
    src = src0
    for grp, triples in (("BODY", BODY), ("LEGEND", LEGEND), ("EMBEDDED", EMBEDDED)):
        src, _ = apply_triples(src, triples, grp, log)

    # supplements (dual copies, byte-identical)
    supp_map = {
        "01_predictions_and_falsification.md": S11,
        "Table_S27_hip_oa_replication.md": S27,
        "Table_S28_geometry_arm.md": S28,
        "Table_S29_osteophyte.md": S29,
        "Table_S33_review_remediation.md": S33,
        # note-only supplements: no replacement triples, but must be carried
        # through the same scan / dual-copy write path.
        "Table_S14_ancestry.md": [],
        "Table_S17_sensitivity.md": [],
    }
    supp_new = {}
    for fn, triples in supp_map.items():
        t = read(os.path.join(SUP_DIRS[0], fn))
        t, _ = apply_triples(t, triples, fn, log)
        if fn in NOTES:
            marker, note = NOTES[fn]
            if marker not in t:
                t = t.rstrip("\n") + "\n" + note
                log.append(("APPEND", fn, marker))
        supp_new[fn] = t

    # gates
    g310 = read(G310_PATH)
    for old, new in G310:
        if new in g310 and old not in g310:
            continue
        if old not in g310:
            log.append(("MISSING", "G310", old[:40]))
        g310 = g310.replace(old, new)
        log.append(("GATE", "G310", new[:40]))
    g459 = read(G459_PATH)
    for old, new in G459:
        if new and new in g459:
            continue  # already applied
        if not new and old not in g459:
            continue  # deletion already applied
        if old not in g459:
            log.append(("MISSING", "G459", old[:40]))
        g459 = g459.replace(old, new)
        log.append(("GATE", "G459", new[:40] if new else "(removed BAD line)"))

    # figure script
    fig = read(FIGSCRIPT)
    for old, new in FIG:
        if new in fig and old not in fig:
            continue
        if old not in fig:
            log.append(("MISSING", "FIG", old[:40]))
        fig = fig.replace(old, new)
        log.append(("FIG", "300", new[:40]))

    # docx working copies
    docx_new = []
    # docx also carries the data-availability sentence, which sits in the
    # md's embedded (non-word-counted) region.
    docx_triples = BODY + LEGEND + [t for t in EMBEDDED if t[0] == "X1-data-avail"]
    for p in DOCX:
        # operate on a temp file to avoid mutating before validation
        import tempfile
        fd, tmp = tempfile.mkstemp(suffix=".docx")
        os.close(fd)
        import shutil
        shutil.copyfile(p, tmp)
        edit_docx(tmp, docx_triples, os.path.basename(p), log)
        docx_new.append(tmp)

    # ================= VALIDATE (before any real write) =================
    print("\n[LOG]")
    for e in log:
        print("   ", e)
    misses = [e for e in log if e[0] == "MISSING"]
    assert not misses, "ABORT: missing anchors: %s" % misses

    b1 = body_region(src)
    d_wl = len(words_wl(b1)) - w0_wl
    d_na = len(words_narrow(b1)) - w0_na
    print("\n[WORD] body delta  wl=%+d  narrow=%+d  (w0 wl=%d na=%d)" % (d_wl, d_na, w0_wl, w0_na))
    assert d_wl <= 0 and d_na <= 0, "ABORT: body word count would increase"

    n1 = stats_nums(src)
    print("[NUM] digits unchanged:", n1 == n0, "(n=%d)" % len(n0))
    if n1 != n0:
        from collections import Counter
        c0, c1 = Counter(n0), Counter(n1)
        diff = {k: (c0.get(k, 0), c1.get(k, 0)) for k in set(c0) | set(c1)
                if c0.get(k, 0) != c1.get(k, 0)}
        print("[NUM] count-delta:", diff)
    assert n1 == n0, "ABORT: numeric multiset changed"

    after = scan(src)
    print("[POST] old-pattern hits in docs/08:", len(after))
    for g, p, n in after:
        print("   ", g, "x%d" % n, repr(p[:60]))
    assert after == [], "ABORT: old phrasings survive in docs/08"

    # all supplements old-pattern-free & dual consistency
    for fn, t in supp_new.items():
        h = scan(t)
        assert h == [], "ABORT: old phrasing in supplement %s: %s" % (fn, h)

    # NEW strings present across the four carriers
    for s in NEW_REQUIRED:
        assert s in src, "ABORT: NEW string missing in docs/08: %s" % s[:60]
    for fn, reqs in SUPP_REQUIRED.items():
        for s in reqs:
            assert s in supp_new[fn], "ABORT: NEW string missing in %s: %s" % (fn, s[:60])

    # locked strings preserved
    for s in STAT_LOCK:
        assert s in src, "ABORT: locked string lost: %s" % s[:60]

    # docx validation via extracted text
    def docx_text(p):
        xml = zipfile.ZipFile(p).read("word/document.xml").decode("utf-8", "replace")
        return re.sub(r"<[^>]+>", "", xml)

    for tmp in docx_new:
        t = docx_text(tmp)
        dh = scan(t)
        if dh:
            print("[DOCX-RESID]", os.path.basename(tmp), dh)
        assert dh == [], "ABORT: old phrasing in docx %s" % tmp
        for s in ["so P6 fails", "F1's registered test requires hip ≥ knee",
                  "two analysis-defined families", "four of five estimable modes"]:
            assert s in t, "ABORT: NEW string missing in docx: %s" % s

    # ---- NEGATIVE self-tests: scanner must fire on injected old strings ----
    for p in ["restoring P6's pre-registered direction.",
              "multiplicity was controlled within two preregistered families",
              "areal BMD (total femur)."]:
        assert scan("benign " + p + " tail"), "NEG-TEST failed: %s" % p
    assert scan("clean text with positive and ≥ knee, so P6 fails.") == [], \
        "NEG-TEST failed: clean text flagged"

    # ================= COMMIT (only if --apply) =================
    if apply:
        write(SRC, src)
        write(MIRROR, src)
        for fn, t in supp_new.items():
            for d in SUP_DIRS:
                write(os.path.join(d, fn), t)
        write(G310_PATH, g310)
        write(G459_PATH, g459)
        write(FIGSCRIPT, fig)
        for tmp, dest in zip(docx_new, DOCX):
            shutil.copyfile(tmp, dest)
            os.remove(tmp)
        print("\nAPPLIED: 4 carriers + dual supplements + gates 310/459 + fig script written.")
        print("NEXT: regenerate S23 figure (python3 code/300_fig_S23_sos_framework.py),")
        print("      then run verify 463 and all gates.")
    else:
        for tmp in docx_new:
            os.remove(tmp)
        print("\nDRY-RUN OK: all assertions passed. Re-run with --apply to write.")


if __name__ == "__main__":
    main()
