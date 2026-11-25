#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Design-time checker for R20 replacements: verify word/digit neutrality.

Counts mirror code/465 stats_nums and code/148 wordlike.  Legend-zone edits
only need digit-neutrality; counted-zone edits need BOTH neutral.
"""
import re
from collections import Counter

def nums(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    return Counter(re.findall(r"\d+\.?\d*", s))

def wordlike(s):
    return len([t for t in s.split() if re.search(r"[^\W_]", t, re.UNICODE)])

def narrow(s):
    return len(re.findall(r"[A-Za-z][A-Za-z0-9'\-]*", s))

# (id, zone, old, new)
EDITS = [
    # ---- counted body zone: word-neutral AND digit-neutral ----
    ("P1-1-L55", "body",
     "observed-versus-corrected difference p<0.05 for 9/10",
     "observed-versus-corrected difference 9/10, p<0.05 unstable"),
    ("P1-2-L101", "body",
     "conditional F below 4 in all but one mode; Table S28, Part B",
     "conditional F below 4 in most of the modes; Table S28, Part B"),
    # ---- legend/appendix zone: digit-neutral only ----
    ("P1-1-L119", "legend",
     "the observed-versus-corrected difference is significant for 9/10 pairs",
     "the observed-versus-corrected difference was nominally significant at 9/10 pairs but unstable under the SE bound"),
    ("P1-2-L410", "legend",
     "the two best-powered modes (HSM8, HSM10, n=5 and 4 with the largest instrument-correlation F) are both clearly positive and significant (p=0.0013 and 3.4×10⁻⁶)",
     "the modes with the largest instrument-correlation F (HSM8, HSM10, n=5 and 4) were numerically positive (p=0.0013 and 3.4×10⁻⁶), but under the recomputed Sanderson conditional F they are weak and non-informative for direction"),
    ("P1-3-L239", "legend",
     "BMD shows a directionally protective estimate (θ_BMD|OA β=−0.223, 95% CI −0.394 to −0.051; OR 0.80 per SD higher BMD) that is direction-consistent with, but not magnitude-matched to, the univariate positive control and is not credibly instrumented (see conditional-F diagnostic).",
     "BMD shows a numerically negative estimate (θ_BMD|OA β=−0.223, 95% CI −0.394 to −0.051; OR 0.80 per SD higher BMD) that is uninterpretable under weak conditional instruments and is not credibly instrumented (see the deposited conditional-F diagnostic); the interval is shown only for transparency and is not used for inference."),
]

print("=== R20 design neutrality check ===")
ok = True
for rid, zone, old, new in EDITS:
    dn = nums(old) == nums(new)
    wl = wordlike(new) - wordlike(old)
    nar = narrow(new) - narrow(old)
    print(f"{rid:14s} zone={zone:6s} digit_neutral={dn}  wordlike_delta={wl:+d}  narrow_delta={nar:+d}")
    if not dn:
        ok = False
        print("   digit diff:", (nums(new)-nums(old)), (nums(old)-nums(new)))
    if zone == "body" and (wl != 0 or nar != 0):
        ok = False
        print("   !! counted-zone edit is NOT word-neutral")
print("ALL_NEUTRAL:", ok)
