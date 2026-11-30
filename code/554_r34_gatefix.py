#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R34 gate advancement (read/drive, exact-equality re-pins, no relaxations).

1. multiset 4251 -> 4254 in 15 verifier scripts (three new tokens from the
   Data-availability version pin: 88190, 9, 2.8 retained as historical).
2. canon chain: import + apply canon_r34 OUTERMOST in 465/467/469, and update
   the R30 delivery verifier's import/outermost assertions.
3. 454: advance the FinnGen wording anchor.
4. 534: will be re-pinned after the zip rebuild (separate step).

Run:  python code/554_r34_gatefix.py          # dry-run
      python code/554_r34_gatefix.py --apply
"""
import io, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "--apply" in sys.argv
cache = {}
errors = []

MULTI = [
    "457_p0_2_verify.py", "463_x1x6_verify.py", "465_p0p1p2_verify.py",
    "467_y1y4_verify.py", "469_z1z2_invariant_verify.py", "471_w1w6_verify.py",
    "473_round14_verify.py", "477_round16_verify.py", "479_round17_verify.py",
    "485_round18_verify.py", "488_r19_verify.py", "491_r20_verify.py",
    "496_r22_verify.py", "513_r24_verify.py", "516_r25_verify.py",
]

def get(rel):
    p = os.path.join(ROOT, "code", rel)
    if rel not in cache:
        cache[rel] = io.open(p, encoding="utf-8", newline="").read()
    return cache[rel]

def put(rel, text):
    cache[rel] = text

def rep(rel, old, new, want=1):
    t = get(rel)
    c = t.count(old)
    if c != want:
        errors.append((rel, c, want, old[:70]))
        return
    put(rel, t.replace(old, new))

# ---- 1. multiset exact-equality re-pin
for rel in MULTI:
    t = get(rel)
    put(rel, t.replace("4251", "4254"))

# ---- 2. canon wiring
for rel in ("465_p0p1p2_verify.py", "467_y1y4_verify.py", "469_z1z2_invariant_verify.py"):
    rep(rel, "from r32_canon import canon_r32",
        "from r32_canon import canon_r32\nfrom r34_canon import canon_r34")
    # outer chain call: canon_r34 wraps the existing r32 outermost expression.
rep("465_p0p1p2_verify.py",
    "canon_r32(canon_r31(canon_r30(canon_r26(canon_r25(canon_r24(canon_r24(canon_r23(canon_r22(canon_r21(canon_r20(canon_r19(canon_r29(canon_r28(canon_r27(pre))))))))))))))))",
    "canon_r34(canon_r32(canon_r31(canon_r30(canon_r26(canon_r25(canon_r24(canon_r24(canon_r23(canon_r22(canon_r21(canon_r20(canon_r19(canon_r29(canon_r28(canon_r27(pre)))))))))))))))))")
rep("467_y1y4_verify.py",
    "canon_r32(canon_r31(canon_r30(canon_r26(canon_r25(canon_r24(canon_r24(canon_r23(canon_r22(canon_r21(canon_r20(canon_r19(canon_r29(canon_r28(canon_r27(pre))))))))))))))))",
    "canon_r34(canon_r32(canon_r31(canon_r30(canon_r26(canon_r25(canon_r24(canon_r24(canon_r23(canon_r22(canon_r21(canon_r20(canon_r19(canon_r29(canon_r28(canon_r27(pre)))))))))))))))))")
rep("469_z1z2_invariant_verify.py",
    "canon_r32(canon_r31(canon_r30(canon_r29(canon_r28(canon_r27(canon_pre))))))",
    "canon_r34(canon_r32(canon_r31(canon_r30(canon_r29(canon_r28(canon_r27(canon_pre)))))))")

# ---- 3. 454 anchor
rep("454_n8n11_verify.py", '"confirmed direction at all five sites",',
    '"showed direction at all five sites",')



def main():
    if errors:
        for rel, c, want, what in errors:
            print("MISMATCH %s count=%d want=%d :: %s" % (rel, c, want, what))
        raise SystemExit(1)
    if not APPLY:
        print("DRY-RUN OK: %d files would change" % len(cache))
        return
    import py_compile
    for rel, text in cache.items():
        p = os.path.join(ROOT, "code", rel)
        io.open(p, "w", encoding="utf-8", newline="\n").write(text)
        try:
            py_compile.compile(p, doraise=True)
        except Exception as e:
            print("COMPILE FAIL", rel, e)
            raise
    print("APPLIED: wrote %d gate scripts (all compile)" % len(cache))

if __name__ == "__main__":
    main()
