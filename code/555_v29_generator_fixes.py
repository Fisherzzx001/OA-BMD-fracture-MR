#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R35 (v2.9 release) generator-first fixes.

Purpose: every downstream carrier is produced by an upstream generator.  This
script redirects those generators to the v2.9 archive statements BEFORE the
carriers are atomically rewritten, so a later regeneration cannot revert them.

Scope (generator source only; carriers handled by 556):
  * code/553  -- Data-availability old anchor and SOURCE_VERSION template
  * code/552  -- historical op pair (keep as history, add v2.9-forward note)
  * code/150  -- MANIFEST version line
  * build_package_refresh.py -- REFRESH comment
  * code/318  -- release TAG default, tag message, release body
  * code/508  -- E10 zenodo version assertion
  * code/513  -- B2 zenodo version assertion
  * code/534  -- R34-3 version label (semantic only)
  * code/r33_delivery_parity_verify.py -- F2-2 version label
  * .zenodo.json -- version / publication_date / notes
  * docs/149 -- new ledger section (appended by 557)

Digit-neutrality: the manuscript Data availability edit swaps v2.8 -> v2.9
one-for-one, so the 4254 numeric multiset is unchanged.  The SOURCE_VERSION and
MANIFEST lines are outside the counted body.

Run: python code/555_v29_generator_fixes.py          # dry-run
     python code/555_v29_generator_fixes.py --apply  # write
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "--apply" in sys.argv

OPS = []


def op(fn, old, new, want=1):
    OPS.append((fn, old, new, want))


# ---- 553: Data availability forward text -----------------------------------
op("code/553_r34_carrier_remediation.py",
   'DA_OLD = "The archived code release is v2.8."',
   'DA_OLD = "The Zenodo v2.8 archive is a historical snapshot; the analysis reported here is "')
# The above only changes the anchor line; the following replaces the whole
# DA block in one op so the generator emits the v2.9 statement on a fresh run.
DA_BLOCK_OLD = '''DA_OLD = "The archived code release is v2.8."
DA_NEW = ("The Zenodo v2.8 archive is a historical snapshot; the analysis reported here is "
          "pinned to repository commit 88190e9 (with per-file SHA256 in SOURCE_VERSION.txt), "
          "and later commits change wording, verification and packaging only, not any "
          "reported statistic.")
edit(MD, DA_OLD, DA_NEW)
edit(MIR, DA_OLD, DA_NEW)'''
DA_BLOCK_NEW = '''# R35/v2.9: the submitted analysis is now archived as Zenodo v2.9; the v2.8
# snapshot remains historical.  The commit pin is retained because no reported
# statistic changed.  v2.8 -> v2.9 is a one-for-one numeric-token swap, so the
# 4254 multiset invariant is untouched.
DA_OLD = ("The Zenodo v2.8 archive is a historical snapshot; the analysis reported here is "
          "pinned to repository commit 88190e9 (with per-file SHA256 in SOURCE_VERSION.txt), "
          "and later commits change wording, verification and packaging only, not any "
          "reported statistic.")
DA_NEW = ("The Zenodo v2.9 archive contains the submitted version; the analysis reported here "
          "is pinned to repository commit 88190e9 (with per-file SHA256 in SOURCE_VERSION.txt), "
          "and no reported statistic changed between the archived versions.")
edit(MD, DA_OLD, DA_NEW)
edit(MIR, DA_OLD, DA_NEW)'''
# remove the single-line op above; the block op supersedes it
OPS.pop()
op("code/553_r34_carrier_remediation.py", DA_BLOCK_OLD, DA_BLOCK_NEW)

# ---- 553: SOURCE_VERSION template ------------------------------------------
op("code/553_r34_carrier_remediation.py",
   '"Zenodo archive v2.8 (DOI 10.5281/zenodo.23400860) is a historical snapshot;",\n'
   '        "it does not regenerate the current tables or figures. Commits after the",',
   '"Zenodo archive v2.9 (DOI 10.5281/zenodo.23400860) contains the submitted version;",\n'
   '        "the earlier v2.8 snapshot is historical and does not regenerate the current",\n'
   '        "tables or figures. Commits after the",')

