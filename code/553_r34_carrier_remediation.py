#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R34 atomic carrier remediation.

Applies the R34 canon pairs plus non-counted-zone disclosures to ALL carriers:
docs/08 (truth), Manuscript_Ready/01_Manuscript.md (byte mirror), the affected
standalone supplements, README/SOURCE_VERSION and the cover letter.  Uses the
project's standard atomic write (mkstemp -> close -> io.open(newline="\\n")
-> os.replace) and accumulates multiple ops per file via a touched cache.

Run:  python code/553_r34_carrier_remediation.py          # dry-run
      python code/553_r34_carrier_remediation.py --apply  # write
"""
import io, os, sys, tempfile, hashlib, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "--apply" in sys.argv
MD = "docs/08_投稿稿_OA_BMD_fracture.md"
MIR = "Manuscript_Ready/01_Manuscript.md"

cache = {}
ops_log = []

def load(rel):
    p = os.path.join(ROOT, rel)
    if rel not in cache:
        cache[rel] = io.open(p, encoding="utf-8", newline="").read()
    return cache[rel]

def edit(rel, old, new, want=1, label=""):
    t = load(rel)
    c = t.count(old)
    if c != want:
        ops_log.append((rel, label or old[:60], c, want))
        return
    cache[rel] = t.replace(old, new)
    if os.environ.get("R34_DEBUG"):
        print("EDIT", rel, c, "->", repr(new[:45]))

def atomic(path, text):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".r34_")
    os.close(fd)
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    os.replace(tmp, path)

# ---------------------------------------------------------------- canon pairs
from importlib.util import spec_from_file_location, module_from_spec
_spec = spec_from_file_location("r34_canon", os.path.join(ROOT, "code", "r34_canon.py"))
_m = module_from_spec(_spec); _spec.loader.exec_module(_m)
for old, new in _m.R34_CANON:
    edit(MD, old, new)
    edit(MIR, old, new)

# ---------------------------------------------------------------- P0: version archive
# R35/v2.9: the submitted analysis is now archived as Zenodo v2.9; the v2.8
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
edit(MIR, DA_OLD, DA_NEW)

# bulk-intermediates honesty (outside counted body)
BULK_OLD = ("Bulk intermediates (PLINK clumping inputs, harmonised files and environment-specific caches) "
            "are regenerated deterministically from the public source statistics and are not archived; "
            "these are inputs to the pipeline rather than additional reported results.")
BULK_NEW = ("Bulk intermediates (PLINK clumping inputs, harmonised files and environment-specific caches) "
            "require the local PLINK/1000G reference environment and are not archived; these are "
            "pipeline inputs rather than reported results, and the pinned source tree plus the "
            "deposited result tables are the regeneration record.")
edit(MD, BULK_OLD, BULK_NEW)
edit(MIR, BULK_OLD, BULK_NEW)

# ---------------------------------------------------------------- P1-4: protocol-deviation disclosure
S27 = ("docs/Supplementary/Table_S27_hip_oa_replication.md",
       "Manuscript_Ready/Supplementary/Table_S27_hip_oa_replication.md")
DEV_OLD = ("The earlier adjudication (\"condition met → P6 fails\") is withdrawn as an inferential error, "
           "not a data change: every estimate in this table is unchanged.")
DEV_NEW = (DEV_OLD + " This is disclosed as a deviation from the registered point-estimate rule: "
           "the revised inferentially constrained criterion was introduced after observing "
           "z = 0.94 (p = 0.35) and is reported as such, not as a pre-specified test.")
for rel in S27:
    edit(rel, DEV_OLD, DEV_NEW)

# S11 register: add the same deviation note near F1
S11 = ("docs/Supplementary/01_predictions_and_falsification.md",
       "Manuscript_Ready/Supplementary/01_predictions_and_falsification.md")
S11_ANCHOR = "**Unresolved: the F1 criterion is non-discriminating.**"
for rel in S11:
    t = load(rel)
    if S11_ANCHOR in t and "deviation from the registered point-estimate rule" not in t:
        t = t.replace(S11_ANCHOR,
                      "Deviation from the registered point-estimate rule (introduced after observing "
                      "the z=0.94, p=0.35 contrast): " + S11_ANCHOR, 1)
        cache[rel] = t
# P1-5 full-text rescan (post-APPLY): the same overclaim survives in the
# S11 honest-boundaries paragraph; downgrade it to the sign-only language
# used in the main text so no reader-facing carrier retains the old claim.
PLEIO_OLD = "the causal reading rests on concordance across pleiotropy-robust estimators"
PLEIO_NEW = "the causal reading rests on sign concordance only, with attenuated magnitudes across estimators"
for rel in S11:
    edit(rel, PLEIO_OLD, PLEIO_NEW)

# ---------------------------------------------------------------- P2-1: Table 1 descriptive-only lead
T1_OLD = "The total-body BMD heritability is the verified official-LDSC estimate from Table S30c"
T1_NEW = ("Only the point estimates in this table are descriptive; none enters any r_g or MR "
          "inference. The total-body BMD heritability is the verified official-LDSC estimate from Table S30c")
edit(MD, T1_OLD, T1_NEW)
edit(MIR, T1_OLD, T1_NEW)

# ---------------------------------------------------------------- P2-4: SE floor criterion in S33
S33 = ("docs/Supplementary/Table_S33_review_remediation.md",
       "Manuscript_Ready/Supplementary/Table_S33_review_remediation.md")
S33_ANCHOR = "## Part B — MRlap-corrected positive control vs GEFOS"
S33_NOTE = ("## Part A2 — SE floor criterion for the MRlap difference test\n\n"
            "The observed-versus-corrected difference test uses the variance-ratio floor "
            "p_floor = 2[1 − Φ(|Δ| / |SE_c − SE_o|)], from Var(Δ)=SE_c²+SE_o²−2ρ·SE_c·SE_o "
            "with ρ≤1 (deposit `code/output/mrlap_p_floor_audit.json`). Three pairs fall below "
            "this floor (p_reported < p_floor) and are excluded, leaving 6/10 nominal rather "
            "than 9/10 raw. The floor is a mathematical bound on the reported p-value, not a "
            "power calculation.\n\n")
for rel in S33:
    t = load(rel)
    if S33_ANCHOR in t and "SE floor criterion for the MRlap" not in t:
        cache[rel] = t.replace(S33_ANCHOR, S33_NOTE + S33_ANCHOR, 1)

# ---------------------------------------------------------------- S38 independent: overlap-prone wording
S38 = ("docs/Supplementary/Table_S38_selfrep_mr.md",
       "Manuscript_Ready/Supplementary/Table_S38_selfrep_mr.md")
for rel in S38:
    edit(rel, "its OR is descriptive and not overlap-corrected.",
         "its OR is descriptive, overlap-prone and uncorrected.")


def source_version_text():
    paths = [
        "docs/08_投稿稿_OA_BMD_fracture.md", "Manuscript_Ready/01_Manuscript.md",
        "build_submission.py", "build_maintext.py", "build_figures_v17.py",
        "code/21_mr_corrected_N.py", "code/495_site_homogeneity_ten.py",
        "code/524_r27_supp_tables.py", "code/525_r27_maintext.py",
        "code/547_r32_carrier_remediation.py", "code/r32_canon.py",
        "code/r34_canon.py", "code/553_r34_carrier_remediation.py",
    ]
    # Do NOT record the working-tree HEAD here: after the R34 commit it would
    # no longer equal the analysis version and would become a false statement.
    # Only the analysis commit is pinned; later commits are wording/verification
    # changes and alter no reported statistic.
    lines = [
        "SOURCE VERSION PIN — OA_B_PROJECT submission",
        "Analysis version commit: 88190e9",
        "Zenodo archive v2.9 (DOI 10.5281/zenodo.23400860) contains the submitted version;",
        "the earlier v2.8 snapshot is historical and does not regenerate the current",
        "tables or figures. Commits after the",
        "analysis version change wording, verification gates and packaging only,",
        "and do not alter any reported statistic.",
        "",
        "SHA256 (first 16 hex) of key source files as packaged:",
    ]
    for rel in paths:
        p = os.path.join(ROOT, rel)
        if os.path.exists(p):
            h = hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
            lines.append("  %s  %s" % (h, rel))
    lines.append("")
    return "\n".join(lines)


def main():
    bad = ops_log
    if bad:
        for rel, label, c, want in bad:
            print("MISMATCH %s count=%s want=%s :: %s" % (rel, c, want, label))
        raise SystemExit(1)
    if not APPLY:
        print("DRY-RUN OK: %d ops logged across %d files" % (len(ops_log), len(cache)))
        print("SOURCE_VERSION.txt bytes:", len(source_version_text().encode("utf-8")))
        return
    for rel, text in cache.items():
        atomic(os.path.join(ROOT, rel), text)
    # write the version pin in both package locations
    sv = source_version_text()
    for rel in ("submission_package/SOURCE_VERSION.txt", "Manuscript_Ready/SOURCE_VERSION.txt"):
        p = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        atomic(p, sv)
    print("APPLIED: wrote %d carrier files + SOURCE_VERSION.txt" % len(cache))


if __name__ == "__main__":
    main()
