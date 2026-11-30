# -*- coding: utf-8 -*-
"""R31 carrier remediation (closing review of R29/R30 wording).

Scope is deliberately narrow: the four P1 and three P2 items in docs/173 that
are visible in the delivered text and in the two S16 copies.  No design-layer
claim is reopened; every body-zone edit is word-neutral so the 4000-word cap
stays byte-tight, and the only numeric change is the legitimate addition of
the confirmatory threshold 0.005 (multiset 4201 -> 4202).

Run:  python code/544_r31_carrier_remediation.py [APPLY]
"""
import io
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = "docs/08_投稿稿_OA_BMD_fracture.md"
S16 = ["docs/Supplementary/Table_S16_mvmr_bmi.md",
       "Manuscript_Ready/Supplementary/Table_S16_mvmr_bmi.md"]

# (relative path, old, new, expected occurrences)
OPS = [
    # P1-2: 0.005 is the confirmatory family threshold; "exploratory" belongs to
    # the 20-test extension (0.0025, 7/10).  Phrasing now mirrors the abstract.
    (MD,
     "9/10 at exploratory α",
     "9/10 at α=0.005, exploratory", 1),

    # P2-2: non-significance is uninformative about pleiotropy; calling it
    # "underpowered" reinstates the post-hoc-power reading retired in R30.
    (MD,
     "is underpowered and means undetected",
     "is uninformative and means undetected", 1),

    # P1-1: 0.09 is the MDE, not the reverse-MR exclusion bound, and the Steiger
    # null is non-discriminating rather than merely under-powered.
    (MD,
     "the reverse-MR bound is only |β|≥0.09 and the reverse Steiger is underpowered",
     "the reverse-MR MDE is |β|≥0.09 and the reverse Steiger test is non-discriminating", 1),

    # P2-1: the dashed arrows are null-or-uninformative, matching the figure
    # footer ("bounded by 95% CI limits") and the Table 3 note.
    (MD,
     "dashed grey arrows denote null or underpowered relationships",
     "dashed grey arrows denote null or uninformative relationships", 1),

    # P1-3: the redrawn panel b has three solid orange bars, not open red marks.
    (MD,
     "Filled blue bars are pairs above the MDE; red open bars are the three null pairs",
     "Filled blue bars are pairs above the MDE; orange filled bars are the three null pairs", 1),
]

# P2-3: the old footnote generalised a published baseline to the five extension
# rows, which have no published Table 2 counterpart.
S16_OLD = ("Values follow the published Table 2 baseline; the separately recomputed "
           "harmonised estimates and their differences are deposited.")
S16_NEW = ("For the five published rows, values follow the published Table 2 baseline; "
           "the five extension rows are computed against the same Table 2 baseline rule, "
           "and the separately recomputed harmonised estimates and their differences are deposited.")


def atomic(path, text):
    d = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".r31-", suffix=".tmp")
    os.close(fd)
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, path)


def read(rel):
    return io.open(os.path.join(ROOT, rel), encoding="utf-8", newline="").read()


def main(apply):
    plan = []
    for rel, old, new, want in OPS:
        t = read(rel)
        n = t.count(old)
        plan.append((rel, old, new, n, want, t))

    texts = {}
    for rel in S16:
        texts[rel] = read(rel)

    ok = True
    for rel, old, new, n, want, t in plan:
        if n == 0 and t.count(new) >= 1:
            print("SKIP %-46s already applied  %s" % (rel, old[:46].replace("\n", " ")))
            continue
        flag = "OK " if n == want else "ERR"
        if n != want:
            ok = False
        print("%s %-46s ops=%d want=%d  %s" % (flag, rel, n, want, old[:52].replace("\n", " ")))
    for rel, t in texts.items():
        n = t.count(S16_OLD)
        if n == 0 and t.count(S16_NEW) >= 1:
            print("SKIP %-46s s16-note already applied" % rel)
            continue
        flag = "OK " if n == 1 else "ERR"
        if n != 1:
            ok = False
        print("%s %-46s s16-note ops=%d" % (flag, rel, n))

    if not ok:
        print("\nABORT: occurrence counts do not match the plan.")
        return 1

    if not apply:
        print("\nDRY-RUN: %d text ops + %d S16 copies" % (len(plan), len(texts)))
        return 0

    touched = {}
    for rel, old, new, n, want, t in plan:
        # Accumulate per file: several ops hit the same carrier, and assigning
        # the pristine text each time silently dropped all but the last one.
        cur = touched.get(rel, t)
        touched[rel] = cur.replace(old, new)
    for rel, t in texts.items():
        touched[rel] = touched.get(rel, t).replace(S16_OLD, S16_NEW)
    for rel, t in touched.items():
        atomic(os.path.join(ROOT, rel), t)
        print("WROTE", rel)
    print("\nAPPLIED: %d files" % len(touched))
    return 0


if __name__ == "__main__":
    sys.exit(main("APPLY" in sys.argv))
