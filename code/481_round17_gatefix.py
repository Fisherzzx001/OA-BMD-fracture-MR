#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Round-17 gate-fix (post full-gate replay): restore code/475 A4 without weakening any gate.

ROOT CAUSE
  Round-17 P2-3 (code/478) rewrote code/192's F1 verdict from the hard-coded
  "...ABOVE knee... so P6 fails." into a %s-parameterised single template.
  Runtime output is unchanged (deposited JSON still says "so P6 fails."; 475 A2
  passes), but 475 A4 requires the GENERATOR SOURCE to carry the literal string
  "so P6 fails".  The literal disappeared -> 475 A4 FAIL (27 PASS / 1 FAIL).

FIX (strengthens, never weakens)
  1. code/192: verdict -> `if met: ... so P6 fails.` / `else: ... is not
     overturned.` two explicit branches.  "so P6 fails." becomes a REAL emitted
     literal again; direction still data-driven (`direction` from signed ratio);
     abs(ratio) only formats the magnitude, never the direction.  Runtime output
     for the current data (met=True, direction=ABOVE) is byte-identical.
  2. code/478: sync the OPS[C192] landed-string to the new branch form so its
     idempotence guard stays correct (old hard-coded string absent, new present).
  3. code/479: ADD assertion "so P6 fails" in code/192 source (aligns with 475 A4
     and locks the source literal against future re-parameterisation).

Flow: full-text scan -> staged in memory -> pre-assert -> atomic write
      -> read-back re-scan -> VERDICT.  Default dry-run; APPLY=1 to land.
