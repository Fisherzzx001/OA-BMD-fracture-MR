#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
498_build_r22_canon.py -- derive the R22 canonical substitution list
====================================================================
The byte-lock gates (465/467/469) compare the current source of truth against
`git show HEAD:` after applying the historical canon chain.  R22 edited the
abstract and counted body, so the chain needs a new tail.

This script diffs the abstract+body zone of HEAD against the working tree,
emits one (old,new) pair per contiguous difference, drops pairs that occur more
than once in the HEAD zone (they cannot be applied unambiguously), and prints a
ready-to-paste R22_CANON list plus a self-check.
"""
import io
import re
import subprocess
import difflib

REL = "docs/08_投稿稿_OA_BMD_fracture.md"


def zones(t):
    ai = t.find("**Objective.**")
    ci = t.find("**Conclusions.**", ai)
    tail = t[ci:]
    em = re.search(r"\n---", tail)
    ae = ci + (em.start() if em else len(tail))
    leg = t.find("## Figure legends")
    body = "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
    return t[ai:ae], body


def main():
    head = subprocess.run(["git", "show", f"HEAD:{REL}"], capture_output=True,
                          text=True, encoding="utf-8").stdout
    cur = io.open(REL, encoding="utf-8").read()
    ha, hb = zones(head)
    ca, cb = zones(cur)
    ops = []
    for hz, cz, tag in ((ha, ca, "abstract"), (hb, cb, "body")):
        hs = re.split(r"(?<=[.;:!?])\s+", hz)
        cs = re.split(r"(?<=[.;:!?])\s+", cz)
        sm = difflib.SequenceMatcher(None, hs, cs, autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == "equal":
                continue
            old, new = " ".join(hs[i1:i2]), " ".join(cs[j1:j2])
            if len(old.strip()) < 12:
                continue
            n_head = hz.count(old)
            ops.append((tag, op, n_head, old, new))
    print(f"# {len(ops)} candidate ops")
    bad = 0
    for tag, op, n, old, new in ops:
        flag = "OK " if n == 1 else f"MULTI({n})"
        if n != 1:
            bad += 1
        print(f"\n# {tag} {op} {flag}")
        print("    (" + repr(old) + ",")
        print("     " + repr(new) + "),")
    print(f"\n# non-unique: {bad}")
    # self-check on sentence granularity
    ha2 = re.split(r"(?<=[.;:!?])\s+", ha)
    ca2 = re.split(r"(?<=[.;:!?])\s+", ca)
    print("# abstract sentence count:", len(ha2), len(ca2))


if __name__ == "__main__":
    main()
