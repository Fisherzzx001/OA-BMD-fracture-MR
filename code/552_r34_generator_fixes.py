#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R34 generator-first fixes: phrase-level semantic downgrades.

All OPS advance the CURRENT generator text to the R34 wording so that rerunning
any upstream generator cannot revert the R34 carrier edits.  Every op is word-
and-digit-neutral in counted zones (see 553 carrier script + r34_canon).

Run:  python code/552_r34_generator_fixes.py          # dry-run
      python code/552_r34_generator_fixes.py --apply  # write
"""
import io, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "--apply" in sys.argv
OPS = []

def op(fn, old, new, want=1):
    OPS.append((fn, old, new, want))

# ---------------------------------------------------------------- abstract
op("code/525_r27_maintext.py",
   "no trial has shown that raising BMD slows structural progression.",
   "no clean BMD-raising intervention has yet established slowed structural progression.")
op("code/525_r27_maintext.py",
   "A second OA definition (self-reported) reproduced direction at all ten sites (9/10 at α=0.005, exploratory; median OR 1.14).",
   "A second, overlap-prone OA definition (self-reported) was direction-concordant at ten sites (9/10 at α=0.005, exploratory; median OR 1.14).")
op("code/525_r27_maintext.py",
   "Reverse estimates excluded only |β| above their CI bounds.",
   "Reverse estimates excluded only |β| above scale-matched CI bounds.")
op("code/525_r27_maintext.py",
   "with BMD→fracture as positive control.",
   "with BMD→fracture control; European-only instruments; no cross-ancestry replication.")
op("code/525_r27_maintext.py",
   "The joint effect is modest per SD (OR 1.06–1.15 at the ten prespecified sites, ±20% scale uncertainty; 1.08–1.19 under a bounded inflation of 27%) at a ubiquitous exposure.",
   "The joint effect is modest per SD (OR 1.06–1.15 at ten sites, ±20% scale uncertainty; 1.08–1.19 under bounded inflation of 27%) at a ubiquitous exposure.")
# abstract design source (early generator + final QC lock)
op("code/133_round12_abstract_structured.py",
   "with BMD→fracture as positive control, multivariable MR conditioning on height",
   "with BMD→fracture control; European-only instruments, no cross-ancestry replication; multivariable MR conditioning on height")
op("code/182_final_qc.py",
   '"with BMD→fracture as positive control." in t, ""',
   '"with BMD→fracture control; European-only instruments; no cross-ancestry replication." in t, ""')
op("code/529_advance_r28_gates.py",
   "'\"with BMD→fracture as positive control.\"', \"abstract Design\"",
   "'\"with BMD→fracture control; European-only instruments; no cross-ancestry replication.\"', \"abstract Design\"")

# ---------------------------------------------------------------- methods
op("code/525_r27_maintext.py",
   "**Second OA definition.** The same instrument sets were run against self-reported OA (38,472 cases) with identical harmonisation and estimator, scaled by its own case fraction (K=0.083) and not overlap-corrected (Table S38).",
   "**Second OA definition.** The same instrument sets were run against self-reported OA (38,472 cases) with identical harmonisation and estimator, scaled by its own case fraction (K=0.083), overlap-prone, uncorrected (Table S38).")
op("code/524_r27_supp_tables.py",
   "The table tests direction across OA definitions; its OR is descriptive and not overlap-corrected.",
   "The table tests direction across OA definitions; its OR is descriptive, overlap-prone and uncorrected.")
op("code/540_r30_generator_fixes.py",
   "The table tests direction across OA definitions; its OR is descriptive and not overlap-corrected.",
   "The table tests direction across OA definitions; its OR is descriptive, overlap-prone and uncorrected.")
op("code/541_r30_carrier_remediation.py",
   "The table tests direction across OA definitions; its OR is descriptive and not overlap-corrected.",
   "The table tests direction across OA definitions; its OR is descriptive, overlap-prone and uncorrected.")

# ---------------------------------------------------------------- results
op("code/525_r27_maintext.py",
   "Against self-reported OA the direction held at every site, 9/10 at exploratory α (median OR 1.14; I² 21–45%; Table S38).",
   "An overlap-prone second OA definition held direction at every site, 9/10 at α=0.005, exploratory (median OR 1.14; I² 21–45%; Table S38).")
op("code/310_assert_no_regression.py",
   '"A EUR-only knee-OA MR (FinnGen) confirmed direction at all five sites"',
   '"A EUR-only knee-OA MR (FinnGen) showed direction at all five sites"', 2)
op("code/452_n8n11_remediation.py",
   "A EUR-only knee-OA MR (FinnGen) confirmed the direction at all five sites (OR/SD 1.06–1.12; S35, not independent replication).",
   "A EUR-only knee-OA MR (FinnGen) showed the direction at all five sites (OR/SD 1.06–1.12; S35, within-ancestry consistency, not replication).")
op("code/453_n8n11_gate_fix.py",
   '"A EUR-only knee-OA MR (FinnGen) confirmed the direction at all five sites"',
   '"A EUR-only knee-OA MR (FinnGen) showed the direction at all five sites"')
op("code/179_compress_words.py",
   "with knee OA none reached PP.H4≥0.8 (median 0.005, 0/31)",
   "with knee OA none met PP.H4≥0.8 (median 0.005, 0/31; low power)", 2)

# ---------------------------------------------------------------- discussion
op("code/525_r27_maintext.py",
   "pleiotropy-aware evidence links genetically higher BMD to higher knee-OA risk (7/10 nominal and 5/10 family-wise under random-effects IVW; 6/10 and 3/10 after height, 8/10 and 4/10 after BMI; 10/10 in direction for self-reported OA) and lower fracture risk.",
   "direction-concordant evidence links genetically higher BMD to higher knee-OA risk (7/10 nominal and 5/10 family-wise under random-effects IVW; 6/10 and 3/10 after height, 8/10 and 4/10 after BMI; 10/10 concordant in overlap-prone self-reported OA) and lower fracture risk.")
op("code/349_apply_p1p2_remediation.py",
   "an internal BMD–fracture positive control partly calibrated against GEFOS",
   "an internal BMD–fracture control partly calibrated against GEFOS")
op("code/442_reviewer2_remediation.py",
   "The sex-stratified F8 MR was positive in both sexes (F-vs-M p=0.029 and 0.006), with no ",
   "The sex-stratified F8 MR was positive in both sexes (F-vs-M p=0.029 and 0.006; direction only), with no ", 2)
op("code/525_r27_maintext.py",
   "A post-hoc hypothesis, the Systemic Osteogenic Set-point (SOS; Figs. S21, S23), adds one falsifiable discriminator",
   "A post-hoc interpretive hypothesis, the Systemic Osteogenic Set-point (SOS; Figs. S21, S23), adds one exploratory discriminator")
op("code/500_r22_p2_remediation.py",
   "They are an interpretive framework, not the central hypothesis.",
   "They are an exploratory framework, not the central hypothesis.")
op("code/525_r27_maintext.py",
   "**Conclusion.** Genetically higher BMD tracks lower fracture and, on the pleiotropy-aware evidence, higher knee-OA risk (7/10 nominal and 5/10 family-wise under random-effects IVW; 6/10 and 3/10 after height, 8/10 and 4/10 after BMI), a direction reproduced by the self-reported OA definition (10/10). The effect was observed consistently at all ten prespecified sites (areal BMD);",
   "**Conclusion.** Genetically higher BMD tracks lower fracture and, on the direction-concordant evidence, higher knee-OA risk (7/10 nominal and 5/10 family-wise under random-effects IVW; 6/10 and 3/10 after height, 8/10 and 4/10 after BMI), a direction concordant in the overlap-prone self-reported definition (10/10). Direction held at all ten sites (areal BMD);")
op("code/508_r23_verify.py",
   '"The effect was consistent across all ten prespecified sites" in md,',
   '"Direction held at all ten sites" in md,')

# ---------------------------------------------------------------- data availability (P0)
op("code/509_r24_full_remediation.py",
   "The archived code release is v2.8.",
   "The Zenodo v2.9 archive contains the submitted version; the analysis reported here is pinned to the repository commit identified in the packaged SOURCE_VERSION.txt with per-file SHA256 hashes.")

# ---------------------------------------------------------------- figure legend (P1-5)
op("code/514_r25_text_remediation.py",
   "BMD positively associated with knee OA under pleiotropy-robust estimators",
   "BMD positively associated with knee OA with estimator sign concordance only", 2)


def main():
    cache = {}
    bad = []
    for fn, old, new, want in OPS:
        p = os.path.join(ROOT, fn)
        if p not in cache:
            cache[p] = io.open(p, encoding="utf-8", newline="").read()
        c = cache[p].count(old)
        if c != want:
            bad.append((fn, old[:72], c, want))
        elif APPLY:
            cache[p] = cache[p].replace(old, new)
    for fn, msg, c, want in bad:
        print(f"MISMATCH {fn} count={c} want={want} :: {msg}")
    if bad:
        raise SystemExit(1)
    if APPLY:
        for p, text in cache.items():
            io.open(p, "w", encoding="utf-8", newline="\n").write(text)
        print(f"APPLIED {len(OPS)} ops across {len(cache)} generators")
    else:
        print(f"DRY-RUN OK: {len(OPS)} ops across {len(cache)} generators")

if __name__ == "__main__":
    main()
