#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
453_n8n11_gate_fix.py -- two post-remediation gate fixes.

1) code/310 lock string "P1-3 EUR-only MR(FinnGen) 复刻指针" still points at
   the old "replicated the positive direction" phrasing; N8 deliberately
   changed this to "confirmed the direction ... not independent replication".
   The lock is a pointer-existence assertion, so update it to the new wording
   (semantics unchanged: the FinnGen five-site pointer remains).
2) 336 docx is 4001/4000 (Word-like); save one body word by tightening the
   N11 clause "116 independent loci gave 93.0%" -> "116 independent loci, 93.0%".
   md 3996 -> 3995, docx 4001 -> 4000.
Idempotent.
"""
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs", "08_投稿稿_OA_BMD_fracture.md")
MIRROR = os.path.join(ROOT, "Manuscript_Ready", "01_Manuscript.md")
G310 = os.path.join(ROOT, "code", "310_assert_no_regression.py")

# 1) 310 lock string
L310_OLD = "A EUR-only knee-OA MR (FinnGen) replicated the positive direction at all five sites"
L310_NEW = "A EUR-only knee-OA MR (FinnGen) confirmed the direction at all five sites"

# 2) one-word body trim (applies to md/mirror and docx)
TRIM_OLD = "116 independent loci gave 93.0% (S36)."
TRIM_NEW = "116 independent loci, 93.0% (S36)."


def edit_text(path, old, new, label):
    t = open(path, encoding="utf-8").read()
    if new in t and old not in t:
        print(f"  [{label}] already applied")
        return
    if old not in t:
        print(f"  [{label}] MISSING anchor")
        return
    t = t.replace(old, new)
    open(path, "w", encoding="utf-8", newline="\n").write(t)
    print(f"  [{label}] APPLIED ({t.count(new)} hit)")


def edit_docx(path):
    from docx import Document
    d = Document(path)
    hits = 0
    for para in d.paragraphs:
        if TRIM_OLD in para.text and para.runs:
            para.runs[0].text = para.text.replace(TRIM_OLD, TRIM_NEW)
            for r in para.runs[1:]:
                r.text = ""
            hits += 1
    if hits:
        d.save(path)
    print(f"  [docx] {os.path.basename(path)}: {'APPLIED' if hits else 'none/SKIP'}")


def main():
    print("[310] lock string")
    edit_text(G310, L310_OLD, L310_NEW, "310 lock")
    compile(open(G310, encoding="utf-8").read(), G310, "exec")
    print("  310 syntax OK")

    print("[body trim]")
    edit_text(SRC, TRIM_OLD, TRIM_NEW, "docs/08")
    shutil.copyfile(SRC, MIRROR)
    assert open(SRC, "rb").read() == open(MIRROR, "rb").read()
    print("  mirror == source: True")

    for p in ["submission_package/Manuscript.docx",
              "submission_package/Submission_MainText.docx"]:
        edit_docx(os.path.join(ROOT, p))
    print("DONE")


if __name__ == "__main__":
    main()
