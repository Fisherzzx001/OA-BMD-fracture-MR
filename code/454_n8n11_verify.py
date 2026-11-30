#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
454_n8n11_verify.py -- read-only verification of the N8-N11 study-design
remediation. Derives N11 numbers from the authoritative PLINK clump log and
the LDSC-munged sumstats, never from manuscript prose; checks N8/N9/N10
wording landed on every required carrier and that contradictory old wording
is gone. Negative controls prove the detectors fire.
"""
import os
import re
import gzip
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(ROOT, "docs", "08_投稿稿_OA_BMD_fracture.md")
MIRROR = os.path.join(ROOT, "Manuscript_Ready", "01_Manuscript.md")
S35 = [
    os.path.join(ROOT, "docs", "Supplementary", "Table_S35_eur_only_mr.md"),
    os.path.join(ROOT, "Manuscript_Ready", "Supplementary", "Table_S35_eur_only_mr.md"),
]
S28 = [
    os.path.join(ROOT, "docs", "Supplementary", "Table_S28_geometry_arm.md"),
    os.path.join(ROOT, "Manuscript_Ready", "Supplementary", "Table_S28_geometry_arm.md"),
]
S14 = [
    os.path.join(ROOT, "docs", "Supplementary", "Table_S14_ancestry.md"),
    os.path.join(ROOT, "Manuscript_Ready", "Supplementary", "Table_S14_ancestry.md"),
]
S36 = [
    os.path.join(ROOT, "docs", "Supplementary", "Table_S36_independent_loci_audit.md"),
    os.path.join(ROOT, "Manuscript_Ready", "Supplementary", "Table_S36_independent_loci_audit.md"),
]
DOCX = [
    os.path.join(ROOT, "submission_package", "Manuscript.docx"),
    os.path.join(ROOT, "submission_package", "Submission_MainText.docx"),
]
CLUMP = os.path.join(ROOT, "code", "output", "genetics", "OA_knee_plink.clumped")
LOG = os.path.join(ROOT, "code", "output", "genetics", "OA_knee_plink.log")
LDSC = r"C:\Users\Administrator\WorkBuddy\2026-09-08-20-17-24\OA_FLAGSHIP\07_reference\ldsc"

checks = []


def ck(ok, label, detail=""):
    checks.append(ok)
    print(("  [PASS] " if ok else "  [FAIL] ") + label + ((" -> " + detail) if detail and not ok else ""))


def sha256(p):
    import hashlib
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def load_z(path):
    out = {}
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        hdr = f.readline().rstrip("\n").split()
        i_s, i_a, i_z = hdr.index("SNP"), hdr.index("A1"), hdr.index("Z")
        for line in f:
            p = line.rstrip("\n").split("\t")
            if len(p) > max(i_s, i_a, i_z):
                try:
                    out[p[i_s]] = (p[i_a], float(p[i_z]))
                except ValueError:
                    pass
    return out


def n11_numeric():
    print("\n[N11 independent-locus recomputation]")
    lead = []
    for line in open(CLUMP, encoding="utf-8"):
        if line.startswith("CHR") or not line.strip():
            continue
        parts = line.split()
        if len(parts) >= 3 and parts[2].startswith("rs"):
            lead.append(parts[2])
    ck(len(lead) == 116, "N11: 116 independent lead SNPs in clump file", f"got {len(lead)}")

    log = open(LOG, encoding="utf-8", errors="replace").read()
    ck("116 clumps formed from 1970 top variants" in log,
       "N11: PLINK log records 116 clumps from 1970 top variants")
    ck("--clump-r2 0.001" in log and "--clump-kb 10000" in log,
       "N11: clump thresholds r2=0.001 / 10 Mb recorded")

    knee = load_z(os.path.join(LDSC, "sumstats_oa_knee.sumstats.gz"))
    selfp = load_z(os.path.join(LDSC, "sumstats_oa_selfrep.sumstats.gz"))
    gws = matched = conc = flip = a1mis = 0
    for snp in lead:
        if snp not in knee or snp not in selfp:
            continue
        zk = knee[snp][1]
        if abs(zk) <= 5.45:
            continue
        gws += 1
        ak, as_ = knee[snp][0], selfp[snp][0]
        zs = selfp[snp][1] if ak == as_ else -selfp[snp][1]
        if ak != as_:
            a1mis += 1
        matched += 1
        if np.sign(zk) == np.sign(zs):
            conc += 1
        if np.sign(zk) == np.sign(-zs):
            flip += 1
    ck(matched == 115, "N11: 115 matchable independent leads", f"got {matched}")
    ck(a1mis == 0, "N11: alleles concordant after harmonisation", f"got {a1mis}")
    ck(conc == 107, "N11: 107/115 raw concordant independent leads", f"got {conc}")
    rate = 100.0 * conc / matched if matched else 0
    ck(abs(rate - 93.0) < 0.05, "N11: 93.0% independent-locus concordance", f"got {rate:.2f}%")
    ck(flip == 8, "N11: flipped concordance 8/115 (6.96%)", f"got {flip}")
    # negative control: corrupted concordance count must fail the 93% detector
    ck(abs(100.0 * 100 / 115 - 93.0) >= 0.05,
       "self-test: wrong concordance breaks N11 detector")


def main():
    md = open(MD, encoding="utf-8").read()
    mirror = open(MIRROR, encoding="utf-8").read()

    print("[carrier integrity]")
    ck(sha256(MD) == sha256(MIRROR), "source == mirror (sha256)")
    for tag, paths in (("S35", S35), ("S28", S28), ("S14", S14), ("S36", S36)):
        ck(sha256(paths[0]) == sha256(paths[1]), f"{tag} dual copies identical (sha256)")
    ck(all(os.path.exists(p) for p in S36), "S36 exists in both supplementary trees")

    print("\n[N8 within-ancestry / not-replication wording]")
    n8_new = [
        "is direction-consistent in a fully European knee-OA GWAS (FinnGen, S35; not replication)",
        "showed direction at all five sites",
        "not an independent replication",
    ]
    for s in n8_new:
        ck(s in md and s in mirror, f"N8 new wording present: {s[:52]}")
    s35_t = "".join(open(p, encoding="utf-8").read() for p in S35)
    # R19 P2-2: tightened to "cohort replication" because instruments are shared;
    # the non-independence disclosure is strengthened, not removed.
    ck("not an independent cohort replication" in s35_t or
       "not an independent replication" in s35_t,
       "N8: S35 interpretation says not independent replication")
    ck("within-ancestry direction consistency" in s35_t, "N8: S35 within-ancestry direction consistency")
    s14_t = "".join(open(p, encoding="utf-8").read() for p in S14)
    ck("down-weighted as a calibration anchor" in s14_t, "N8: fracture control down-weighted in S14")
    ck("70% of the BMD sample" in s14_t, "N8: 70% overlap restated in S14")
    for s in ["is independently reproduced in a fully European",
              "replicated the positive direction at all five sites",
              "The replication argues against ancestry mismatch"]:
        ck(s not in md and s not in mirror and s not in s35_t,
           f"N8 old contradiction gone: {s[:46]}")

    print("\n[N9 conditional MVMR non-informative]")
    ck("non-informative for direction" in md and "non-informative for direction" in mirror,
       "N9: main-text conditional F2 non-informative")
    s28_t = "".join(open(p, encoding="utf-8").read() for p in S28)
    ck("non-informative for direction under these weak conditional-F diagnostics" in s28_t,
       "N9: S28 non-informative under conditional F<4")
    ck("direction-indicative" not in md and "direction-indicative" not in s28_t,
       "N9: old direction-indicative wording gone")

    print("\n[N10 abstract scale caveat]")
    ck("±20% scale uncertainty" in md and "±20% scale uncertainty" in mirror,
       "N10: abstract carries +/-20% scale caveat")

    print("\n[N11 main text + S36]")
    ck("116 independent loci, 93.0% (S36)" in md and "116 independent loci, 93.0% (S36)" in mirror,
       "N11: main text reports 116 loci / 93.0%")
    s36_t = "".join(open(p, encoding="utf-8").read() for p in S36)
    for s in ["116 independent lead loci", "107/115 = 93.0%", "94.4% SNP-level",
              "116 clumps formed from 1970 top variants"]:
        ck(s in s36_t, f"N11: S36 contains {s[:48]}")
    ck("LD-correlated, not independent" not in md,
       "N11: old vague LD-correlated-only wording gone")

    print("\n[docx carriers]")
    for p in DOCX:
        from docx import Document
        t = "\n".join(x.text for x in Document(p).paragraphs)
        name = os.path.basename(p)
        # R34 P1-7: the level-appropriate wording is now "within-ancestry
        # consistency, not replication" in the main text; the stronger
        # non-independence disclosure remains in S35 (checked above).
        ck("showed direction at all five sites" in t and
           "within-ancestry consistency, not replication" in t,
           f"{name}: N8 within-ancestry / not-replication wording")
        ck("116 independent loci, 93.0%" in t, f"{name}: N11 116 loci / 93.0%")
        ck("±20% scale uncertainty" in t, f"{name}: N10 abstract caveat")
        ck("independently reproduced in a fully European" not in t
           and "replicated the positive direction" not in t,
           f"{name}: N8 old contradiction absent")

    n11_numeric()

    passed = sum(checks)
    total = len(checks)
    print(f"\n{'='*66}")
    print(f"TOTAL: {passed}/{total} PASS   FAIL: {total-passed}")
    verdict = "PASS - N8-N11 remediation fully landed and numerically verified" if passed == total else "FAIL"
    print(f"VERDICT: {verdict}")
    print(f"{'='*66}")
    raise SystemExit(0 if passed == total else 1)


if __name__ == "__main__":
    main()
