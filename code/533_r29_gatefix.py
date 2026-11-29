"""R29 gate redirection — stale positive-lock strings and retired tokens only.

No assertion is weakened: every replaced GOOD string is swapped for an R29
string that has been verified present in the corresponding carrier, and every
retired numeric token is the same four tokens already whitelisted in
code/457_p0_2_verify.py after the R29 attenuation-baseline decision.

Usage:
    python code/533_r29_gatefix.py          # dry-run
    python code/533_r29_gatefix.py APPLY    # atomic write
"""
import io
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))

R27_TOKENS = '"0.011", "0.069", "0.391", "0.68", "0.99", "1.10", "21.2"'
R29_ADD = ('"0.011", "0.069", "0.391", "0.68", "0.99", "1.10", "21.2",\n'
           '               # R29: share tokens retired when the same-set baseline replaced the\n'
           '               # height-independent-share claim (same four tokens as code/457).\n'
           '               "15.4", "28.5", "38.5", "87"}')
R29_ADD_COMPACT = ('"0.011", "0.069", "0.391", "0.68", "0.99", "1.10", "21.2", '
                   '"15.4", "28.5", "38.5", "87"}  # R27 + R29 retired share tokens')

OLD_R27_COMPACT = R27_TOKENS + '}  # R27'

# (filename, old, new, expected_count, rationale)
OPS = [
    # --- A. retired numeric tokens: same whitelist as code/457_p0_2_verify.py ---
    ("463_x1x6_verify", R27_TOKENS + '}', R29_ADD, 1, "463 H retired tokens"),
    ("469_z1z2_invariant_verify", OLD_R27_COMPACT, R29_ADD_COMPACT, 2, "469 E retired tokens (both HEAD and pre-remed paths)"),
    ("471_w1w6_verify", R27_TOKENS + '}', R29_ADD, 1, "471 A retired tokens"),
    ("473_round14_verify", R27_TOKENS + '}', R29_ADD, 1, "473 F3 retired tokens"),
    ("485_round18_verify", R27_TOKENS + '}', R29_ADD, 1, "485 retired tokens"),
    ("488_r19_verify", R27_TOKENS + '}', R29_ADD, 1, "488 B retired tokens"),
    ("491_r20_verify", R27_TOKENS + '}', R29_ADD, 1, "491 A1 retired tokens"),

    # --- B. 459: positive locks redirected to verified R29 text ---
    ("459_m1m4_verify",
     '"62\u201387% height-independent by estimate; BMI leaves it positive (collider-prone bound).",',
     '"no height-independent share is claimed.",', 1, "459 GOOD_BODY share claim removed"),
    ("459_m1m4_verify",
     '"62\u201387% is height-independent and not BMI-mediated in MVMR",',
     '"height and BMI conditioning leave the joint estimate positive (collider-prone bounds)",', 1,
     "459 GOOD_BODY conclusion redirected"),
    ("459_m1m4_verify",
     '"62\u201387% is height-independent by point estimate and not BMI-mediated (collider-prone bound)",',
     '"height and BMI were conditioned separately (collider-prone bound)",', 1,
     "459 GOOD_BODY point-estimate claim redirected"),
    ("459_m1m4_verify",
     '"a stature-proxy-attributable share",',
     '"On the same-set baseline height conditioning shifted it by \u221215.8% to +25.3%",', 1,
     "459 GOOD_BODY lower-bound language redirected"),
    ("459_m1m4_verify", '"height-independent by estimate",',
     '"no height-independent share is claimed",', 1, "459 DOCX GOOD string redirected"),
    ("459_m1m4_verify", '"62\u201387%", "13.5\u201338.5%",',
     '"\u221215.8% to +25.3%", "13.5\u201333.2%",', 1, "459 LOCKED reported values redirected"),
    ("459_m1m4_verify", 'ck("a stature-proxy-attributable share" in body,',
     'ck("no height-independent share is claimed" in body,', 1,
     "459 D embedded S9 downgrade anchor redirected"),

    # --- C. other stale positive locks ---
    ("488_r19_verify", "under random effects 7/10 were nominal and 5/10 family-wise.",
     "under random effects 7/10 were nominal and 5/10 family-wise (extension-only).", 1,
     "488 C abstract family-2 qualifier landed"),
    ("491_r20_verify", "sensitivity bound with random-effects survival at three sites",
     "sensitivity bound with random-effects survival at four sites at \u03b1=0.005 (eight nominal)", 1,
     "491 E cover BMI sensitivity count landed"),
    ("496_r22_verify", '"height-independent by point estimate" in body',
     '"no height-independent share is claimed" in body', 1, "496 C7 body share claim removed"),
    ("513_r24_verify", '"height-independent by point estimate" in md',
     '"no height-independent share is claimed" in md', 1, "513 C8 uncertainty pointer redirected"),
    ("516_r25_verify", "under random effects 7/10 were nominal and 5/10 family-wise.",
     "under random effects 7/10 were nominal and 5/10 family-wise (extension-only).", 1,
     "516 GOOD abstract family-2 qualifier landed"),
    ("516_r25_verify", "62\u201387% height-independent by estimate",
     "no height-independent share is claimed", 1, "516 GOOD share claim removed"),
]

# Strings that must NOT survive in gate code after APPLY (negative self-check).
NEGATIVE = [
    "62\u201387% height-independent by estimate",
    "62\u201387% is height-independent and not BMI-mediated",
    '"height-independent by point estimate" in body',
    '"height-independent by point estimate" in md',
    "random-effects survival at three sites",
]


def atomic(path, text):
    d = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".r29gate-", suffix=".tmp")
    os.close(fd)
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, path)


def main():
    apply = "APPLY" in sys.argv
    staged = {}
    for fn, old, new, want, why in OPS:
        p = os.path.join(HERE, fn + ".py")
        t = staged.get(p)
        if t is None:
            t = io.open(p, encoding="utf-8").read()
        n = t.count(old)
        if n != want:
            raise SystemExit("COUNT MISMATCH %s want=%d got=%d :: %s" % (fn, want, n, why))
        staged[p] = t.replace(old, new)
        print("  %-34s %s" % (fn, why))

    # Negative self-check on the staged text (no old lock string survives).
    for p, t in staged.items():
        for s in NEGATIVE:
            if s in t:
                raise SystemExit("NEGATIVE SELF-CHECK FAILED %s: %s" % (os.path.basename(p), s))

    print("DRY-RUN OK: %d ops to %d gate scripts" % (len(OPS), len(staged)))
    if not apply:
        return
    for p, t in sorted(staged.items()):
        atomic(p, t)
    print("APPLIED %d ops to %d gate scripts" % (len(OPS), len(staged)))


if __name__ == "__main__":
    main()
