#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""R26 stage-3: docs/08 manuscript cleanup (internal paths / audit IDs / F5 wording).

Word-neutral by construction:
  - P1-3 rewrites "F2's decisive arm ... F5/F10 are unexecuted too." (+2 words) and
    removes "in brief," in the same paragraph (-2 words) -> body stays 3987.
  - all other edits sit after "## Figure legends" and do not enter the body count.

Digit multiset is expected to drop by 5 tokens: (N7)->7, (N8)->8, (N11)x2->11x2,
and the `f10` inside the deleted Table_S32 path.

Usage: python code/519_r26_manuscript_cleanup.py [--apply]
"""
import os
import re
import sys
import tempfile
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(ROOT, "docs", "08_投稿稿_OA_BMD_fracture.md")
MIR = os.path.join(ROOT, "Manuscript_Ready", "01_Manuscript.md")

OPS = [
    ("P1-1 docs path summary",
     "All are provided as machine-readable Markdown/CSV in the submission repository "
     "(`docs/Supplementary/`).",
     "All are provided as machine-readable Markdown/CSV in the Supplementary Material.", 1),
    ("P1-1 docs path S30",
     "with interpretation and honest boundaries (docs/Supplementary/Table_S30_ldsc_site_rg.md).",
     "with interpretation and honest boundaries (Table S30).", 1),
    ("P1-1 docs path S32",
     "explicitly remaining unexecuted (`docs/Supplementary/Table_S32_f10_ancestry_proxy.md`).",
     "explicitly remaining unexecuted (Table S32).", 1),
    ("P1-1 N7",
     "*Adjudication of the negative intercepts (N7).*",
     "*Adjudication of the negative intercepts.*", 1),
    ("P1-1 N8",
     "(Table S14) remains (N8).",
     "(Table S14) remains.", 1),
    ("P1-1 N11 x2",
     "SNPs (N11)",
     "SNPs", 2),
    ("P1-1 this audit",
     "No reported \u03b2/SE/p/OR/CI was changed by this audit.",
     "No reported \u03b2/SE/p/OR/CI is affected.", 1),
    # P1-3, word-neutral pair
    ("P1-3 F5 wording",
     "F2's decisive arm is unexecuted; F5/F10 are unexecuted too.",
     "F2's volumetric arm and F10 are unexecuted; F5 is a surrogate.", 1),
    ("P1-3 word compensation",
     "Supplementary Material S11; in brief, the pattern is supported",
     "Supplementary Material S11; the pattern is supported", 1),
    # P2-6
    ("P2-6 S37 summary",
     "supplementary tables S8\u2013S17, S25\u2013S36 and the STROBE-MR checklist",
     "supplementary tables S8\u2013S17, S25\u2013S37 and the STROBE-MR checklist", 1),
]


def words(s):
    return [t for t in s.split() if re.search(r"[^\W_]", t, re.UNICODE)]


def nums(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    return Counter(re.findall(r"\d+\.?\d*", s))


def zones(t):
    ci = t.find("**Conclusions.**")
    tail = t[ci:]
    em = re.search(r"\n---", tail)
    ae = ci + (em.start() if em else len(tail))
    leg = t.find("## Figure legends")
    body = "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
    return t[t.find("**Objective.**"):ae], body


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


def main():
    apply = "--apply" in sys.argv
    src = open(MD, encoding="utf-8").read()
    t = src
    errors = []

    for label, old, new, expect in OPS:
        c = t.count(old)
        if c == 0:
            if new in t:
                print(f"  SKIP  {label}")
                continue
            errors.append(f"{label}: old absent and new absent")
            continue
        if c != expect:
            errors.append(f"{label}: old count {c} != {expect}")
            continue
        t = t.replace(old, new, expect)
        print(f"  STAGE {label}")

    # assertions
    for label, old, new, expect in OPS:
        if old in t:
            errors.append(f"post: {label} old still present")

    ba, bb = zones(src)
    na, nb = zones(t)
    wa, wb = len(words(ba)), len(words(bb))
    wa2, wb2 = len(words(na)), len(words(nb))
    print(f"\n[WORDS] abstract {wa} -> {wa2}; body {wb} -> {wb2}")
    if wa2 != 349:
        errors.append(f"abstract words {wa2} != 349")
    if wb2 != 3987:
        errors.append(f"body words {wb2} != 3987")

    n0, n1 = sum(nums(src).values()), sum(nums(t).values())
    print(f"[MULTISET] {n0} -> {n1}")
    diff_add = nums(t) - nums(src)
    diff_del = nums(src) - nums(t)
    print(f"  added={dict(diff_add)} removed={dict(diff_del)}")

    if errors:
        print("\n[ABORT]")
        for e in errors:
            print("  -", e)
        return 1

    print(f"\n[DRY-RUN {'APPLY' if apply else 'OK'}]")
    if not apply:
        print("no files written; re-run with --apply")
        return 0

    atomic_write(MD, t)
    atomic_write(MIR, t)
    print("[APPLIED] docs/08 + mirror written (byte-identical)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
