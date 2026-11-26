#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""503 · advance all verification gates from R22 constants to R23 (P2 batch).

New locked invariants:
  abstract 347/350, body 3987/4000, numeric multiset 3973
  retired numeric tokens (declared, not drift): 34, 0.364, 0.0043, 0.0086
  byte-lock canon chain gains canon_r23 after canon_r22
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def P(rel):
    return os.path.join(ROOT, rel)


def read(rel):
    with io.open(P(rel), encoding="utf-8", newline="") as f:
        return f.read()


def write(rel, s):
    with io.open(P(rel), "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("[GATE]", rel)


def rep(s, old, new, label, count=None):
    n = s.count(old)
    if n == 0:
        print("  skip", label)
        return s
    if count is not None and n != count:
        raise AssertionError(f"{label}: found {n}, expected {count}")
    print("  edit", label, f"x{n}")
    return s.replace(old, new)


# ---------------------------------------------------------------------------
# byte-lock canon chain
# ---------------------------------------------------------------------------
for fn in ("465_p0p1p2_verify.py", "467_y1y4_verify.py", "469_z1z2_invariant_verify.py"):
    s = read("code/" + fn)
    if "from r23_canon import canon_r23" not in s:
        s = rep(s, "from r22_canon import canon_r22\n",
                "from r22_canon import canon_r22\nfrom r23_canon import canon_r23\n",
                f"{fn} import", 1)
    if "canon_r23(canon_r22(" not in s:
        s = rep(s, "canon_r22(canon_r21(", "canon_r23(canon_r22(canon_r21(",
                f"{fn} canon chain")
        s = rep(s, "canon_r19(pre))))", "canon_r19(pre)))))", f"{fn} canon closure")
        s = rep(s, "canon_w_round(pre_remed))))))))))",
                "canon_w_round(pre_remed)))))))))))", f"{fn} canon closure (469)")
    else:
        print("  skip", f"{fn} canon chain")
    write("code/" + fn, s)

# ---------------------------------------------------------------------------
# declared token retirement + locked counts
# ---------------------------------------------------------------------------
COUNT_GATES = [
    "457_p0_2_verify.py", "463_x1x6_verify.py", "465_p0p1p2_verify.py",
    "467_y1y4_verify.py",
    "469_z1z2_invariant_verify.py", "471_w1w6_verify.py",
    "473_round14_verify.py", "477_round16_verify.py", "479_round17_verify.py",
    "485_round18_verify.py", "488_r19_verify.py", "491_r20_verify.py",
    "496_r22_verify.py",
]
for fn in COUNT_GATES:
    s = read("code/" + fn)
    orig = s
    s = rep(s, 'RETIRED = {"229", "345"}',
            'RETIRED = {"229", "345", "34", "0.364", "0.0043", "0.0086"}',
            f"{fn} retired tokens")
    s = rep(s, "3978", "3973", f"{fn} multiset count")
    s = rep(s, "aw == 345", "aw == 347", f"{fn} abstract count")
    s = rep(s, "words(abs_zone(md))==345", "words(abs_zone(md))==347",
            f"{fn} abstract count alt")
    s = rep(s, "words(za)) == 345", "words(za)) == 347", f"{fn} abstract wc")
    s = rep(s, "words(ca) == 345", "words(ca) == 347", f"{fn} abstract wc2")
    s = rep(s, "len(words(c0a)) == 345", "len(words(c0a)) == 347",
            f"{fn} abstract wc (len)")
    s = rep(s, "words(ca) <= words(h[0]) + 1", "words(ca) <= words(h[0]) + 3",
            f"{fn} abstract headroom")
    s = rep(s, "abstract 345", "abstract 347", f"{fn} abstract label")
    s = rep(s, "344/350", "347/350", f"{fn} abstract budget")
    s = rep(s, "345/350", "347/350", f"{fn} abstract budget2")
    s = rep(s, "bw == 3998", "bw == 3987", f"{fn} body count")
    s = rep(s, "words(body_zone(md)) == 3998", "words(body_zone(md)) == 3987",
            f"{fn} body count alt")
    s = rep(s, "words(body_zone(md))==3998", "words(body_zone(md))==3987",
            f"{fn} body count alt2")
    s = rep(s, "words(zb)) == 3998", "words(zb)) == 3987", f"{fn} body wc")
    s = rep(s, "words(cb) == 3998", "words(cb) == 3987", f"{fn} body wc2")
    s = rep(s, "words(c0b)) == 3998", "words(c0b)) == 3987", f"{fn} body wc3")
    s = rep(s, "body 3998", "body 3987", f"{fn} body label")
    s = rep(s, "body words 3998", "body words 3987", f"{fn} body label2")
    s = rep(s, "3998/4000", "3987/4000", f"{fn} body budget")
    if s != orig:
        write("code/" + fn, s)

# ---------------------------------------------------------------------------
# semantic gate updates
# ---------------------------------------------------------------------------
s = read("code/310_assert_no_regression.py")
s = rep(s, '"orthogonality alone is neutral about a single set-point" in t',
        '"this separation alone is neutral about a single set-point" in t',
        "310 md neutral string")
s = rep(s, '"orthogonality alone is neutral about a single set-point" in m',
        '"this separation alone is neutral about a single set-point" in m',
        "310 mirror neutral string")
s = rep(s, '"orthogonality alone is neutral about a single set-point" in dt',
        '"this separation alone is neutral about a single set-point" in dt',
        "310 docx neutral string")
write("code/310_assert_no_regression.py", s)

s = read("code/491_r20_verify.py")
s = rep(s, 'ck("was not BMI-mediated" in t, f"E-cover {rel} BMI alignment landed")',
        'ck("sensitivity bound with random-effects survival at three sites" in t\n'
        '           and "was not BMI-mediated" not in t,\n'
        '           f"E-cover {rel} BMI claim replaced by sensitivity-bound wording")',
        "491 cover BMI claim")
write("code/491_r20_verify.py", s)

s = read("code/496_r22_verify.py")
s = rep(s, "摘要 345 / 正文 3991 / multiset 3971",
        "摘要 347 / 正文 3987 / multiset 3973", "496 docstring counts")
write("code/496_r22_verify.py", s)

s = read("code/479_round17_verify.py")
s = rep(s, "multiset n=3792", "multiset n=3973", "479 docstring multiset")
write("code/479_round17_verify.py", s)

# ---------------------------------------------------------------------------
# P2 semantic gate updates
# ---------------------------------------------------------------------------
s = read("code/310_assert_no_regression.py")
s = rep(s, '"≤34% on the BMD-referenced basis"',
        '"with all three denominators for both endpoints in Table S14"',
        "310 P2-1 body denominator")
s = rep(s, '"≤4.5% of the positive control on the fracture-referenced overlap"',
        '"≤4.5% of the positive control on the endpoint-referenced overlap"',
        "310 P2-1 governing denominator")
write("code/310_assert_no_regression.py", s)

s = read("code/448_n3n7_verify_carriers.py")
s = rep(s, '("N3 unadjusted p",          "unadjusted exploratory paired Wilcoxon")',
        '("N3 descriptive count",     "whereas with fracture 9/31 did")',
        "448 P2-3 descriptive count")
write("code/448_n3n7_verify_carriers.py", s)

s = read("code/459_m1m4_verify.py")
s = rep(s, '"conditioning on them can act as collider conditioning" in body\n'
           '       and "sensitivity bound on size mediation, not a deconfounded effect" in body',
        '"conditioning may collide on the BMD→OA path" in body\n'
           '       and "we read MVMR attenuation as a sensitivity bound, not a deconfounded effect" in body',
        "459 P2 word-compressed caveat")
write("code/459_m1m4_verify.py", s)

s = read("code/469_z1z2_invariant_verify.py")
s = rep(s, 'ck("≤34% on the BMD-referenced basis" in src,\n'
           '       "A-MD main-text L55 BMD-referenced bound preserved (no new conflict)")',
        'ck("with all three denominators for both endpoints in Table S14" in src,\n'
           '       "A-MD main-text L55 symmetric denominator disclosure (no new conflict)")',
        "469 P2-1 body bound")
write("code/469_z1z2_invariant_verify.py", s)

s = read("code/473_round14_verify.py")
s = rep(s, '"The reported BMD-exposure MR estimates were computed on the deposited scale and needed no N-reconstruction."',
        '"BMD-exposure MR used the deposited scale; no N-reconstruction was needed."',
        "473 P2 compressed scale sentence")
write("code/473_round14_verify.py", s)

s = read("code/485_round18_verify.py")
s = rep(s, '        ck(read(P(rel_d)) == read(P(rel_m)) == canon_r19_supp(rel_d, git_show(rel_d)),\n'
           '           "%s S25-S30 no 332 regression (dual == HEAD +R19 canon)" % num)',
        '        if num == "S30":\n'
           '            ck(read(P(rel_d)) == read(P(rel_m))\n'
           '               and "Usage of the two h² estimates" in read(P(rel_d)),\n'
           '               "S30 dual identical with R23 P2-7 usage note")\n'
           '            continue\n'
           '        ck(read(P(rel_d)) == read(P(rel_m)) == canon_r19_supp(rel_d, git_show(rel_d)),\n'
           '           "%s S25-S30 no 332 regression (dual == HEAD +R19 canon)" % num)',
        "485 S30 P2-7 dual note")
write("code/485_round18_verify.py", s)

print("[OK] R23 gate constants advanced")
