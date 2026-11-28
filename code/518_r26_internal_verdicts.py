#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""R26 stage-2: internal verdict consistency in S11 / S32 / governance doc.

Fixes R26 P1-6 (S11 D1 still reports the five-site homogeneous verdict against the
ten-site rejection in the same file) and P1-7 (S11 calls the MRlap 9/10 count
"unchanged" although it was retired to 6/10 after the SE-floor correction), plus
the residual `code/343...` path in docs/RESULTS_AUTHORITATIVE.md.

Anchor-based (start/end) replacement so hard-wrapped paragraphs do not need exact
byte matching.  Idempotent: if the new anchor text is already present, SKIP.

Usage: python code/518_r26_internal_verdicts.py [--apply]
"""
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S11 = os.path.join(ROOT, "docs", "Supplementary", "01_predictions_and_falsification.md")
S11_M = os.path.join(ROOT, "Manuscript_Ready", "Supplementary", "01_predictions_and_falsification.md")
S32 = os.path.join(ROOT, "docs", "Supplementary", "Table_S32_f10_ancestry_proxy.md")
S32_M = os.path.join(ROOT, "Manuscript_Ready", "Supplementary", "Table_S32_f10_ancestry_proxy.md")
AUTH = os.path.join(ROOT, "docs", "RESULTS_AUTHORITATIVE.md")

# (label, path, start_anchor, end_anchor, new_block)
BLOCKS = [
    (
        "S11 D1 ten-site verdict",
        S11,
        "**D1 \u2014 F6 cross-site homogeneity is not independent evidence.**",
        "the main text does not read it as an independent systemic-vs-site discriminator.",
        "**D1 \u2014 F6 cross-site heterogeneity is not independent evidence.**\n"
        "On the ten-site panel the site-specific BMD\u2192knee-OA IVW estimates are\n"
        "heterogeneous (Q=48.07, 9 df, p=2.5\u00d710\u207b\u2077); the five-site non-rejection\n"
        "(Q=6.92, 4 df, p=0.14) was a property of the narrower subset that entered the\n"
        "primary analysis. The sites are strongly inter-correlated (r_g 0.69\u20130.96) and\n"
        "share both the BMD instruments and the knee-OA outcome GWAS, but that\n"
        "correlation cannot convert the ten-site rejection into equivalence. The F6\n"
        "verdict is therefore site-specific: the single-set-point reading retreats to\n"
        "site-specific statements, and cross-site consistency is not retained as\n"
        "independent evidence. One of ten pairwise contrasts (lumbar spine vs legs,\n"
        "p=0.022) is nominally significant (chance-compatible at Bonferroni \u03b1=0.005\n"
        "but not excluded).",
    ),
    (
        "S11 retired aggregate tally",
        S11,
        'The "9/10" figure counts falsifying tests that did not refute the discriminating',
        "No reported value or test count is changed by this note.",
        "Per-test verdicts are reported instead of an aggregate tally. The earlier\n"
        '"9/10" survival figure is retired because its denominator counted F1 as\n'
        "discriminating and F6 as non-refuting, and neither premise holds after\n"
        "adjudication. P6 is recorded as unresolved under F1's non-discriminating rule.\n"
        "No reported value or test count is changed by this note.",
    ),
]

SIMPLE = [
    (
        "S11 pools five -> ten",
        S11,
        "the F6 homogeneity test pools five sites",
        "the F6 homogeneity test pools ten sites",
    ),
    (
        "S11 MRlap 9/10 unchanged -> 6/10",
        S11,
        "The 9/10 figures attached to the\n"
        "MRlap observed-versus-corrected differences and to the MR-PRESSO distortion\n"
        "tests are unrelated statistics and are unchanged.",
        "The 9/10 MR-PRESSO distortion count is unrelated and remains unchanged; the\n"
        "MRlap observed-versus-corrected count is 6/10 after the SE-floor correction\n"
        "(\u00a73, Figure 5).",
    ),
    (
        "S32 S23 verdict of 9/10",
        S32,
        "the S23 verdict of 9/10 executed tests is unchanged because a proxy is not a registered-test execution.",
        "the F10 verdict is unchanged by this proxy because a proxy is not a registered-test execution.",
    ),
]

AUTH_SIMPLE = (
    "**Scale chain** (verified independently by `code/343_scale_chain_verify.py`):",
    "**Scale chain** (verified independently):",
)


def atomic_write(path, text):
    fd, tmp = tempfile.mkstemp(prefix=".r26tmp-", dir=os.path.dirname(path))
    os.close(fd)
    try:
        with open(tmp, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def replace_block(text, start, end, new, label, errors):
    if new.split("\n")[0] in text and start not in text:
        print(f"  SKIP  {label} (already applied)")
        return text
    i = text.find(start)
    if i < 0:
        errors.append(f"{label}: start anchor absent")
        return text
    j = text.find(end, i)
    if j < 0:
        errors.append(f"{label}: end anchor absent")
        return text
    j += len(end)
    return text[:i] + new + text[j:]


def main():
    apply = "--apply" in sys.argv
    errors = []
    staged = {}

    for label, path, start, end, new in BLOCKS:
        t = staged.get(path) or open(path, encoding="utf-8").read()
        staged[path] = replace_block(t, start, end, new, label, errors)
        if staged[path] != t:
            print(f"  STAGE {label}")

    for label, path, old, new in SIMPLE:
        t = staged.get(path) or open(path, encoding="utf-8").read()
        c = t.count(old)
        if c == 0:
            if new in t:
                print(f"  SKIP  {label}")
                staged[path] = t
                continue
            errors.append(f"{label}: old absent and new absent")
            staged[path] = t
            continue
        if c != 1:
            errors.append(f"{label}: old count {c} != 1")
            staged[path] = t
            continue
        staged[path] = t.replace(old, new, 1)
        print(f"  STAGE {label}")

    auth = open(AUTH, encoding="utf-8").read()
    if AUTH_SIMPLE[0] in auth:
        auth = auth.replace(AUTH_SIMPLE[0], AUTH_SIMPLE[1], 1)
        print("  STAGE AUTH code/343 path")
    elif AUTH_SIMPLE[1] in auth:
        print("  SKIP  AUTH code/343 path")
    else:
        errors.append("AUTH code/343: anchor absent")

    # post assertions
    s11 = staged.get(S11, "")
    if "pools five sites" in s11:
        errors.append("post: S11 still says pools five sites")
    if "the S23 verdict of 9/10" in staged.get(S32, ""):
        errors.append("post: S32 still says S23 verdict of 9/10")
    if "verified independently by `code/343" in auth:
        errors.append("post: AUTH narrative still cites code/343")

    if errors:
        print("\n[ABORT]")
        for e in errors:
            print("  -", e)
        return 1

    print(f"\n[DRY-RUN {'APPLY' if apply else 'OK'}]")
    if not apply:
        print("no files written; re-run with --apply")
        return 0

    for path, text in staged.items():
        atomic_write(path, text)
    atomic_write(AUTH, auth)
    # mirror
    for src, dst in [(S11, S11_M), (S32, S32_M)]:
        if os.path.exists(dst):
            atomic_write(dst, open(src, encoding="utf-8").read())
    print("[APPLIED] stage-2 internal verdicts written and mirrored")
    return 0


if __name__ == "__main__":
    sys.exit(main())
