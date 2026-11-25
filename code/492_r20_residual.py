"""
code/492_r20_residual.py — R20 post-gate residual remediation
================================================================================
Triggered by the full-gate re-run after R20 APPLY (code/489 + code/490 + 491):
4 gates failed -- 459 (1), 461 (1), 463 (3), 485 (3).

Root causes (two classes, both traceable to R20 P1-1/P1-2/P1-3):
  A. Standalone supplementary tables STALE (real omission, not gate staleness):
     - R20 P1-3 rewrote the INLINE S31 in docs/08 ("directionally protective"
       -> "numerically negative ..."), but code/332 (the inline->standalone
       extractor) was not re-run, so BOTH standalone S31 copies kept the old
       text and old source-slice SHA -> 485 D-zone sha mismatch + weak-IV flag.
     - Table S9 standalone (both copies) still carries the P1-2 old phrase
       "conditional F below 4 in all but one mode" (in its interpretive note),
       which is a second carrier of the same semantics R20 downgraded.

  B. Historical gate lock strings are pre-R20 phrasings (gate canon advance):
     - 459 B3: "conditional F below 4 in all but one mode"
     - 461 STAT_910[0]: "observed-versus-corrected difference p<0.05 for 9/10"
     - 463 STAT_LOCK[4],[6] + C4: the same two old strings
     These are legitimate R20 word/digit-neutral replacements (492 does NOT
     relax any assertion: old string is replaced by the new one in-place, and
     a negative self-test that the old string is gone is added alongside).

Fix order (generator-first, per user's standing rule):
  1. Re-run code/332 (inline -> docs/Supplementary) so S31 standalone is
     regenerated from the already-landed inline slice; re-run code/135 so
     docs/Supplementary -> Manuscript_Ready/Supplementary mirror is refreshed.
     This is done OUTSIDE this script (see run notes) to honour "generator
     first, then regenerate", but the script asserts the resulting bytes.
  2. Atomically sync the two S9 standalone copies (no live generator; the
     header's code/163_mvmr_height.py no longer exists in the repo).
  3. Advance the 4 gates' lock strings in place; add old-string negative tests.

Run:
    python code/492_r20_residual.py            # dry-run (default)
    APPLY=1 python code/492_r20_residual.py    # atomic write
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = os.environ.get("APPLY") == "1"

def P(rel): return os.path.join(ROOT, rel)
def read(rel):
    with open(P(rel), encoding="utf-8") as f: return f.read()
def write(rel, text):
    with open(P(rel), "w", encoding="utf-8", newline="") as f: f.write(text)

# ---------------------------------------------------------------------------
# Fix set.  Each entry: (rel, [(old, new, expected_count), ...])
# expected_count is checked before replacement (guards against drift/typos).
# ---------------------------------------------------------------------------
FIXES = [
    # --- A2. S9 standalone: both copies, legacy F2 phrase -> R20 phrase ----
    ("docs/Supplementary/Table_S9_mvmr_height.md", [
        ("conditional F below 4 in all but one mode",
         "conditional F below 4 in most of the modes", 1),
    ]),
    ("Manuscript_Ready/Supplementary/Table_S9_mvmr_height.md", [
        ("conditional F below 4 in all but one mode",
         "conditional F below 4 in most of the modes", 1),
    ]),
    # --- B. Gate lock-string advance (replace, not relax) ------------------
    ("code/459_m1m4_verify.py", [
        ('ck("conditional F below 4 in all but one mode" in body,\n'
         '       "B3 F2 conditional-F<4 non-informativity retained")',
         'ck("conditional F below 4 in most of the modes" in body,\n'
         '       "B3 F2 conditional-F<4 non-informativity retained")\n'
         '    ck("conditional F below 4 in all but one mode" not in body,\n'
         '       "B3-neg pre-R20 F2 phrase gone")', 1),
    ]),
    ("code/461_d1d3_verify.py", [
        ('STAT_910 = ["observed-versus-corrected difference p<0.05 for 9/10",',
         'STAT_910 = ["observed-versus-corrected difference 9/10, p<0.05 unstable",', 1),
    ]),
    ("code/463_x1x6_verify.py", [
        ('    "conditional F below 4 in all but one mode",',
         '    "conditional F below 4 in most of the modes",', 1),
        ('    "observed-versus-corrected difference p<0.05 for 9/10",',
         '    "observed-versus-corrected difference 9/10, p<0.05 unstable",', 1),
        ('    ck("observed-versus-corrected difference p<0.05 for 9/10" in src,',
         '    ck("observed-versus-corrected difference 9/10, p<0.05 unstable" in src,', 1),
    ]),
    # 485: lock strings follow the regenerated S31 standalone/inline text.
    # The new phrasing is "not credibly instrumented (see the deposited
    # conditional-F diagnostic)"; advance both the inline and standalone
    # assertions, and add a negative test that the old phrasing is gone.
    ("code/485_round18_verify.py", [
        ('ck("not credibly instrumented (see conditional-F diagnostic)" in s, "%s inline S31 weak-IV flag" % tag)',
         'ck("not credibly instrumented (see the deposited conditional-F diagnostic)" in s, "%s inline S31 weak-IV flag" % tag)\n'
         '        ck("directionally protective estimate" not in s, "%s inline S31 old protective gone" % tag)', 1),
        ('ck("not credibly instrumented (see conditional-F diagnostic)" in T[S31[0]], "S31 standalone weak-IV flag")',
         'ck("not credibly instrumented (see the deposited conditional-F diagnostic)" in T[S31[0]], "S31 standalone weak-IV flag")\n'
         '    ck("directionally protective estimate" not in T[S31[0]], "S31 standalone old protective gone")', 1),
    ]),
]

# Post-conditions checked after staging (all carriers, no partial writes).
POST = [
    # S9: old phrase gone from both standalone copies, new phrase present.
    ("docs/Supplementary/Table_S9_mvmr_height.md",
     "conditional F below 4 in all but one mode", False),
    ("Manuscript_Ready/Supplementary/Table_S9_mvmr_height.md",
     "conditional F below 4 in all but one mode", False),
    ("docs/Supplementary/Table_S9_mvmr_height.md",
     "conditional F below 4 in most of the modes", True),
    ("Manuscript_Ready/Supplementary/Table_S9_mvmr_height.md",
     "conditional F below 4 in most of the modes", True),
    # Gate scripts: old lock strings gone, new lock strings present.
    ("code/459_m1m4_verify.py",
     'ck("conditional F below 4 in all but one mode" in body', False),
    ("code/459_m1m4_verify.py",
     'ck("conditional F below 4 in most of the modes" in body', True),
    ("code/461_d1d3_verify.py",
     'STAT_910 = ["observed-versus-corrected difference p<0.05 for 9/10"', False),
    ("code/461_d1d3_verify.py",
     'STAT_910 = ["observed-versus-corrected difference 9/10, p<0.05 unstable"', True),
    ("code/463_x1x6_verify.py",
     '"conditional F below 4 in all but one mode"', False),
    ("code/463_x1x6_verify.py",
     '"observed-versus-corrected difference p<0.05 for 9/10"', False),
    ("code/485_round18_verify.py",
     'not credibly instrumented (see conditional-F diagnostic)" in s', False),
    ("code/485_round18_verify.py",
     'not credibly instrumented (see the deposited conditional-F diagnostic)" in s', True),
]


def main():
    staged = {}
    errors = []
    for rel, edits in FIXES:
        cur = read(rel)
        out = cur
        for old, new, n in edits:
            c = out.count(old)
            if c != n:
                errors.append("%s: expected %d of %r, found %d" % (rel, n, old[:60], c))
                continue
            out = out.replace(old, new)
        staged[rel] = out

    # Pre-flight: S31 standalone must ALREADY be regenerated by code/332+135.
    # Verify the two S31 copies are byte-identical and carry the new text/SHA.
    s31a = read("docs/Supplementary/Table_S31_mvmr_oa_fracture.md")
    s31b = read("Manuscript_Ready/Supplementary/Table_S31_mvmr_oa_fracture.md")
    if s31a != s31b:
        errors.append("S31 standalone copies differ; re-run code/332 then code/135 first")
    if "directionally protective estimate" in s31a:
        errors.append("S31 standalone still carries pre-R20 'directionally protective'")
    if "numerically negative estimate" not in s31a:
        errors.append("S31 standalone missing R20 'numerically negative' text")
    if "Source slice sha256: 3961d514338a6926954cda573b0560d40e03b431927c1e3cf9e8843795a54f49" not in s31a:
        errors.append("S31 standalone source-slice SHA not advanced to 3961d514...")

    if errors:
        print("PRE-FLIGHT ERRORS:")
        for e in errors: print("  -", e)
        return 1

    # Post-conditions on staged content.
    for rel, token, want in POST:
        text = staged.get(rel, read(rel))
        got = token in text
        if got != want:
            print("POST-CONDITION FAIL: %s contains %r = %s (want %s)" %
                  (rel, token[:60], got, want))
            return 1

    if not APPLY:
        print("dry-run: %d files staged; all pre/post assertions OK" % len(staged))
        for rel in staged: print("  ", rel)
        print("set APPLY=1 to write")
        return 0

    for rel, text in staged.items():
        write(rel, text)
    print("APPLY: wrote %d files" % len(staged))
    for rel in staged: print("  ", rel)
    return 0


if __name__ == "__main__":
    sys.exit(main())
