# -*- coding: utf-8 -*-
"""Round-19 P1-A..G + P2 atomic remediation, generators already fixed by code/486.

Default dry-run. APPLY=1 writes atomically after all pre-assertions pass.

Hard invariants enforced before ANY write:
  * docs/08 digit-token multiset unchanged (n=3776): every op is digit-neutral;
    the final Counter is compared against git HEAD.
  * abstract word count 344 and body count 3994 unchanged: abstract ops net 0,
    body ops net 0 (verified below).
  * mirror byte-identical; supplementary dual copies byte-identical.
  * no reported beta/SE/p/OR/CI touched.
"""
import os, re, sys, subprocess
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = os.environ.get("APPLY") == "1"
P = lambda r: os.path.join(ROOT, r)

def read(p): return open(P(p), encoding="utf-8").read()
def W(s): return [t for t in s.split() if re.search(r"[^\W_]", t, re.UNICODE)]
def D(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    return Counter(re.findall(r"\d+\.?\d*", s))

MD = "docs/08_投稿稿_OA_BMD_fracture.md"
MIR = "Manuscript_Ready/01_Manuscript.md"
S11 = ["docs/Supplementary/01_predictions_and_falsification.md",
       "Manuscript_Ready/Supplementary/01_predictions_and_falsification.md"]
S33 = ["docs/Supplementary/Table_S33_review_remediation.md",
       "Manuscript_Ready/Supplementary/Table_S33_review_remediation.md"]
S35 = ["docs/Supplementary/Table_S35_eur_only_mr.md",
       "Manuscript_Ready/Supplementary/Table_S35_eur_only_mr.md"]
PRE = "preprint_package/02_OSF预注册_PREREG.md"
ROOTREADME = "README.md"

# ---------------- docs/08 counted-zone ops (net 0 / digit-neutral) ----------------
MD_OPS = [
    # ABSTRACT (net 0)
    ("A", "P1E-objective",
     "We quantified genetic sharing and MR effect estimates across 13 phenotypes, then examined",
     "We quantified genetic sharing across 13 phenotypes, with MR in seven, then examined", 1),
    ("A", "P1B-abstract",
     "under random effects 2 of 5 remained significant.",
     "under random effects 2/5 nominal, not family-wise confirmed.", 1),
    ("A", "P1D-abstract",
     "MRlap moved all ten estimates further from the null (median 20.5%), reversing none.",
     "MRlap moved ten from the null (median 20.5%): two reverse pairs nominal, unconfirmed; none reversed.", 1),
    ("A", "C-a3",
     "Further configurations conditioned on height and BMI separately, applied MRlap overlap correction, and reverse MR.",
     "Further configurations conditioned on height and BMI, applied MRlap correction, and reverse MR.", 1),
    # BODY (net 0)
    ("B", "P1B-disc+conc",
     "(2/5 sites significant under random-effects IVW)",
     "(2/5 nominal under random-effects IVW; family-wise unconfirmed)", 2),
    ("B", "P1D-results",
     "Knee OA as exposure gave non-significant effects on total-body BMD",
     "Knee OA as exposure gave non-significant effects on total-body BMD in primary MR", 1),
    ("B", "P2-4-sex",
     "(F-vs-M p=0.029 and 0.006; direction, not magnitude, consistent)",
     "(F-vs-M p=0.029 and 0.006; both positive, sex contrast opposite by OA definition)", 1),
    ("B", "P2-0a-strengths",
     "dual FDR/Bonferroni correction",
     "family-wise and FDR correction", 1),
    ("B", "C-b1",
     "The IVW estimate is therefore not read as a single clean causal parameter",
     "The IVW estimate is not read as a single clean causal parameter", 1),
    ("B", "C-b2",
     "one non-exclusive explanation is partial mediation by skeletal size",
     "one explanation is partial mediation by skeletal size", 1),
    ("B", "C-b3",
     "This descriptive separation is explicitly neutral about whether",
     "This descriptive separation is neutral about whether", 1),
    ("B", "C-b4",
     "so attenuation reflects size confounding, not dilution by a null covariate.",
     "so attenuation is size-consistent, not simple dilution.", 1),
    ("B", "C-b8",
     "the reverse estimates exclude only |β| above 0.090–0.105;",
     "reverse estimates exclude only |β| above 0.090–0.105;", 1),
    ("B", "C-b11",
     "but strontium inflates DXA areal BMD as a measurement artefact and is restricted for cardiovascular risk",
     "but strontium inflates DXA BMD as an artefact and is restricted for cardiovascular risk", 1),
    # HIGHLIGHTS (word-free for abstract/body count, digit-neutral)
    ("H", "P1B-high1",
     "Genetically predicted higher BMD raises knee-OA risk (2/5 sites) and lowers fracture.",
     "Higher BMD raises knee-OA risk (2/5 nominal) and lowers fracture.", 1),
    ("H", "P1B-high2",
     "BMD→OA was positive at all five analysed sites; 2 of 5 held under random effects.",
     "BMD→OA positive at all five sites; 2/5 nominal under random effects.", 1),
    # AFTER-LEGEND (word-free, digit-neutral)
    ("F", "P1C-S27-inline",
     "Steiger-type directionality +0.312.",
     "An earlier aggregate-R² directionality ratio of +0.312 was withdrawn; Table S13 reports the verified Steiger z.", 1),
    ("F", "P2-2-S35-title",
     "European-only knee-osteoarthritis MR replication of BMD → knee OA",
     "European-only knee-osteoarthritis MR consistency check of BMD → knee OA", 1),
    ("F", "P2-3-S35-egger",
     "small-sample artefact",
     "low-power, interpretation-uncertain estimate", 1),
    ("F", "P2-7-table1-footnote",
     "their standard errors are given in Table S30c.",
     "their standard errors are given in the deposited LDSC heritability-and-correlation CSV.", 1),
]

# ---------------- supplementary / generator-linked ops ----------------
FILE_OPS = {
    "docs/Supplementary/01_predictions_and_falsification.md": [
        ("P1A-register", "the ten falsifying tests (F1–F10) registered before execution",
         "the ten falsifying tests (F1–F10) declared as registered extensions within a retrospectively deposited framework, after the primary analyses were completed", 1),
        ("P1A-prospective", "Prospective same-pipeline hip estimate",
         "Registered-extension same-pipeline hip estimate", 1),
        ("P1A-criterion", "pre-registered criterion",
         "criterion registered within that retrospective framework", 1),
        ("P2-1-F9", "both contrasts negative", "both contrasts positive but non-significant", 1),
    ],
    "docs/Supplementary/Table_S33_review_remediation.md": [
        ("P1D-S33", "the '2/5 under random effects' figure is reported for both families rather than presented as a family-2 pass.",
         "the '2/5 under random effects' figure is reported for both families rather than presented as a family-2 pass. In the MRlap overlap sensitivity (a different, pruned instrument set) two reverse MR pairs are nominally significant (observed-effect p≈0.013 and p≈0.010; bias-corrected p≈0.011 and p≈0.009); both are above the prespecified pairwise Bonferroni threshold and are reported as nominal, not confirmed, reverse signals.", 1),
    ],
    "docs/Supplementary/Table_S35_eur_only_mr.md": [
        ("P2-2-S35-ind", "European-only knee-osteoarthritis MR replication",
         "European-only knee-osteoarthritis MR consistency check", 1),
        ("P2-3-S35-ind1", "not an independent replication",
         "not an independent cohort replication", 2),
    ],
    "preprint_package/02_OSF预注册_PREREG.md": [
        ("P2-10-H5", "OA 与骨折之间无显著遗传相关（r_g ≈ 0，预期零结果）。",
         "两种 OA 定义与骨折的遗传相关方向可能不同；未作方向性预测（该草案已被 docs/118 回顾性注册取代）。", 1),
    ],
    "README.md": [
        ("P1G-root-title1", "**Genetically higher BMD raises knee osteoarthritis risk yet protects against fracture on pleiotropy-robust evidence**",
         "**Genetically higher BMD is associated with higher knee-osteoarthritis risk yet lower fracture risk: pleiotropy-aware Mendelian-randomisation evidence**", 1),
        ("P1G-root-title2", "Genetically higher BMD raises knee osteoarthritis risk yet protects against fracture on pleiotropy-robust evidence. *Osteoarthritis and Cartilage*. (submitted).",
         "Genetically higher BMD is associated with higher knee-osteoarthritis risk yet lower fracture risk: pleiotropy-aware Mendelian-randomisation evidence. *Osteoarthritis and Cartilage*. (submitted).", 1),
        ("P1G-root-supp", "supplementary tables S8–S11, the STROBE-MR checklist, and the SOS-theory predictions/falsifying tests",
         "supplementary tables S8–S9, S12–S17, S25–S36, the STROBE-MR checklist, and the SOS-theory predictions/falsifying tests", 1),
    ],
}

def zones(t):
    ai = t.find("**Objective.**")
    ci = t.find("**Conclusions.**", ai)
    tail = t[ci:]
    em = re.search(r"\n---", tail)
    ae = ci + (em.start() if em else len(tail))
    leg = t.find("## Figure legends")
    body = "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
    return t[ai:ae], body

def apply_ops(text, ops, label):
    for _, lab, old, new, exp in ops:
        c = text.count(old)
        if c == exp:
            text = text.replace(old, new)
        elif c == 0 and text.count(new) == exp:
            pass
        else:
            raise AssertionError(f"{label}/{lab}: count={c} exp={exp}")
    return text

def main():
    print("=" * 82)
    print("code/487 — round-19 carrier remediation (dry-run unless APPLY=1)")
    print("=" * 82)
    staged = {}
    head = subprocess.check_output(["git","show","HEAD:"+MD], cwd=ROOT).decode("utf-8")
    src = read(MD)
    # pre-assert invariants on baseline
    assert D(head) == D(src), "baseline multiset drift"
    za, zb = zones(src)
    print(f"  baseline abstract={len(W(za))} body={len(W(zb))} multiset={sum(D(src).values())}")

    # staged MD ops
    ns = apply_ops(src, MD_OPS, MD)
    na, nb = zones(ns)
    print(f"  post-op  abstract={len(W(na))} body={len(W(nb))} multiset={sum(D(ns).values())}")
    assert len(W(na)) == len(W(za)) == 344, "abstract word drift"
    assert len(W(nb)) == len(W(zb)) == 3994, "body word drift"
    assert D(ns) == D(head), "digit multiset drift"
    staged[MD] = ns
    staged[MIR] = ns  # byte mirror

    # supplementary / other files
    for path, ops in FILE_OPS.items():
        t = read(path)
        staged[path] = apply_ops(t, [(None,)+o for o in ops], path)
        print(f"  OK {path}: {len(ops)} ops")

    # dual-copy propagation: S11/S33/S35 from docs side to MR side
    for docs, mr in [(S11[0],S11[1]), (S33[0],S33[1]), (S35[0],S35[1])]:
        staged[mr] = staged[docs]

    print(f"\nRESULT: {len(staged)} files staged; all invariants PASS")
    if APPLY:
        for path, txt in staged.items():
            open(P(path), "w", encoding="utf-8", newline="\n").write(txt)
            print("  WROTE", path)
    return 0

if __name__ == "__main__":
    sys.exit(main())