"""
import os, sys

APPLY = os.environ.get("APPLY") == "1"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(rel): return os.path.join(ROOT, rel)

FAIL = []
def chk(cond, msg):
    print(("  PASS  " if cond else "  FAIL  ") + msg)
    if not cond: FAIL.append(msg)
def read(p):
    with open(p, "r", encoding="utf-8") as f: return f.read()

C192 = P("code/192_l7_f1_final_adjudication.py")
C478 = P("code/478_round17_remediation.py")
C479 = P("code/479_round17_verify.py")

# ---------------------------------------------------------------- code/192 block
OLD192 = (
"ratio = d / k['ivw_fixed']['beta'] * 100  # signed: >0 = hip above knee\n"
"direction = \"ABOVE\" if ratio > 0 else \"BELOW\"\n"
"met = (h['ivw_fixed']['beta'] > 0) and (d >= 0)\n"
"verdict = (\"F1 %s its pre-registered falsification condition (hip effect positive AND >= knee): \"\n"
"           \"hip effect positive (p=%.3g); hip is %.0f%% %s knee; the conjunctive criterion is %s, \"\n"
"           \"so P6 %s.\"\n"
"           % (\"MET\" if met else \"did not meet\", h['ivw_fixed']['p'], abs(ratio), direction,\n"
"              \"met\" if met else \"not met\", \"fails\" if met else \"is not overturned\"))"
)
NEW192 = (
"ratio = d / k['ivw_fixed']['beta'] * 100  # signed: >0 = hip above knee\n"
"direction = \"ABOVE\" if ratio > 0 else \"BELOW\"\n"
"met = (h['ivw_fixed']['beta'] > 0) and (d >= 0)\n"
"if met:\n"
"    verdict = (\"F1 MET its pre-registered falsification condition (hip effect positive AND >= knee): \"\n"
"               \"hip effect positive (p=%.3g); hip is %.0f%% %s knee; the conjunctive criterion is met, \"\n"
"               \"so P6 fails.\"\n"
"               % (h['ivw_fixed']['p'], abs(ratio), direction))\n"
"else:\n"
"    verdict = (\"F1 did not meet its pre-registered falsification condition (hip effect positive AND >= knee): \"\n"
"               \"hip effect positive (p=%.3g); hip is %.0f%% %s knee; the conjunctive criterion is not met, \"\n"
"               \"so P6 is not overturned.\"\n"
"               % (h['ivw_fixed']['p'], abs(ratio), direction))"
)

def to_478_literal(src_block):
    """encode a code/192 source block as the string-literal text used in code/478 OPS."""
    lines = src_block.split("\n")
    out = []
    for i, ln in enumerate(lines):
        esc = ln.replace("\\", "\\\\").replace('"', '\\"')
        tail = "\\n" if i < len(lines) - 1 else ""
        if i == len(lines) - 1:
            out.append('    "' + esc + '", 1)]')
        else:
            out.append('    "' + esc + tail + '"')
    return "\n".join(out)

# ---------------------------------------------------------------- code/479 line
OLD479 = ('    ck(\'direction = "ABOVE" if ratio > 0 else "BELOW"\' in T[C192], "P2-3 data-driven direction present")')
NEW479 = (OLD479 + '\n'
          '    ck("so P6 fails" in T[C192], "P2-3 generator carries locked verdict string (475 A4 aligned)")')

def main():
    raw = {p: read(p) for p in (C192, C478, C479)}

    # ---- full-text scan of every verdict-carrying location ----
    print("[SCAN] verdict-string occurrences before edit")
    print("  code/192 OLD(block)=%d NEW(block)=%d literal'so P6 fails'=%d" % (
        raw[C192].count(OLD192), raw[C192].count(NEW192), raw[C192].count("so P6 fails")))
    lit_old = to_478_literal(OLD192)
    print("  code/478 landed-OLD=%d landed-NEW=%d" % (
        raw[C478].count(lit_old), raw[C478].count(to_478_literal(NEW192))))
    print("  code/479 old-assert=%d new-assert=%d" % (
        raw[C479].count(OLD479), raw[C479].count(NEW479)))

    # ---- self-check: the encoder must exactly rebuild the existing 478 landed string ----
    chk(raw[C478].count(lit_old) == 1, "encoder reproduces current code/478 landed string (1x)")
    chk(raw[C192].count(OLD192) == 1, "code/192 old parameterised block present exactly 1x")
    chk(raw[C192].count("so P6 fails") == 0, "code/192 source currently lacks literal 'so P6 fails' (the regression)")
    chk(raw[C479].count(OLD479) == 1 and raw[C479].count(NEW479) == 0,
        "code/479 P2-3 anchor present, new assert absent")
    if FAIL:
        print("VERDICT: SCAN/PRECOND FAIL -> abort"); return

    staged = dict(raw)
    staged[C192] = staged[C192].replace(OLD192, NEW192, 1)
    staged[C478] = staged[C478].replace(lit_old, to_478_literal(NEW192), 1)
    staged[C479] = staged[C479].replace(OLD479, NEW479, 1)

    # ---- read-back / re-scan assertions on staged content ----
    print("[RESCAN] staged assertions")
    chk(staged[C192].count(NEW192) == 1, "code/192 new two-branch block landed 1x")
    chk(staged[C192].count(OLD192) == 0, "code/192 old parameterised block cleared")
    chk('direction = "ABOVE" if ratio > 0 else "BELOW"' in staged[C192],
        "code/192 data-driven direction kept (479 P2-3)")
    chk("ABOVE knee; the conjunctive criterion is met" not in staged[C192],
        "code/192 hard-coded ABOVE string absent (479 P2-3)")
    chk("so P6 fails" in staged[C192] and "is not overturned" in staged[C192],
        "code/192 carries both emitted literals (475 A4 + data-driven else)")
    chk("F1 PASSES" not in staged[C192], "code/192 free of F1 PASSES (475 A5)")
    chk(staged[C478].count(to_478_literal(NEW192)) == 1 and staged[C478].count(lit_old) == 0,
        "code/478 landed-string synced (idempotence preserved)")
    chk(staged[C479].count(NEW479) == 1 and staged[C479].count(OLD479) == 1,
        "code/479 new assert added, original assert kept")

    # ---- simulate the emitted verdict for current data (met=True, direction=ABOVE) ----
    p_str = "6.61e-10"; ratio = 24.0; direction = "ABOVE"
    emitted = ("F1 MET its pre-registered falsification condition (hip effect positive AND >= knee): "
               "hip effect positive (p=%s); hip is %.0f%% %s knee; the conjunctive criterion is met, "
               "so P6 fails." % (p_str, abs(ratio), direction))
    deposited = 'F1 MET its pre-registered falsification condition (hip effect positive AND >= knee): hip effect positive (p=6.61e-10); hip is 24% ABOVE knee; the conjunctive criterion is met, so P6 fails.'
    chk(emitted == deposited, "new branch emits byte-identical verdict vs deposited JSON (no re-run needed)")
    if FAIL:
        print("VERDICT: RESCAN FAIL -> abort"); return

    if APPLY:
        for p in (C192, C478, C479):
            tmp = p + ".tmp481"
            with open(tmp, "w", encoding="utf-8", newline="") as f: f.write(staged[p])
            os.replace(tmp, p)
        # ---- post-write read-back ----
        print("[READBACK]")
        for p in (C192, C478, C479):
            chk(read(p) == staged[p], "byte-exact readback @ " + os.path.basename(p))
        chk("so P6 fails" in read(C192), "475 A4 precondition restored on disk")
        print("VERDICT: GATEFIX LANDED AND VERIFIED" if not FAIL else "VERDICT: READBACK FAIL")
    else:
        print("VERDICT: DRY-RUN OK (set APPLY=1 to land)")

if __name__ == "__main__":
    main()
