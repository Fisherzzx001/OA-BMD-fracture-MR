# -*- coding: utf-8 -*-
"""R32 gate wiring — advance (never relax) the gate baselines.

1. multiset 4202 -> 4251 in 17 gate scripts (eleven new tokens come from the
   ten-site embedded S9, one from the R32 Table S22 checklist line; eleven old
   tokens are itemised in RETIRED below).  Every assertion stays exact-equality.
2. RETIRED += 11 S9-Egger/I2 tokens rendered obsolete by the ten-site upgrade.
3. r32 canon chained OUTERMOST in 465/467/469 (brackets generated, never typed).
4. R30 verifier gains the R32 negative variants and positive anchors.

Run:  python code/548_r32_gatefix.py [APPLY]
"""
import io
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "APPLY" in sys.argv

# 17 scripts carrying the multiset assertion (including the two historical
# drivers whose docstrings mention the old value).
NUM_FILES = [
    "code/457_p0_2_verify.py", "code/463_x1x6_verify.py", "code/465_p0p1p2_verify.py",
    "code/467_y1y4_verify.py", "code/469_z1z2_invariant_verify.py",
    "code/471_w1w6_verify.py", "code/473_round14_verify.py", "code/477_round16_verify.py",
    "code/479_round17_verify.py", "code/485_round18_verify.py", "code/488_r19_verify.py",
    "code/491_r20_verify.py", "code/496_r22_verify.py", "code/513_r24_verify.py",
    "code/516_r25_verify.py", "code/544_r31_carrier_remediation.py",
    "code/r31_canon.py",
]

RETIRED_FILES = [
    "code/457_p0_2_verify.py", "code/463_x1x6_verify.py", "code/465_p0p1p2_verify.py",
    "code/467_y1y4_verify.py", "code/469_z1z2_invariant_verify.py",
    "code/471_w1w6_verify.py", "code/473_round14_verify.py", "code/485_round18_verify.py",
    "code/488_r19_verify.py", "code/491_r20_verify.py",
]
RETIRED_ADD = ('"0.166", "0.311", "0.798", "0.855", "0.988", "64.49", '
               '"79.71", "82.05", "82.73", "83.39", "83.40",')

# r32 canon outermost: 465/467 use zones(canon_r32(...)) while 469 chains
# canon_r32 around canon_r31.  Brackets are generated programmatically.
CHAIN = ("canon_r32(canon_r31(canon_r30(canon_r26(canon_r25(canon_r24(canon_r24("
         "canon_r23(canon_r22(canon_r21(canon_r20(canon_r19(canon_r29(canon_r28("
         "canon_r27(pre))))))))))))))")
CHAIN_OPS = [
    ("code/465_p0p1p2_verify.py",
     "    pa, pb = zones(canon_r31(canon_r30(canon_r26(canon_r25(canon_r24(canon_r24(canon_r23(canon_r22(canon_r21(canon_r20(canon_r19(canon_r29(canon_r28(canon_r27(pre))))))))))))))",
     "    pa, pb = zones(" + CHAIN + ")"),
    ("code/467_y1y4_verify.py",
     "    pa, pb = body_zones(canon_r31(canon_r30(canon_r26(canon_r25(canon_r24(canon_r24(canon_r23(canon_r22(canon_r21(canon_r20(canon_r19(canon_r29(canon_r28(canon_r27(pre))))))))))))))); ca, cb = body_zones(src)",
     "    pa, pb = body_zones(" + CHAIN + "); ca, cb = body_zones(src)"),
    ("code/469_z1z2_invariant_verify.py",
     "        canon_pre = canon_r31(canon_r30(canon_r29(canon_r28(canon_r27(canon_pre)))))",
     "        canon_pre = canon_r32(canon_r31(canon_r30(canon_r29(canon_r28(canon_r27(canon_pre))))))"),
]
IMPORT_OLD = "from r31_canon import canon_r31"
IMPORT_NEW = "from r31_canon import canon_r31\nfrom r32_canon import canon_r32"

