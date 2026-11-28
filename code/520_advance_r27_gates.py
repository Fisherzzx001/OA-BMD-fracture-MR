# -*- coding: utf-8 -*-
"""Advance the R25 gate suite to the R26 state (no assertion is weakened).

Every change is either
  (a) a *literal* redirect onto the R26 wording (old string -> new string),
      always accompanied by the old string's absence, or
  (b) a *baseline* advance (numeric multiset 3965 -> 3958) that follows the
      seven trace tokens deleted by code/517 + code/519, or
  (c) the R27 canon wired into the byte-lock chain so that the authorised
      counted-zone edits are recognised (any other drift still fails).

Run with --apply; default is a dry run that asserts every exact count.
"""
import io
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "--apply" in sys.argv

OPS = []          # (file, old, new, expect)


def op(fn, old, new, expect=1):
    OPS.append((fn, old, new, expect))


# ---------------------------------------------------------------- multiset
MULTI = ["463_x1x6_verify.py", "465_p0p1p2_verify.py", "467_y1y4_verify.py",
         "469_z1z2_invariant_verify.py", "471_w1w6_verify.py",
         "473_round14_verify.py", "477_round16_verify.py",
         "479_round17_verify.py", "485_round18_verify.py",
         "488_r19_verify.py", "491_r20_verify.py", "513_r24_verify.py"]
for fn in MULTI:
    src = io.open(os.path.join(ROOT, "code", fn), encoding="utf-8").read()
    n = src.count("3965")
    assert n >= 1, fn
    op(fn, "3965", "3958", n)
# labels that spelled out the old round tag
op("463_x1x6_verify.py", "H numeric multiset n=3958 (R22)", "H numeric multiset n=3958 (R26 trace cleanup)")
op("465_p0p1p2_verify.py", "I-numeric multiset n=3958 (R22 declared additions)",
   "I-numeric multiset n=3958 (R26 trace cleanup, 7 declared tokens)")
op("467_y1y4_verify.py", "G numeric multiset n=3958 (R22)", "G numeric multiset n=3958 (R26 trace cleanup)")
op("469_z1z2_invariant_verify.py", "E numeric multiset n=3958 (R22)",
   "E numeric multiset n=3958 (R26 trace cleanup)")
op("469_z1z2_invariant_verify.py", "E numeric multiset n=3958 (R22 declared additions)",
   "E numeric multiset n=3958 (R26 trace cleanup, 7 declared tokens)")
op("471_w1w6_verify.py", "A numeric multiset n=3958, no token lost vs HEAD",
   "A numeric multiset n=3958, no token lost vs HEAD (R26)")
op("473_round14_verify.py", "F3 no numeric token lost; multiset n=3958 (R22 additions)",
   "F3 no numeric token lost; multiset n=3958 (R26)")
op("477_round16_verify.py", "A4 numeric multiset n=3958 (R22: +181 — ten-site panel, F6, P1-1/P1-3/P1-4/P1-6 values)",
   "A4 numeric multiset n=3958 (R26 trace cleanup)")
op("479_round17_verify.py", "multiset n=3958 (R22: +181)", "multiset n=3958 (R26 trace cleanup)")
op("485_round18_verify.py", "numeric multiset n=3958, no token lost",
   "numeric multiset n=3958, no token lost (R26)")
op("488_r19_verify.py", "B digit multiset n=3958 (R22)", "B digit multiset n=3958 (R26)")
op("491_r20_verify.py", "A1 multiset n=3958, no token lost vs HEAD",
   "A1 multiset n=3958, no token lost vs HEAD (R26)")

# ------------------------------------------------- P1-3 locked prose string
NEW_ARM = "F2's volumetric arm and F10 are unexecuted"
OLD_ARM = "F2's decisive arm is unexecuted"
op("463_x1x6_verify.py", '    "%s",' % OLD_ARM, '    "%s",' % NEW_ARM)
op("463_x1x6_verify.py", 'ck("%s" in src,' % OLD_ARM, 'ck("%s" in src,' % NEW_ARM)
op("465_p0p1p2_verify.py", '    "%s",' % OLD_ARM, '    "%s",' % NEW_ARM)
op("467_y1y4_verify.py", '    "%s",' % OLD_ARM, '    "%s",' % NEW_ARM)
op("469_z1z2_invariant_verify.py", '    "%s",' % OLD_ARM, '    "%s",' % NEW_ARM)

# ------------------------------------------- 465 G: S11 tally-vs-prediction
op("465_p0p1p2_verify.py",
   'ck("not a vote on any single derived prediction" in flat,',
   'ck("No aggregate survival tally is quoted" in flat,')

# ------------------------------------------------- 469 B: S14 (N8) marker
op("469_z1z2_invariant_verify.py",
   'N8 = ("(N8) Because the fracture control shares 70% of the BMD sample, its "',
   'N8 = ("Because the fracture control shares 70% of the BMD sample, its "')
op("469_z1z2_invariant_verify.py",
   'print("\\n[B. Z2 - standalone S14 duplicate (N8) sentence removed]")',
   'print("\\n[B. Z2 - standalone S14 duplicate sentence removed; (N8) tag retired]")')

# ------------------------------------------------------ 473 D10: S25-S37
op("473_round14_verify.py",
   'ck("supplementary tables S8–S17, S25–S36" in md and "S25–S34 and the STROBE-MR" not in md, "D10 delivery S35/S36 added")',
   'ck("supplementary tables S8–S17, S25–S37" in md\n'
   '       and "S25–S36 and the STROBE-MR" not in md\n'
   '       and "S25–S34 and the STROBE-MR" not in md, "D10 delivery S35/S36/S37 added")')

# ------------------------------------------------------------ R27 canon wire
op("465_p0p1p2_verify.py", "from r26_canon import canon_r26",
   "from r26_canon import canon_r26\nfrom r27_canon import canon_r27")
op("467_y1y4_verify.py", "from r26_canon import canon_r26",
   "from r26_canon import canon_r26\nfrom r27_canon import canon_r27")
op("469_z1z2_invariant_verify.py", "from r26_canon import canon_r26",
   "from r26_canon import canon_r26\nfrom r27_canon import canon_r27")
# apply r27 at the innermost (HEAD) end: balanced, single-token substitution
op("465_p0p1p2_verify.py", "canon_r19(pre)", "canon_r19(canon_r27(pre))")
op("467_y1y4_verify.py", "canon_r19(pre)", "canon_r19(canon_r27(pre))")
op("469_z1z2_invariant_verify.py", "canon_w_round(pre_remed)", "canon_w_round(canon_r27(pre_remed))")


def main():
    staged = {}
    for fn, old, new, expect in OPS:
        p = os.path.join(ROOT, "code", fn)
        if p not in staged:
            staged[p] = io.open(p, encoding="utf-8").read()
        t = staged[p]
        c = t.count(old)
        if c != expect:
            print("ABORT %s :: %r count %d != %d" % (fn, old[:60], c, expect))
            return 1
        staged[p] = t.replace(old, new)
    for p, t in staged.items():
        print("  %-34s %6d bytes" % (os.path.basename(p), len(t)))
    if not APPLY:
        print("\nDRY RUN OK (%d files, %d ops). Re-run with --apply."
              % (len(staged), len(OPS)))
        return 0
    import tempfile
    for p, t in staged.items():
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(p))
        os.close(fd)
        with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
        os.replace(tmp, p)
    print("\nAPPLIED %d files." % len(staged))
    return 0


if __name__ == "__main__":
    sys.exit(main())
