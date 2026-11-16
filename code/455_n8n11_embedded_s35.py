#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""455 -- replace the leftover "The replication argues" sentence in the
EMBEDDED S35 block of docs/08 (L520) and its byte mirror. The standalone S35
supplementary file was already fixed in code/452; this covers the inline copy.
The block sits after '## Figure legends', so it does not affect word count.
Idempotent.
"""
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs", "08_投稿稿_OA_BMD_fracture.md")
MIRROR = os.path.join(ROOT, "Manuscript_Ready", "01_Manuscript.md")

OLD = "The replication argues against ancestry mismatch as the source of the positive BMD→knee-OA signal."
NEW = ("This within-ancestry direction consistency argues against ancestry mismatch as the "
       "source of the positive BMD→knee-OA signal, but is not an independent replication: "
       "the BMD instruments are shared with the primary analysis and the residual UK "
       "Biobank overlap (Table S14) remains (N8).")


def main():
    t = open(SRC, encoding="utf-8").read()
    if NEW in t and OLD not in t:
        print("[docs/08 embedded S35] already applied")
    elif OLD in t:
        n = t.count(OLD)
        t = t.replace(OLD, NEW)
        open(SRC, "w", encoding="utf-8", newline="\n").write(t)
        print(f"[docs/08 embedded S35] APPLIED ({n} match)")
    else:
        print("[docs/08 embedded S35] MISSING anchor")
    shutil.copyfile(SRC, MIRROR)
    assert open(SRC, "rb").read() == open(MIRROR, "rb").read()
    print("mirror == source: True")
    print("DONE")


if __name__ == "__main__":
    main()
