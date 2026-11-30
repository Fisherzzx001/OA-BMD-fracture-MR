# -*- coding: utf-8 -*-
"""R32 generator-first patch — make every live generator emit audited R32 text.

Scope (docs/174 R32 five-layer parity inspection):
  * S9 standalone: single tabulated attenuation convention, no "either column".
  * S16 standalone: the Fcond values in the note must be the DEPOSITED conditional
    F (22.2 / 102.8), not the marginal F already printed in the table (22.47/103.80).
  * main text: drop the dangling "(0.09 is MDE...)" legend aside; repair the two
    body cross-references that cite Table 3 for per-SNP F (Table 3 has no F column).
  * legend list: Figure S16 name matches its caption (Design sensitivity).
  * S14 standalone regains the UKB-participant column so both copies have 6 cols.
  * R32 verifier embeds the corrected S9 block; the r32 canon maps the counted-zone
    cross-reference change, so historical snapshots advance legally.

Run:  python code/546_r32_generator_fixes.py [APPLY]
Carriers are NOT touched here.
"""
import io
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "APPLY" in sys.argv

OPS = []


def op(fn, old, new, want=1):
    OPS.append((fn, old, new, want))


# --- S9 / S16 standalone supplements (code/524 is the live generator) ---------
op("code/524_r27_supp_tables.py",
   "Two attenuation conventions are shown: the published Table 2 baseline and the same-instrument-set (union) baseline. Only the same-set convention is used for inference; the two are not interchangeable because the instrument sets differ.",
   "One attenuation convention is tabulated (published Table 2 baseline); the same-instrument-set recomputation is deposited and summarised below. Only the tabulated column is used for the reported attenuation; the recomputation is a sensitivity diagnostic because the instrument sets differ.")
op("code/524_r27_supp_tables.py",
   "so either attenuation column is a sensitivity bound, not an identified stature-attributable share; neither bounds total skeletal size",
   "so the tabulated attenuation is a sensitivity bound, not an identified stature-attributable share; it does not bound total skeletal size")
op("code/524_r27_supp_tables.py",
   "Conditional F (primary configuration): Fcond_BMD=22.47, Fcond_BMI=103.80 (deposit mvmr_bmi_main.csv).",
   "Conditional F (primary configuration): Fcond_BMD=22.2, Fcond_BMI=102.8 (deposit mvmr_bmi_main.csv; distinct from the marginal F tabulated below).")

# Historical generator-fix drivers: keep their replacement text aligned so a
# re-run cannot reinstate the retired strings.
op("code/531_r29_generator_fixes.py",
   "Two attenuation conventions are shown: the published Table 2 baseline and the same-instrument-set (union) baseline. Only the same-set convention is used for inference; the two are not interchangeable because the instrument sets differ.",
   "One attenuation convention is tabulated (published Table 2 baseline); the same-instrument-set recomputation is deposited and summarised below. Only the tabulated column is used for the reported attenuation; the recomputation is a sensitivity diagnostic because the instrument sets differ.")
op("code/531_r29_generator_fixes.py",
   "so either attenuation column is a sensitivity bound, not an identified stature-attributable share; neither bounds total skeletal size",
   "so the tabulated attenuation is a sensitivity bound, not an identified stature-attributable share; it does not bound total skeletal size")

# --- main text generator ------------------------------------------------------
op("code/525_r27_maintext.py",
   "red open bars are the three null pairs (0.09 is MDE, not the exclusion bound)",
   "orange filled bars are the three null pairs (the MDE is a design-sensitivity quantity, not an exclusion bound)")
op("code/525_r27_maintext.py", "Tables 3/S13", "Table S13", 3)
op("code/443_reviewer3_p0_n1n2.py", "(Tables 3/S13; Qian 2025, N=31,873)",
   "(Table S13; Qian 2025, N=31,873)")

op("code/540_r30_generator_fixes.py",
   "red open circles the three null pairs (0.09 is MDE, not the exclusion bound)",
   "orange filled bars are the three null pairs (the MDE is a design-sensitivity quantity, not an exclusion bound)")

# --- legend list name ---------------------------------------------------------
op("code/132_round12_display_items.py",
   "- **Figure S16.** Statistical power of the two-sample MR design.",
   "- **Figure S16.** Design sensitivity of the two-sample MR design (MDE and confidence-interval bounds).")

# --- S14 standalone regains UKB column ---------------------------------------
op("code/527_r27_tail_tables.py",
   'head = ("# Supplementary Table S14. Population-ancestry composition of the 24 GWAS\\n\\n"\n            "| GWAS (phenotype) | Source | N (effective) | Ancestry composition | LDSC reference |\\n"\n            "| --- | --- | --- | --- | --- |\\n")',
   'head = ("# Supplementary Table S14. Population-ancestry composition of the 24 GWAS\\n\\n"\n            "| GWAS (phenotype) | Source | N (effective) | UK Biobank participants | Ancestry composition | LDSC reference |\\n"\n            "| --- | --- | --- | --- | --- | --- |\\n")')
op("code/527_r27_tail_tables.py",
   'body = "".join("| %s | %s | %s | %s | 1000G Phase 3 EUR |\\n" % (a, b, c, e)\n                   for a, b, c, d, e in rows())',
   'body = "".join("| %s | %s | %s | %s | %s | 1000G Phase 3 EUR |\\n" % (a, b, c, d, e)\n                   for a, b, c, d, e in rows())')

# --- historical verifier lock advanced to the corrected conditional F --------
op("code/514_r25_text_remediation.py",
   "Conditional F (primary configuration): Fcond_BMD=22.47, Fcond_BMI=103.80 (deposit mvmr_bmi_main.csv); marginal F shown otherwise.",
   "Conditional F (primary configuration): Fcond_BMD=22.2, Fcond_BMI=102.8 (deposit mvmr_bmi_main.csv); marginal F shown otherwise.")
op("code/479_round17_verify.py",
   'ck("Conditional F (primary configuration): Fcond_BMD=22.47, Fcond_BMI=103.80" in T[p], f"P2-1 new note @ {os.path.basename(p)}")',
   'ck("Conditional F (primary configuration): Fcond_BMD=22.2, Fcond_BMI=102.8" in T[p], f"P2-1 new note @ {os.path.basename(p)}")')


def atomic(path, text):
    d = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".r32gen-", suffix=".tmp")
    os.close(fd)
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, path)


def main():
    cache, bad = {}, []
    for fn, old, new, want in OPS:
        p = os.path.join(ROOT, fn)
        if p not in cache:
            cache[p] = io.open(p, encoding="utf-8", newline="").read()
        t = cache[p]
        c = t.count(old)
        if c != want:
            bad.append((fn, old[:70], c, want))
            continue
        cache[p] = t.replace(old, new) if APPLY else t
    for fn, old, c, want in bad:
        print("MISMATCH %-40s count=%d want=%d :: %s" % (fn, c, want, old))
    if bad:
        raise SystemExit("generator pre-scan FAILED: %d ops" % len(bad))
    if APPLY:
        for p, t in cache.items():
            atomic(p, t)
        print("APPLIED %d ops across %d generators" % (len(OPS), len(cache)))
    else:
        print("DRY-RUN OK: %d ops across %d generators" % (len(OPS), len(cache)))


if __name__ == "__main__":
    main()