# ---- 552: append forward note (historical op pair kept intact) -------------
op("code/552_r34_generator_fixes.py",
   '   "The Zenodo v2.8 archive is a historical snapshot; the analysis reported here is pinned to the repository commit identified in the packaged SOURCE_VERSION.txt with per-file SHA256 hashes.")',
   '   "The Zenodo v2.9 archive contains the submitted version; the analysis reported here is pinned to the repository commit identified in the packaged SOURCE_VERSION.txt with per-file SHA256 hashes.")')

# ---- 150: MANIFEST version line --------------------------------------------
op("code/150_build_submission_zip.py",
   'f"Zenodo v2.8 deposit: historical snapshot, not the analysed version\\n"',
   'f"Zenodo v2.9 deposit: submitted version; earlier v2.8 is a historical snapshot\\n"')

# ---- build_package_refresh comment -----------------------------------------
op("build_package_refresh.py",
   "# Zenodo v2.8 stays a historical snapshot and is not re-deposited here.",
   "# Zenodo v2.9 is the submitted archive; v2.8 stays a historical snapshot.")

# ---- 508 / 513 version pins -------------------------------------------------
op("code/508_r23_verify.py",
   "ck('\"version\": \"v2.8\"' in read(\".zenodo.json\"), \"E10 zenodo version unpinned by R24\")",
   "ck('\"version\": \"v2.9\"' in read(\".zenodo.json\"), \"E10 zenodo version pinned to v2.9\")")
op("code/513_r24_verify.py",
   'ck(zj["version"] == "v2.8", "B2 version not bumped without authorisation", zj["version"])',
   'ck(zj["version"] == "v2.9", "B2 version pinned to authorised v2.9", zj["version"])')

# ---- 534 / r33 semantic labels ---------------------------------------------
op("code/534_r29_zip_verify.py",
   '"R34-3 analysis version pinned, Zenodo v2.8 disclosed as historical"',
   '"R34-3 analysis commit pinned, historical Zenodo snapshot disclosed"')
op("code/r33_delivery_parity_verify.py",
   '"F2-2 analysis commit pinned, Zenodo v2.8 declared historical"',
   '"F2-2 analysis commit pinned, historical Zenodo snapshot disclosed"')

# ---- .zenodo.json ----------------------------------------------------------
op(".zenodo.json", '"version": "v2.8"', '"version": "v2.9"')
op(".zenodo.json", '"publication_date": "2026-11-16"', '"publication_date": "2026-11-30"')
op(".zenodo.json",
   '"notes": "Submission v2.8 (2026-11-16). Versioned snapshot of the analysis code, configuration and derived outputs accompanying the manuscript. Concept DOI: https://doi.org/10.5281/zenodo.23400860 (resolves to the most recent version; earlier version archives remain available). No reported beta/SE/p/OR/CI changed in this archive; no statistical analysis was re-run."',
   '"notes": "Submission v2.9 (2026-11-30). Versioned snapshot of the analysis code, configuration and derived outputs accompanying the manuscript, including the pinned source-version manifest (SOURCE_VERSION.txt). Concept DOI: https://doi.org/10.5281/zenodo.23400860 (resolves to the most recent version; earlier version archives remain available). No reported beta/SE/p/OR/CI changed in this archive; no statistical analysis was re-run."')

# ---- 318 release script ----------------------------------------------------
op("code/318_github_ssh_release.py",
   'TAG = os.environ.get("RELEASE_TAG", "v2.8")',
   'TAG = os.environ.get("RELEASE_TAG", "v2.9")')
op("code/318_github_ssh_release.py",
   '  * an annotated tag (default v2.1, override with RELEASE_TAG env var) is pushed',
   '  * an annotated tag (default v2.9, override with RELEASE_TAG env var) is pushed')
