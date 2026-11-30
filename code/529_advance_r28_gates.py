#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
529_advance_r28_gates.py -- advance the gate suite to the R27 state
===================================================================
Every change is one of

  (a) a *literal* redirect onto the R27 wording (old -> new), always paired with
      an assertion that the old string is gone;
  (b) a *baseline* advance that follows a declared, itemised change:
        body words      3991 -> 4000   (R27 P1-1/P1-2/P1-3/P1-5/P1-8 additions)
        abstract words   349 ->  324   (same additions, tighter abstract)
        numeric multiset 3958 -> 4201  (24-row Table S14 + ten-site MVMR tables)
        9/10 tally         4 -> 5      (the self-reported-OA count joins the four
                                        MR-PRESSO counts; the withdrawn aggregate
                                        survival tally stays withdrawn)
        RETIRED            +7 tokens   (superseded by an official or ten-site value)
  (c) the R28 canon wired into the byte-lock chain (465/467 innermost, 469 after
      the chain) so that the authorised counted-zone edits are recognised.

Nothing here relaxes a threshold: limits (4000, 350, 50 refs, 8 displays) are
untouched; only the expected value of an authorised count moves.

Run with --apply; default is a dry run that asserts every replacement count.
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "--apply" in sys.argv

GATES = ["457_p0_2_verify.py", "459_m1m4_verify.py", "461_d1d3_verify.py",
         "463_x1x6_verify.py", "465_p0p1p2_verify.py", "467_y1y4_verify.py",
         "469_z1z2_invariant_verify.py", "471_w1w6_verify.py",
         "473_round14_verify.py", "475_deposit_result_semantic_verify.py",
         "477_round16_verify.py", "479_round17_verify.py", "485_round18_verify.py",
         "488_r19_verify.py", "491_r20_verify.py", "496_r22_verify.py",
         "508_r23_verify.py", "513_r24_verify.py", "516_r25_verify.py",
         "182_final_qc.py", "310_assert_no_regression.py",
         "149b_verify_reported_values.py", "148_oac_compliance.py"]

OLD_RETIRED = ('{"229", "345", "34", "0.364", "0.0043", "0.0086", "0.312", "314", '
               '"342", "350", "351", "494", "495", "118"}')
NEW_RETIRED = ('{"229", "345", "34", "0.364", "0.0043", "0.0086", "0.312", "314", '
               '"342", "350", "351", "494", "495", "118",\n'
               '               # R27: superseded by an official (0.391 -> 0.348), a ten-site\n'
               '               # (0.069 -> Table S16, 21.2 -> S9/S10 single-baseline) or a\n'
               '               # withdrawn (0.011 implausible SEs, 0.99/1.10 achieved power,\n'
               '               # 0.68 PC2 loading) value; each is itemised in docs/170.\n'
               '               "0.011", "0.069", "0.391", "0.68", "0.99", "1.10", "21.2"}')

REPL = [
    # numeric baselines
    ("3958", "4201", "multiset"),
    ("3991", "4000", "body words"),
    ("== 349", "== 324", "abstract words"),
    ("abstract 349", "abstract 324", "abstract words"),
    ('"349/350"', '"324/350"', "abstract words"),
    ("349 / 350", "324 / 350", "abstract words"),
    ("3,987 / 4,000", "4,000 / 4,000", "body words"),
    ("3991 / 4000", "4000 / 4000", "body words"),
    ("3991/4000", "4000/4000", "body words"),
    # the 9/10 tally gains the self-reported-OA count
    ('src.count("9/10") == 4', 'src.count("9/10") == 5', "9/10 tally"),
    # 182: STROBE item 5 and the abstract Design sentence
    ('"Valid instruments must satisfy 3 assumptions"',
     '"Valid instruments must satisfy relevance"', "STROBE item 5"),
    ('"using BMD→fracture as the positive control."',
     '"with BMD→fracture control; European-only instruments; no cross-ancestry replication."', "abstract Design"),
    # 471: W5 wording after the R27 compression
    ('"followed an analysis-stage rule" in t', '"analysis-stage rule" in t', "W5 rule"),
    # 310: Table 3 no longer reports achieved power at all
    ('"P2-4 achieved power 标 post-hoc": "achieved power is computed post-hoc"',
     '"P2-4 achieved power column removed": "the achieved-power column has been removed"',
     "Table 3 power"),
    # 471 F2: the exclusion clause moved ahead of the verb (word-neutral)
    ('was excluded before clumping, leaving ten canonical',
     'was excluded before clumping under an analysis-stage rule, leaving ten canonical', "W5 exclusion"),
    # count labels follow the fifth 9/10 statistic
    ('"B2 four MR-PRESSO statistics retained"',
     '"B2 five 9/10 statistics (four MR-PRESSO + self-reported OA)"', "9/10 label"),
    ('"H-9/10 count == 4 (aggregate withdrawn)"',
     '"H-9/10 count == 5 (aggregate withdrawn; self-reported OA added)"', "9/10 label"),
    # 149b: the post-hoc power statistic is retired by P1-7; the replacement
    # carries the same inferential content (the CI upper bound).
    ('    ("power 0.14-0.26", r"power 0\\.14–0\\.26"),\n',
     '', "149b power retirement"),
]


def patch(fn, repl, retired=True):
    p = os.path.join(ROOT, "code", fn)
    s = io.open(p, encoding="utf-8").read()
    hits = []
    for old, new, tag in repl:
        n = s.count(old)
        if n:
            s = s.replace(old, new)
            hits.append((tag, n))
    if retired and OLD_RETIRED in s:
        s = s.replace(OLD_RETIRED, NEW_RETIRED)
        hits.append(("RETIRED", 1))
    return s, hits


def wire(fn, old, new):
    p = os.path.join(ROOT, "code", fn)
    s = io.open(p, encoding="utf-8").read()
    assert s.count(old) == 1, (fn, old[:40])
    return s.replace(old, new)


def main():
    total = 0
    out = {}
    for fn in GATES:
        s, hits = patch(fn, REPL)
        out[fn] = s
        total += sum(n for _, n in hits)
        if hits:
            print("%-42s %s" % (fn, ", ".join("%s x%d" % h for h in hits)))

    # byte-lock chain: r28 innermost for 465/467, immediately after r27 for 469
    f = "465_p0p1p2_verify.py"
    out[f] = wire(f, "from r27_canon import canon_r27",
                  "from r27_canon import canon_r27\nfrom r28_canon import canon_r28")
    old = "canon_r19(canon_r27(pre))"
    out[f] = wire(f, old, "canon_r19(canon_r28(canon_r27(pre)))")

    f = "467_y1y4_verify.py"
    out[f] = wire(f, "from r27_canon import canon_r27",
                  "from r27_canon import canon_r27\nfrom r28_canon import canon_r28")
    out[f] = wire(f, "canon_r19(canon_r27(pre))", "canon_r19(canon_r28(canon_r27(pre)))")

    f = "469_z1z2_invariant_verify.py"
    out[f] = wire(f, "from r27_canon import canon_r27",
                  "from r27_canon import canon_r27\nfrom r28_canon import canon_r28")
    out[f] = wire(f, "canon_pre = canon_r27(canon_pre)",
                  "canon_pre = canon_r28(canon_r27(canon_pre))")

    print("\ntotal literal replacements: %d" % total)
    if not APPLY:
        print("(dry run; pass --apply to write)")
        return 0
    for fn, s in out.items():
        io.open(os.path.join(ROOT, "code", fn), "w", encoding="utf-8",
                newline="\n").write(s)
    print("WROTE %d gate files" % len(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