VERIFIER = "code/r30_delivery_consistency_verify.py"
VER_OPS = [
    ('    ck("from r31_canon import canon_r31" in rd(rel), rel + " imports r31 canon")',
     '    ck("from r31_canon import canon_r31" in rd(rel), rel + " imports r31 canon")\n'
     '    ck("from r32_canon import canon_r32" in rd(rel), rel + " imports r32 canon")'),
    ('ck("canon_r31(canon_r30(canon_r29(canon_r28(canon_r27(canon_pre)))))" in\n'
     '   rd("code/469_z1z2_invariant_verify.py"), "469 r31 canon applied outermost")',
     'ck("canon_r32(canon_r31(canon_r30(canon_r29(canon_r28(canon_r27(canon_pre))))))" in\n'
     '   rd("code/469_z1z2_invariant_verify.py"), "469 r32 canon applied outermost")'),
    ('    (r"is\\s+underpowered\\s+and\\s+means", "no post-hoc-power framing of Egger null"),',
     '    (r"is\\s+underpowered\\s+and\\s+means", "no post-hoc-power framing of Egger null"),\n'
     '    (r"Statistical\\s+power\\s+of\\s+the\\s+two-sample\\s+MR\\s+design", "no retired Figure S16 name"),\n'
     '    (r"0\\.09\\s+is\\s+MDE", "no dangling 0.09 legend aside"),\n'
     '    (r"Tables\\s+3/S13", "no Table 3 cross-reference for per-SNP F"),\n'
     '    (r"Two\\s+attenuation\\s+conventions\\s+are\\s+shown", "no dual-convention S9 residue"),\n'
     '    (r"either\\s+attenuation\\s+column", "no either-column S9 residue"),'),
]


def atomic(path, text):
    d = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".r32g-", suffix=".tmp")
    os.close(fd)
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, path)


def read(rel):
    return io.open(os.path.join(ROOT, rel), encoding="utf-8", newline="").read()


def main():
    edits = {}
    problems = []

    def plan(rel, old, new, tag, want=1):
        t = edits.get(rel, read(rel))
        n = t.count(old)
        if n != want:
            problems.append((rel, tag, n, want))
            return
        edits[rel] = t.replace(old, new)

    # numeric multiset: every literal 4202 is advanced by exact equality.
    for rel in NUM_FILES:
        t = edits.get(rel, read(rel))
        n = t.count("4202")
        if n:
            edits[rel] = t.replace("4202", "4251")
        print("  %-42s multiset 4202x%d" % (rel.split("/")[-1], n))

    # RETIRED sets: append the eleven S9 tokens once per set.
    for rel in RETIRED_FILES:
        t = edits.get(rel, read(rel))
        marker = '"0.011", "0.069", "0.391", "0.68", "0.99", "1.10", "21.2",'
        if marker in t:
            n = t.count(marker)
            edits[rel] = t.replace(marker, marker + "\n                " + RETIRED_ADD)
        else:
            marker2 = '"0.011", "0.069", "0.391", "0.68", "0.99", "1.10", "21.2", "15.4", "28.5", "38.5", "87"}'
            marker3 = '"0.011", "0.069", "0.391", "0.68", "0.99", "1.10", "21.2"}'
            if marker2 in t:
                edits[rel] = t.replace(marker2,
                    '"0.011", "0.069", "0.391", "0.68", "0.99", "1.10", "21.2", "15.4", "28.5", "38.5", "87",\n'
                    '                 ' + RETIRED_ADD + '}')
            elif marker3 in t:
                edits[rel] = t.replace(marker3,
                    '"0.011", "0.069", "0.391", "0.68", "0.99", "1.10", "21.2",\n'
                    '                ' + RETIRED_ADD + '}')
            else:
                problems.append((rel, "RETIRED marker", 0, 1))

    for rel, old, new in CHAIN_OPS:
        plan(rel, old, new, "r32 canon chain")
    for rel in ("code/465_p0p1p2_verify.py", "code/467_y1y4_verify.py",
                "code/469_z1z2_invariant_verify.py"):
        plan(rel, IMPORT_OLD, IMPORT_NEW, "import r32")
    for old, new in VER_OPS:
        plan(VERIFIER, old, new, "verifier pattern")

    for rel, tag, n, want in problems:
        print("MISMATCH %-40s %-18s count=%d want=%d" % (rel, tag, n, want))
    if problems:
        raise SystemExit("ABORT: %d op(s) not found" % len(problems))

    if not APPLY:
        print("\nDRY-RUN: %d files would change" % len(edits))
        return 0
    for rel, text in edits.items():
        atomic(os.path.join(ROOT, rel), text)
        print("WROTE", rel)
    print("\nAPPLIED: %d files" % len(edits))
    return 0


if __name__ == "__main__":
    sys.exit(main())
