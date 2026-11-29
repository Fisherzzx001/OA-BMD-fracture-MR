# -*- coding: utf-8 -*-
"""R30 gate/canon wiring.

Dry-run: python code/542_r30_gatefix.py
Apply:   python code/542_r30_gatefix.py APPLY
"""
import io
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OPS = []


def op(path, old, new, want=1):
    OPS.append((path, old, new, want))


def chain_op(path, marker, lead):
    OPS.append((path, marker, lead, 1, "chain"))


# canon module import + outermost wiring.
for p in ("code/465_p0p1p2_verify.py", "code/467_y1y4_verify.py",
          "code/469_z1z2_invariant_verify.py"):
    op(p,
       "from r29_canon import canon_r29\n",
       "from r29_canon import canon_r29\nfrom r30_canon import canon_r30\n")

chain_op("code/465_p0p1p2_verify.py",
         "    pa, pb = zones(canon_r26(", "zones(")
chain_op("code/467_y1y4_verify.py",
         "    pa, pb = body_zones(canon_r26(", "body_zones(")
op("code/469_z1z2_invariant_verify.py",
   "        canon_pre = canon_r29(canon_r28(canon_r27(canon_pre)))",
   "        canon_pre = canon_r30(canon_r29(canon_r28(canon_r27(canon_pre))))")

# R29 verifier must follow the new executable reproduction contract.
op("code/r29_delivery_consistency_verify.py",
   'ck("raise SystemExit(\\"REPRODUCTION GATE FAILED" in src521, "reproduction gate now hard-fails")',
   'ck("COMPLETED_NO_HARD_EXIT" in src521 and "DOCUMENTED_DISCREPANCY" in src521,\n'
   '   "reproduction gate executable and annotated")')

# R29 positive lock on the M3 heading is retired by R30 P2-2.
op("code/459_m1m4_verify.py",
   '"Interpretive note (M3)"',
   '"Interpretive limits"')


def atomic(path, text):
    d = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".r30gate-", suffix=".tmp")
    os.close(fd)
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, path)


def main():
    apply = len(sys.argv) > 1 and sys.argv[1].upper() == "APPLY"
    ok, bad = [], []
    for item in OPS:
        path = item[0]
        p = os.path.join(ROOT, path)
        text = io.open(p, encoding="utf-8", newline="").read()
        if len(item) == 5 and item[4] == "chain":
            _, marker, lead, want, _kind = item
            lines = text.splitlines(keepends=True)
            hits = [i for i, ln in enumerate(lines) if marker in ln]
            if len(hits) != want:
                bad.append((path, marker, len(hits), want))
                continue
            i = hits[0]
            ln = lines[i]
            if lead not in ln:
                bad.append((path, lead, 0, 1))
                continue
            ln = ln.replace(lead, lead + "canon_r30(", 1)
            eol = "\n" if ln.endswith("\n") else ""
            ln = ln.rstrip("\n").rstrip() + ")" + eol
            lines[i] = ln
            replaced = "".join(lines)
            frag = marker
        else:
            _, old, new, want = item
            n = text.count(old)
            if n != want:
                bad.append((path, old[:48].replace("\n", "\\n"), n, want))
                continue
            replaced = text.replace(old, new)
            frag = old[:48].replace("\n", "\\n")
        ok.append((path, frag))
        if apply:
            atomic(p, replaced)

    for path, frag in ok:
        print("OK   %-46s %s" % (path, frag[:60]))
    for path, frag, n, want in bad:
        print("MISS %-46s got=%d want=%d %s" % (path, n, want, frag))
    print("\n%s: %d ops; misses=%d" % ("APPLY" if apply else "DRY-RUN", len(ok), len(bad)))
    if bad:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
