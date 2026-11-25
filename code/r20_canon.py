# -*- coding: utf-8 -*-
"""Round-20 authorized byte-lock canon (single source for code/465,467,469).

R20 legitimately edits two counted-body spans (both word- and digit-neutral):
  * P1-1  "observed-versus-corrected difference p<0.05 for 9/10"
       -> "observed-versus-corrected difference 9/10, p<0.05 unstable"
  * P1-2  "conditional F below 4 in all but one mode"
       -> "conditional F below 4 in most of the modes"
These gates compare zones byte-for-byte against a pre-remediation snapshot,
so the snapshot must be advanced by EXACTLY these substitutions before
comparison.  Any other drift remains a hard byte-level failure.

Both ops are word-neutral (both tokenisers) and digit-neutral, so the
3994/344 word counts and the n=3776 numeric multiset stay invariant.
Idempotent: each op skips when its NEW marker is already present.
"""

R20_BODY_CANON = [
    ("observed-versus-corrected difference p<0.05 for 9/10",
     "observed-versus-corrected difference 9/10, p<0.05 unstable"),
    ("conditional F below 4 in all but one mode",
     "conditional F below 4 in most of the modes"),
]


def canon_r20(text):
    """Advance a snapshot that has already passed through canon_r19 to the
    R20 landing state.  Guard: skip when new marker already present so a
    second application cannot double-append (old is a substring of neither
    here, but the guard makes the module robust to partial-landing states)."""
    for old, new in R20_BODY_CANON:
        if new in text:
            continue
        if old in text:
            text = text.replace(old, new)
    return text
