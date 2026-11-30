# -*- coding: utf-8 -*-
"""R31 gate wiring.

1. chain r31 canon outermost in 465/467/469 (brackets generated, never typed);
2. retarget the 465 positive lock from "null or underpowered" to the new
   "null or uninformative" caption;
3. bump every numeric-multiset assertion 4201 -> 4202 (one legitimate token:
   the confirmatory threshold 0.005 added to the body zone);
4. extend the R30 verifier: new negative variants + new positive anchors.

Run:  python code/545_r31_gatefix.py [APPLY]
"""
import io
import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHAIN = ("canon_r31(canon_r30(canon_r26(canon_r25(canon_r24(canon_r24(canon_r23("
         "canon_r22(canon_r21(canon_r20(canon_r19(canon_r29(canon_r28(canon_r27(pre)"
         ")))))))))))))")

CHAIN_OPS = [
    ("code/465_p0p1p2_verify.py",
     "    pa, pb = zones(canon_r30(canon_r26(canon_r25(canon_r24(canon_r24(canon_r23(canon_r22(canon_r21(canon_r20(canon_r19(canon_r29(canon_r28(canon_r27(pre))))))))))))))",
     "    pa, pb = zones(" + CHAIN + ")"),
    ("code/467_y1y4_verify.py",
     "    pa, pb = body_zones(canon_r30(canon_r26(canon_r25(canon_r24(canon_r24(canon_r23(canon_r22(canon_r21(canon_r20(canon_r19(canon_r29(canon_r28(canon_r27(pre)))))))))))))); ca, cb = body_zones(src)",
     "    pa, pb = body_zones(" + CHAIN + "); ca, cb = body_zones(src)"),
    ("code/469_z1z2_invariant_verify.py",
     "        canon_pre = canon_r30(canon_r29(canon_r28(canon_r27(canon_pre))))",
     "        canon_pre = canon_r31(canon_r30(canon_r29(canon_r28(canon_r27(canon_pre)))))"),
]

IMPORT_OP = ("from r30_canon import canon_r30",
             "from r30_canon import canon_r30\nfrom r31_canon import canon_r31")

# 4201 -> 4202 in the multiset assertions of the gate set (not the historical
# advance scripts 529/530, which document an earlier transition).
NUM_FILES = [
    "code/457_p0_2_verify.py", "code/463_x1x6_verify.py", "code/465_p0p1p2_verify.py",
    "code/467_y1y4_verify.py", "code/469_z1z2_invariant_verify.py",
    "code/471_w1w6_verify.py", "code/473_round14_verify.py", "code/477_round16_verify.py",
    "code/479_round17_verify.py", "code/485_round18_verify.py", "code/488_r19_verify.py",
    "code/491_r20_verify.py", "code/496_r22_verify.py", "code/513_r24_verify.py",
    "code/516_r25_verify.py",
]

TEXT_OPS = [
    ("code/465_p0p1p2_verify.py",
     'ck("dashed grey arrows denote null or underpowered relationships, not established absence of an effect" in src,',
     'ck("dashed grey arrows denote null or uninformative relationships, not established absence of an effect" in src,'),
    ("code/465_p0p1p2_verify.py",
     '"D2 fig3 non-causal -> null/underpowered")',
     '"D2 fig3 non-causal -> null/uninformative")'),
    # Keep the two live generators in step so a re-run cannot revert the text.
    ("code/464_p0p1p2_remediation.py",
     '"dashed grey arrows denote null or underpowered relationships, not established absence of an effect."',
     '"dashed grey arrows denote null or uninformative relationships, not established absence of an effect."'),
    ("code/540_r30_generator_fixes.py",
     '"9/10 at exploratory α (median OR 1.14; I² 21–45%; Table S38).")',
     '"9/10 at α=0.005, exploratory (median OR 1.14; I² 21–45%; Table S38).")'),
]

VERIFIER = "code/r30_delivery_consistency_verify.py"
VER_OPS = [
    # retargeted positive anchor
    ('        ck("9/10 at exploratory α" in t, rel + " selfrep label de-escalated")',
     '        ck("9/10 at α=0.005, exploratory" in t, rel + " selfrep label de-escalated")'),
    # new negative variants found by the R31 review
    ('    (r"counts\\s+executed\\s+tests\\s+only", "no retired 9/10 verdict in delivery text"),',
     '    (r"counts\\s+executed\\s+tests\\s+only", "no retired 9/10 verdict in delivery text"),\n'
     '    (r"bound\\s+is\\s+only\\s*\\|β\\|", "no \\"bound is only\\" reverse-MR variant"),\n'
     '    (r"9/10\\s+at\\s+exploratory\\s+α", "no mislabelled exploratory alpha"),\n'
     '    (r"red\\s+open\\s+bars", "no open-red-bar caption for solid orange bars"),\n'
     '    (r"is\\s+underpowered\\s+and\\s+means", "no post-hoc-power framing of Egger null"),'),
]


def atomic(path, text):
    d = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".r31g-", suffix=".tmp")
    os.close(fd)
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, path)


def read(rel):
    return io.open(os.path.join(ROOT, rel), encoding="utf-8", newline="").read()


def main(apply):
    report = []
    edits = {}  # rel -> text

    def plan(rel, old, new, note):
        t = edits.get(rel, read(rel))
        n = t.count(old)
        report.append((rel, note, n))
        if n:
            edits[rel] = t.replace(old, new)

    for rel, old, new in CHAIN_OPS:
        plan(rel, old, new, "chain r31")
    for rel in ("code/465_p0p1p2_verify.py", "code/467_y1y4_verify.py", "code/469_z1z2_invariant_verify.py"):
        plan(rel, IMPORT_OP[0], IMPORT_OP[1], "import r31")
    for rel, old, new in TEXT_OPS:
        plan(rel, old, new, "465 caption lock")
    for old, new in VER_OPS:
        plan(VERIFIER, old, new, "verifier pattern")

    bad = [r for r in report if r[2] == 0]
    for rel, note, n in report:
        print("%s %-38s %-20s n=%d" % ("OK " if n else "ERR", os.path.basename(rel), note, n))
    if bad:
        print("\nABORT: %d op(s) not found" % len(bad))
        return 1

    # numeric bump: every literal 4201 in the listed gate scripts
    numreport = []
    for rel in NUM_FILES:
        t = edits.get(rel, read(rel))
        n = t.count("4201")
        numreport.append((rel, n))
        if n:
            edits[rel] = t.replace("4201", "4202")
    print("\nmultiset bump 4201->4202:")
    for rel, n in numreport:
        print("  %-42s n=%d" % (os.path.basename(rel), n))
    if sum(n for _, n in numreport) == 0:
        print("ABORT: no 4201 literal found")
        return 1

    if not apply:
        print("\nDRY-RUN: %d files would change" % len(edits))
        return 0

    for rel, t in edits.items():
        atomic(os.path.join(ROOT, rel), t)
        print("WROTE", rel)
    print("\nAPPLIED: %d files" % len(edits))
    return 0


if __name__ == "__main__":
    sys.exit(main("APPLY" in sys.argv))
