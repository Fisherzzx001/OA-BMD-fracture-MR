#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""515 · R25 gate advance (canon r26 + stale-literal redirection).

No gate assertion is relaxed: every changed literal is redirected to the R25
scientific wording, and the byte-lock chain gains a stricter, not looser,
canonical layer.  Run after code/514 has landed.
"""
import os, sys, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "--apply" in sys.argv


def P(rel):
    return os.path.join(ROOT, rel)


def read(rel):
    with open(P(rel), encoding="utf-8") as f:
        return f.read()


def stage():
    return {}


STAGED = stage()
OPS = []


def op(label, rel, old, new, n=1):
    OPS.append((label, rel, old, new, n))


# ---------------------------------------------------------------- canon r26
spec = importlib.util.spec_from_file_location("m514", P("code/514_r25_text_remediation.py"))
m514 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m514)

CANON_PAIRS = []
for label, rel, old, new, _n in m514.OPS:
    if not label.startswith("C"):       # counted-zone ops only
        continue
    if (old, new) in CANON_PAIRS:
        continue
    CANON_PAIRS.append((old, new))

lines = [
    "# -*- coding: utf-8 -*-",
    '"""R25 canonical substitutions (derived from code/514_r25_text_remediation.py).',
    "",
    "Applied AFTER canon_r25 by the byte-lock gates (465/467/469) so that the",
    "R25 counted-zone prose corrections are recognised as authorised changes.",
    'Only exact strings emitted by code/514 are covered; any other drift still fails.',
    '"""',
    "",
    "R26_ABSTRACT_BODY_CANON = [",
]
for old, new in CANON_PAIRS:
    lines.append("    (%r, %r)," % (old, new))
lines += [
    "]",
    "",
    "",
    "def canon_r26(text):",
    '    """Apply the R25 substitutions; a no-op once they have landed."""',
    "    for old, new in R26_ABSTRACT_BODY_CANON:",
    "        if old in text:",
    "            text = text.replace(old, new)",
    "    return text",
    "",
]
CANON_SRC = "\n".join(lines)


def wrap_outer(line, target="canon_r25", wrapper="canon_r26"):
    """wrap the FIRST complete <target>(...) call with <wrapper>(...)."""
    start = line.find(target + "(")
    if start < 0:
        raise AssertionError("target call not found: " + line[:80])
    i = start + len(target) + 1
    depth = 1
    j = i
    while depth:
        ch = line[j]
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        j += 1
    close = j - 1
    return line[:start] + wrapper + "(" + line[start:close + 1] + ")" + line[close + 1:]


for gate in ("465_p0p1p2_verify.py", "467_y1y4_verify.py", "469_z1z2_invariant_verify.py"):
    rel = "code/" + gate
    txt = read(rel)
    if "from r26_canon import canon_r26" not in txt:
        old = "from r25_canon import canon_r25"
        assert txt.count(old) == 1, (rel, txt.count(old))
        txt = txt.replace(old, old + "\nfrom r26_canon import canon_r26")
    wrapped = 0
    out = []
    for line in txt.splitlines(keepends=True):
        if "canon_r25(canon_r24(" in line and "zones(" in line or "canon_pre = canon_r25(" in line:
            line = wrap_outer(line)
            wrapped += 1
        out.append(line)
    assert wrapped == 1, (rel, wrapped)
    op("canon-r26 chain " + gate, rel, None, "".join(out), 1)

# ------------------------------------------------ stale literal redirection
op("488 abstract family-wise", "code/488_r19_verify.py",
   '"under random effects 7/10 nominal, 5/10 family-wise confirmed." in t',
   '"under random effects 7/10 nominal, 5/10 family-wise (extension-only)." in t')
op("488 S11 verdict", "code/488_r19_verify.py",
   '"Unresolved: the F1 criterion is non-discriminating (R22)." in s11',
   '"Unresolved: the F1 criterion is non-discriminating." in s11')
op("491 cover family-wise", "code/491_r20_verify.py",
   '"7/10 nominal under random effects" in t and "5/10 family-wise confirmed" in t',
   '"7/10 nominal under random effects" in t and "5/10 family-wise (extension-only)" in t')
op("459 GOOD height wording", "code/459_m1m4_verify.py",
   '"67–91% survives height conditioning; BMI leaves it positive (collider-prone bound).",',
   '"67–91% height-independent by estimate; BMI leaves it positive (collider-prone bound).",')
op("463 S11 verdict", "code/463_x1x6_verify.py",
   '"Unresolved: the F1 criterion is non-discriminating (R22)." in s11',
   '"Unresolved: the F1 criterion is non-discriminating." in s11')
op("463 figure verdict", "code/463_x1x6_verify.py",
   '"Verdict: reported per test, not as an aggregate (R22)" in fig',
   '"Verdict: reported per test, not as an aggregate" in fig')
op("182 three assumptions", "code/182_final_qc.py",
   '"Valid instruments must satisfy three assumptions",',
   '"Valid instruments must satisfy 3 assumptions",')


def main():
    # staged: canon module + gate edits
    staged = {"code/r26_canon.py": CANON_SRC}
    for label, rel, old, new, expect in OPS:
        if rel not in staged:
            staged[rel] = read(rel)
        if old is None:                 # whole-file rewrite (canon chain)
            staged[rel] = new
            print("  [EDIT] " + label)
            continue
        s = staged[rel]
        c = s.count(old)
        if c == 0:
            if new in s:
                print("  [SKIP] " + label)
                continue
            raise AssertionError("%s: OLD absent and NEW absent in %s" % (label, rel))
        if c != expect:
            raise AssertionError("%s: expected %d, found %d" % (label, expect, c))
        staged[rel] = s.replace(old, new, expect)
        print("  [EDIT] " + label)

    # post-conditions: every gate chain exactly one r26 layer, outermost
    for gate in ("465_p0p1p2_verify.py", "467_y1y4_verify.py", "469_z1z2_invariant_verify.py"):
        s = staged["code/" + gate]
        assert s.count("canon_r26(") == 1, (gate, s.count("canon_r26("))
        assert "canon_r26(canon_r25(canon_r24(" in s, gate
        compile(s, gate, "exec")
    compile(CANON_SRC, "r26_canon.py", "exec")
    ns = {}
    exec(compile(CANON_SRC, "r26_canon.py", "exec"), ns)
    canon_r26 = ns["canon_r26"]
    n = len(ns["R26_ABSTRACT_BODY_CANON"])
    assert n >= 11, n
    assert canon_r26("unrelated text") == "unrelated text"
    print("[POST] canon pairs=%d, chain depth verified in 3 gates" % n)

    if not APPLY:
        print("[DRY-RUN OK] gate advance staged; no files written.")
        return
    import tempfile
    for rel, text in staged.items():
        dst = P(rel)
        fd, tmp = tempfile.mkstemp(prefix=".r25gate-", dir=os.path.dirname(dst))
        os.close(fd)
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        os.replace(tmp, dst)
        print("[LANDED] " + rel)
    print("[APPLY OK]")


if __name__ == "__main__":
    main()
