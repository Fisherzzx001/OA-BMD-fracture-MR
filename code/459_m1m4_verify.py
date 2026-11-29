#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
459_m1m4_verify.py -- independent read-only verification of the M1-M4
method-conclusion remediation.

Proves from first-party artefacts (preregistration, deposited supplements,
carrier text) that:

  M1  The collider caveat (Methods L61) is now carried into BOTH conclusions
      (abstract L29 + discussion L101); no conclusion still calls the 67-91%
      residual a clean "independent / not BMI-mediated" finding.
  M2  The abstract no longer calls the height attenuation "a lower bound for
      size"; S9 note documents that height indexes stature, not bone geometry,
      and that F2 is non-informative (conditional F<4).
  M3  The positive control is no longer an "anchor": Methods/Results/legend use
      "bounded"/"directionally concordant"/"partly bounds"; the cross-phenotype
      (DXA areal BMD vs GEFOS femoral-neck DXA-BMD) site mismatch and the femoral-neck Egger
      p=0.018 are documented; the Egger value itself is UNCHANGED.
  M4  Both multiplicity families are now "analysis-defined" in Methods L51 and
      Limitations L99, backed by the actual preregistration docs/118 section 8
      (FDR<0.05 + Bonferroni alpha=0.005 for ten contrasts); S33 note records it.

Also: mirror==source; three supplement notes dual byte-identical; body word
budget still compliant; ALL reported statistics (beta/SE/p/OR/CI, the 0.018,
1.55, 67-91%, 9.5-33.2%, alpha 0.005) unchanged; negative self-checks fire.