TAG_BODY_OLD = '''            "Submission v2.8 (2026-11-16): second-pass remediation of five MAJOR statistical "
            "defects (N3-N7) plus a new eighth gate for cross-table numerical consistency. "
            ".zenodo.json version was bumped to v2.8 BEFORE tagging so the Zenodo record "
            "carries the correct version label. N3: PP.H4>=0.8 is a posterior decision rule, "
            "not multiplicity control; Wilcoxon p unadjusted/exploratory. N4: weighted-median "
            "magnitude shrinkage at arms/legs (0.35/0.43) and legs CI crossing zero disclosed; "
            "sign concordance is not robustness evidence. N5: MR-PRESSO outlier removal is not "
            "removal of systematic pleiotropy; S11/S20 demoted to comparison grids. N6: "
            "MDE=2.8xSE is design sensitivity, not an exclusion bound; exclusion limits are "
            "95% CI upper bounds 0.0897/0.0937/0.1047; observed-power fallacy, random-effects "
            "SE, forward/reverse beta incommensurability and Steiger clarified. N7: lambda is a "
            "cross-trait LDSC intercept, not an overlap fraction, 8/10 negative; Pearson "
            "r -0.23 shows the away-from-null shift is winner's-curse driven. New code/448 "
            "(141 cross-carrier assertions) and code/450 (65 numerical-consistency assertions "
            "with five negative self-tests). Two local commits since tag v2.7 (d745824, "
            "4537d4c) plus this release-preparation commit. Wording, table-definition and "
            "interpretive changes only: no reported beta/SE/p/OR/CI changed, no statistical "
            "analysis re-run. Nine checks green (148 346/3992 / 149b SAFE / 182 79/79 / "
            "310 99/99 / 331 31/31 / 334 18/18 / 336 docx 3987 / 448 141/141 / 450 65/65). "
            "Concept DOI: https://doi.org/10.5281/zenodo.23400860")'''
TAG_BODY_NEW = '''            "Submission v2.9 (2026-11-30): pin the analysed source version and align "
            "evidence language to its strength. .zenodo.json version was bumped to v2.9 "
            "BEFORE tagging so the Zenodo record carries the correct version label. "
            "The archive now contains SOURCE_VERSION.txt with the pinned analysis commit "
            "88190e9 and per-file SHA256 for 13 key source files; Zenodo v2.8 remains a "
            "historical snapshot. Evidence language downgraded across all carriers: "
            "self-reported OA is overlap-prone and direction-concordant (not replication), "
            "FinnGen is within-ancestry consistency (not replication), the SOS framework "
            "is exploratory (not a falsifiable discriminator), and pleiotropy-robust "
            "readings are sign concordance only. F1 criterion change is disclosed as a "
            "protocol deviation. No reported beta/SE/p/OR/CI changed and no statistical "
            "analysis was re-run. 34/34 gates green; OAC 4000/4000 + 324/350; "
            "multiset 4254. Concept DOI: https://doi.org/10.5281/zenodo.23400860")'''
op("code/318_github_ssh_release.py", TAG_BODY_OLD, TAG_BODY_NEW)
RELEASE_OLD_START = '            "## Submission v2.8 (2026-11-16) - second-pass MAJOR statistics remediation + eighth gate"'
op("code/318_github_ssh_release.py", RELEASE_OLD_START,
   '            "## Submission v2.9 (2026-11-30) - source-version pin and evidence-language alignment"')


def main():
    cache = {}
    bad = []

    def load(rel):
        if rel not in cache:
            p = os.path.join(ROOT, rel)
            # autocrlf keeps CRLF on disk; normalise to LF so multi-line
            # anchors written with \n match.  Atomic write emits LF.
            cache[rel] = io.open(p, encoding="utf-8", newline="").read().replace("\r\n", "\n")
        return cache[rel]

    for fn, old, new, want in OPS:
        t = load(fn)
        c = t.count(old)
        if c != want:
            bad.append((fn, old[:60], c, want))
            continue
        if APPLY:
            cache[fn] = t.replace(old, new)

    if bad:
        for fn, label, c, want in bad:
            print("MISMATCH %s count=%d want=%d :: %s" % (fn, c, want, label))
        raise SystemExit(1)

    if not APPLY:
        print("DRY-RUN OK: %d ops across %d generator/metadata files" %
              (len(OPS), len(cache)))
        return
    for rel, text in cache.items():
        p = os.path.join(ROOT, rel)
        fd, tmp = __import__("tempfile").mkstemp(dir=os.path.dirname(p),
                                                 prefix=".v29_")
        os.close(fd)
        with io.open(tmp, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        os.replace(tmp, p)
    print("APPLIED: wrote %d files" % len(cache))


if __name__ == "__main__":
    main()
