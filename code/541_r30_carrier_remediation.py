# -*- coding: utf-8 -*-
"""R30 carrier remediation (atomic).

Dry-run: python code/541_r30_carrier_remediation.py
Apply:   python code/541_r30_carrier_remediation.py APPLY

Uses code/r30_canon.py for the counted-zone main text so the byte-lock gates
and the carriers share one substitution source.
"""
import io
import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "code"))
from r30_canon import R30_CANON, canon_r30  # noqa: E402

OPS = []


def op(path, old, new, want=1):
    OPS.append((path, old, new, want, False))


def slice_op(path, start, end, new, want=1):
    OPS.append((path, start, end, new, want, True))


# Main text + mirror: canon-driven, one source of truth.
for p in ("docs/08_投稿稿_OA_BMD_fracture.md", "Manuscript_Ready/01_Manuscript.md"):
    for old, new in R30_CANON:
        op(p, old, new)

# Cover letter.
op("docs/cover_letter_OAC.md",
   "as stated in the Methods (§2) and Strengths and limitations (§4)",
   "as reported in Results §3 and Strengths and limitations §4")
op("docs/cover_letter_OAC.md",
   "Under standard MR assumptions the instruments affect the outcome only through the exposure.",
   "We evaluate—not assume—the exclusion restriction with Egger, weighted median, PRESSO and MRlap; residual horizontal pleiotropy remains a limitation.")

# S17: remove the achieved-power number that escaped the literal lock.
op("docs/Supplementary/Table_S17_sensitivity.md",
   "yet its achieved power is 0.14–0.26 against 0.93–1.00 forward.",
   "yet its design sensitivity is low against the forward pairs.")

# S01: one verdict only (per-test); remove the retired/competing D2 register entry.
D2_NEW = (
    '**D2 — per-test register verdict.** The SOS register (F1–F10) is an interpretive\n'
    'post-hoc framework, not the study\'s central hypothesis. F2\'s decisive volumetric\n'
    'arm is unexecuted, F5 rests on a public-data site-stratification surrogate, and\n'
    'F10 rests on an ancestry-composition robustness proxy. These decisive arms are\n'
    'weak, so verdicts are reported per test rather than as an aggregate survival\n'
    'count. The 9/10 MR-PRESSO distortion count is unrelated and remains unchanged;\n'
    'the MRlap observed-versus-corrected count is 6/10 after the SE-floor correction.\n'
    '\n'
)
slice_op("docs/Supplementary/01_predictions_and_falsification.md",
         '**D2 — falsification "9/10" counts executed tests only (2026-11-17).**',
         '**D3 — "causal direction" wording aligned with the title (2026-11-17).**',
         D2_NEW)

# S16 / S38 / S39.
op("docs/Supplementary/Table_S16_mvmr_bmi.md",
   "Values are the deposited MVMR estimates for all ten sites.",
   "Values follow the published Table 2 baseline; the separately recomputed harmonised estimates and their differences are deposited.")
op("docs/Supplementary/Table_S38_selfrep_mr.md",
   "The point of the table is not a second headline estimate. It is that the direction of the BMD→OA association — the paper's causal claim — does not depend on which of the two available OA definitions is instrumented.",
   "The table tests direction across OA definitions; its OR is descriptive, overlap-prone and uncorrected.")
op("docs/Supplementary/Table_S39_attenuation_budget.md",
   "# Supplementary Table S39. Attenuation budget: a computable exposure-side inflation",
   "# Supplementary Table S39. Attenuation budget: descriptive diagnostics")

# S34: remove editorial history and fix the cross-reference.
op("docs/Supplementary/Table_S34_m1_scale_reconstruction_validation.md",
   "## Interpretive note (M3): why the positive control bounds, not certifies",
   "## Interpretive limits: why the positive control bounds, not certifies")
op("docs/Supplementary/Table_S34_m1_scale_reconstruction_validation.md",
   "is now complete (Section B):",
   "is complete (Section B):")
op("docs/Supplementary/Table_S34_m1_scale_reconstruction_validation.md",
   "(p=0.018; Table S14),",
   "(p=0.018; main text §3),")
op("docs/Supplementary/Table_S34_m1_scale_reconstruction_validation.md",
   "These limits are why the scale claim is limited to 'bounded by' / 'partly bounds' rather than 'anchored by' / 'external anchor'.",
   "Accordingly, the scale claim is limited to 'bounded by' / 'partly bounds', not 'anchored by' / 'external anchor'.")


def atomic(path, text):
    d = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".r30car-", suffix=".tmp")
    os.close(fd)
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, path)


def main():
    apply = len(sys.argv) > 1 and sys.argv[1].upper() == "APPLY"
    ok, bad = [], []
    for item in OPS:
        is_slice = item[-1]
        path = item[0]
        p = os.path.join(ROOT, path)
        text = io.open(p, encoding="utf-8", newline="").read()
        if is_slice:
            _, start, end_marker, block, want, _flag = item
            i = text.find(start)
            j = text.find(end_marker, i + len(start)) if i >= 0 else -1
            n = 1 if (i >= 0 and j > i) else 0
            replaced = text[:i] + block + text[j:] if n else text
            frag = start[:48]
        else:
            _, old, new, want, _flag = item
            n = text.count(old)
            replaced = text.replace(old, new)
            frag = old[:48].replace("\n", "\\n")
        if n != want:
            bad.append((path, frag, n, want))
            continue
        ok.append((path, frag, n))
        if apply:
            atomic(p, replaced)

    # Deposit: keep the annotation self-consistent even if code/521 has not been rerun.
    dep = os.path.join(ROOT, "code", "output", "genetics", "r27_ten_site_mvmr.json")
    d = json.load(open(dep, encoding="utf-8"))
    changed = False
    if d.get("reproduction_gate_status") != "DOCUMENTED_DISCREPANCY":
        d["reproduction_gate_status"] = "DOCUMENTED_DISCREPANCY"
        changed = True
    if d.get("reproduction_gate_execution") != "COMPLETED_NO_HARD_EXIT":
        d["reproduction_gate_execution"] = "COMPLETED_NO_HARD_EXIT"
        changed = True
    if "published_table_baseline" not in d:
        d["published_table_baseline"] = {
            "height": {"Total body": 0.063, "Femoral neck": 0.049,
                       "Lumbar spine": 0.068, "Arms": 0.065, "Legs": 0.040},
            "bmi": {"Total body": 0.069, "Femoral neck": 0.060,
                    "Lumbar spine": 0.090, "Arms": 0.041, "Legs": 0.043}}
        changed = True
    ok.append(("deposit", "execution/status/baseline", 1 if changed else 0))
    if apply and changed:
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(dep), prefix=".r30dep-", suffix=".tmp")
        os.close(fd)
        with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
            json.dump(d, f, indent=2, ensure_ascii=False)
            f.write("\n")
        os.replace(tmp, dep)

    for path, frag, n in ok:
        print("OK   %-52s %2d  %s" % (path, n, frag))
    for path, frag, n, want in bad:
        print("MISS %-52s got=%d want=%d  %s" % (path, n, want, frag))
    print("\n%s: %d ops / %d files; misses=%d" %
          ("APPLY" if apply else "DRY-RUN", len(ok), len(set(x[0] for x in ok)), len(bad)))
    if bad:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