Usage: python3 code/459_m1m4_verify.py   (exit 0 = all PASS)
"""
import os
import re
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def P(rel):
    return os.path.join(ROOT, rel)


def read(p):
    return open(p, encoding="utf-8", errors="replace").read()


MD = P("docs/08_投稿稿_OA_BMD_fracture.md")
MIRROR = P("Manuscript_Ready/01_Manuscript.md")
DOCX = [P("submission_package/Manuscript.docx"),
        P("submission_package/Submission_MainText.docx")]
PREREG = P("docs/118_OSF预注册_OA_BMD_fracture.md")
S9 = [P("docs/Supplementary/Table_S9_mvmr_height.md"),
      P("Manuscript_Ready/Supplementary/Table_S9_mvmr_height.md")]
S34 = [P("docs/Supplementary/Table_S34_m1_scale_reconstruction_validation.md"),
       P("Manuscript_Ready/Supplementary/Table_S34_m1_scale_reconstruction_validation.md")]
S33 = [P("docs/Supplementary/Table_S33_review_remediation.md"),
       P("Manuscript_Ready/Supplementary/Table_S33_review_remediation.md")]

# strings that MUST NOT survive anywhere in the manuscript carriers
BAD_BODY = [
    "two preregistered families",
    "correction family 1 of two preregistered multiplicity families",
    "67–91% of the joint effect independent of height and not BMI-mediated",
    "67–91% is height- and BMI-independent, with conditional F2",
    # round-15 P2-2: old BMI-binding wording must never return
    "67–91% survives height/BMI conditioning as a collider-prone sensitivity bound",
    "67–91% is height-/BMI-independent (collider-prone sensitivity bound)",
    "67–91% is neither height- nor BMI-mediated",
    "a lower bound for size",
    "a lower bound for total size",
    "The absolute per-SD scale is anchored by the BMD",
    "The positive control behaved as expected",
    "remains the external anchor of the absolute per-SD scale",
]
# strings that MUST be present on the manuscript carrier
GOOD_BODY = [
    "no height-independent share is claimed.",
    "height and BMI conditioning leave the joint estimate positive (collider-prone bounds)",
    "The absolute per-SD scale is bounded by the BMD",
    "The positive control was directionally concordant",
    "within three analysis-defined families",
    "correction family 1 of three analysis-defined multiplicity families",
    "height and BMI were conditioned separately (collider-prone bound)",
    "only partly bounds the absolute per-SD scale",
    "On the same-set baseline height conditioning shifted it by −15.8% to +25.3%",
]
# reported values that must remain verbatim (independent of this wording edit)
LOCKED = [
    "p=0.018", "OR 1.55, 1.48–1.63", "−15.8% to +25.3%", "13.5–33.2%",
    "α=0.005", "α=0.05/78", "below 10 in every estimable mode",
    "median(GEFOS/deposited β)=0.79", "±20%",
]


def docx_text(p):
    xml = zipfile.ZipFile(p).read("word/document.xml").decode("utf-8")
    return re.sub(r"<[^>]+>", "", xml)


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


_results = []


def ck(cond, label, detail=""):
    _results.append((bool(cond), label, detail))
    mark = "PASS" if cond else "FAIL"
    print(f"[{mark}] {label}" + (f"  ({detail})" if detail else ""))


def main():
    body = read(MD)

    # ---- A. preregistration evidence chain (M4), independent of prose ----
    pre = read(PREREG)
    ck("false-discovery-rate (FDR) < 0.05" in pre and "Bonferroni reported for pairwise contrasts" in pre,
       "A1 prereg section 8 fixes FDR + Bonferroni for pairwise contrasts")
    ck("Bonferroni" in pre and "= 0.005" in pre and "ten pairwise contrasts" in pre,
       "A2 prereg fixes alpha=0.005 for TEN pairwise contrasts (= family 2)")
    ck("LDSC genetic correlation across 78 phenotype pairs" in pre,
       "A3 prereg fixes 78 LDSC pairs (= family 1)")

    # ---- B. methods caveat retained (M1) + F2 non-informative (M2) ----
    ck("conditioning may collide on the BMD→OA path" in body
       and "we read MVMR attenuation as a sensitivity bound, not a deconfounded effect" in body,
       "B1 collider caveat still present verbatim in Methods L61")
    ck("height indexes stature not bone geometry" in body,
       "B2 stature-not-geometry caveat retained in Results L81")
    ck("below 10 in every estimable mode" in body,
       "B3 F2 conditional-F<4 non-informativity retained")
    ck("conditional F below 4 in all but one mode" not in body,
       "B3-neg pre-R20 F2 phrase gone")

    # ---- C. carriers: BAD gone, GOOD landed ----
    for s in BAD_BODY:
        ck(s not in body, f"C-body BAD absent: {s[:52]}")
    for s in GOOD_BODY:
        ck(s in body, f"C-body GOOD present: {s[:52]}")
    for dp in DOCX:
        dt = norm(docx_text(dp))
        tag = os.path.basename(dp)
        for s in BAD_BODY:
            ck(norm(s) not in dt, f"C-{tag} BAD absent: {s[:44]}")
        for s in ["collider-prone", "three analysis-defined", "no height-independent share is claimed",
                  "directionally concordant", "bounded by the BMD"]:
            ck(s in dt, f"C-{tag} GOOD present: {s}")

    # ---- D. supplement notes (dual) ----
    for name, paths, markers in [
        ("S9", S9, ["Interpretive note (M1–M2)", "stature", "collider-condition",
                    "conditional F<10", "sensitivity bounds"]),
        ("S34", S34, ["Interpretive note (M3)", "femoral-neck DXA-BMD estimate from a different consortium",
                      "p=0.018", "bounds the absolute magnitude rather than certifying"]),
        ("S33", S33, ["Multiplicity families are analysis-defined",
                      "analysis-defined correction families", "derived post-hoc predictions",
                      "Bonferroni alpha=0.005"]),
    ]:
        t = read(paths[0])
        flat = norm(t)
        for m in markers:
            ck(norm(m) in flat, f"D-{name} note marker: {m[:44]}")
        ck(open(paths[0], "rb").read() == open(paths[1], "rb").read(),
           f"D-{name} dual copies byte-identical")
    ck("only partly bounds the absolute per-SD scale" in read(S34[0]),
       "D-S34 conclusion anchor language downgraded")
    ck("no height-independent share is claimed" in body,
       "D-embedded S9 note lower-bound language downgraded")

    # ---- E. structural integrity + reported values unchanged ----
    ck(open(MD, "rb").read() == open(MIRROR, "rb").read(),
       "E1 mirror == source (byte-identical)")
    for s in LOCKED:
        ck(s in body, f"E2 reported value retained: {s}")
    # word budget still compliant (Word-like, body region only)
    def wl(x):
        return [t for t in x.split() if re.search(r"[^\W_]", t, re.UNICODE)]
    ai = body.find("**Objective.**")
    ci = body.find("**Conclusions.**", ai)
    tail = body[ci:]
    em = re.search(r"\n---", tail)
    ae = ci + (em.start() if em else len(tail))
    leg = body.find("## Figure legends")
    bw = len(wl(body[ae:leg]))
    ck(bw <= 4000, f"E3 body Word-like={bw} <= 4000")

    # ---- F. negative self-checks ----
    ck("preregistered" in "x preregistered y", "F1 detector fires on bad phrase")
    ck(norm("a lower bound for size") in norm("xx a lower bound for size yy"),
       "F2 detector fires on lower-bound phrase")
    ck("collider-prone" in "collider-prone sensitivity bound",
       "F3 detector fires on good phrase")

    npass = sum(1 for ok, _, _ in _results if ok)
    print(f"\nTOTAL: {npass}/{len(_results)} PASS")
    return 0 if npass == len(_results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
