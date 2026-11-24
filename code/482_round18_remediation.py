# -*- coding: utf-8 -*-
"""
Round-18 remediation (docs/161): atomic, idempotent, full-text-scan first.

Order: P1-D (S11 index) -> P1-B (abstract facts) -> P1-C (cover) ->
       P1-A (S31 causal overreach) -> P1-E (reproducibility claim).

Default: DRY-RUN. APPLY=1 writes atomically + rebuilds derived artifacts.

Hard invariants:
  * numeric multiset of docs/08 (n=3776) unchanged (arabic tokens, S/F/1000G stripped)
  * abstract word zone net <= 0 vs HEAD; body word zone net <= 0 vs HEAD
  * md == byte mirror; every supplementary dual pair identical
  * all OLD strings zero-residue after APPLY (git-history newest-first for negative self-test)
"""
import os, sys, re, io, json, hashlib, subprocess
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(rel): return os.path.join(ROOT, rel)
APPLY = os.environ.get("APPLY") == "1"

MD       = P("docs/08_投稿稿_OA_BMD_fracture.md")
MIRROR   = P("Manuscript_Ready/01_Manuscript.md")
S11      = P("docs/Supplementary/01_predictions_and_falsification.md")
S11M     = P("Manuscript_Ready/Supplementary/01_predictions_and_falsification.md")
S31      = P("docs/Supplementary/Table_S31_mvmr_oa_fracture.md")
S31M     = P("Manuscript_Ready/Supplementary/Table_S31_mvmr_oa_fracture.md")
COVER    = P("docs/cover_letter_OAC.md")
COVERM   = P("Manuscript_Ready/02_Cover_letter.md")

PASS = FAIL = 0
def ck(cond, label, extra=""):
    global PASS, FAIL
    if cond: PASS += 1; print("  PASS ", label)
    else: FAIL += 1; print("  FAIL ", label, " ", extra)

def read(p): return io.open(p, encoding="utf-8").read()
def write(p, s):
    tmp = p + ".tmp482"
    io.open(tmp, "w", encoding="utf-8", newline="").write(s)
    os.replace(tmp, p)

def nums(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    return Counter(re.findall(r"\d+\.?\d*", s))

def words(s): return len([x for x in s.split() if any(ch.isalnum() for ch in x)])

def zones(t):
    ci = t.find("**Conclusions.**")
    tail = t[ci:]
    em = re.search(r"\n---", tail)
    ae = ci + (em.start() if em else len(tail))
    leg = t.find("## Figure legends")
    body = "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
    return t[t.find("**Objective.**"):ae], body

def apply_ops(text, ops, label):
    """Each op = (name, old, new, expected_count). Idempotent: if old absent and new present at expected, skip."""
    for name, old, new, exp in ops:
        c = text.count(old)
        if c == exp:
            text = text.replace(old, new)
        elif c == 0 and text.count(new) == exp:
            pass  # already landed
        else:
            ck(False, "%s/%s exact-count" % (label, name), "old=%d new=%d exp=%d" % (c, text.count(new), exp))
    return text

# ---------------- replacement definitions ----------------

# P1-D: S11 index +1 (placeholder two-phase to avoid chain S26->S27->S28)
D_OPS = [
    ("D-L5",  "Tables S24–S27", "Tables S25–S29", 1),
    ("D-L20", "(difference z=0.94, p=0.35; Table S26)", "(difference z=0.94, p=0.35; Table S27)", 1),
    ("D-L26", "Full table: **Table S26**", "Full table: **Table S27**", 1),
    ("D-L27", "Full table: **Table S27**", "Full table: **Table S28**", 1),
    ("D-L28", "executed (Table S24)", "executed (Table S25)", 1),
    ("D-L29", "executed (Table S25)", "executed (Table S26)", 1),
    ("D-L30", "surrogate (Table S28)", "surrogate (Table S29)", 1),
    ("D-L37", "colocalisation, Table S28)", "colocalisation, Table S29)", 1),
]

# P1-B: abstract facts (numeric + word conserving)
B_OPS = [
    ("B1", "MR ran in eight phenotypes with clumped instruments (five of ten BMD sites, both OA definitions, any-fracture), using BMD→fracture as the positive control.",
           "MR ran in seven phenotypes with clumped instruments (five of ten BMD sites, knee OA, any-fracture), using BMD→fracture as the positive control.", 1),
    ("B2", "conditioning separately on BMI left it positive and significant at all five sites (−3.7% to 46.0% attenuation)",
           "BMI conditioning left it positive and fixed-effect-significant at all five sites (−3.7% to 46.0% attenuation)", 1),
]

# P1-A1: body L97 (numeric + word conserving)
A1_OPS = [
    ("A1", "confirming BMD is not a confounder and the positive r_g non-causal; Egger-MVMR showed no horizontal pleiotropy (p=0.20).",
           "without establishing non-confounding or a non-causal r_g; Egger-MVMR detected no directional pleiotropy (p=0.20).", 1),
]

# P1-A2: Table S31 inline + standalone (numeric conserving; outside word zones)
A2_OLD = "confirming BMD is not a confounder of the null; Egger-MVMR intercept p=0.20 (no horizontal pleiotropy). BMD retains a protective effect (θ_BMD|OA β=−0.223, 95% CI −0.394 to −0.051; OR 0.80 per SD higher BMD), matching the univariate positive control."
A2_NEW = "not establishing BMD as a non-confounder of the null; Egger-MVMR intercept p=0.20 (no directional pleiotropy). BMD shows a directionally protective estimate (θ_BMD|OA β=−0.223, 95% CI −0.394 to −0.051; OR 0.80 per SD higher BMD) that is direction-consistent with, but not magnitude-matched to, the univariate positive control and is not credibly instrumented (see conditional-F diagnostic)."

# P1-C: cover (no numeric/word gate on cover, but dual + docx rebuild)
C_OPS = [
    ("C2", "the first MR to demonstrate opposing endpoint consequences — fracture-protective and knee-OA-raising — for a single BMD-raising genetic set-point.",
           "the first MR to report opposing endpoint consequences — fracture-protective and knee-OA-raising — for one instrumented BMD profile, without establishing a single shared set-point.", 1),
    ("C1a", "this study was preregistered; the protocol is archived in the same Zenodo deposit",
            "the authors deposited a retrospective preregistration-style protocol after the analyses were completed; it is archived in the same Zenodo deposit", 1),
    ("C1b", "F6–F9, executed with decision rules fixed before execution; F1–F3, F5 and F10 prospective in the register; F1, F5 and F10 since executed within the framework as disclosed in the manuscript",
            "F6–F9, with decision rules fixed within a retrospectively declared framework; F1–F3, F5 and F10 registered as extensions; F1 was executed and met its falsification rule, F5 was executed only as a public-data surrogate, and F10 was executed only as an ancestry-composition robustness proxy, as disclosed in the manuscript", 1),
]

# P1-E: data availability reproducibility claim (outside word zones; numeric-conserving)
E_OPS = [
    ("E1", "required to reproduce every table and figure (including the MRlap sample-overlap correction); bulk intermediate files that are regenerated deterministically from the source summary statistics by the deposited scripts (for example PLINK clumping inputs and harmonised files) are not archived",
           "required to reproduce the tabulated results; some analyses additionally depend on environment-specific cache paths and intermediate files that are not archived or regenerated by any deposited script, and these are documented but not independently reproducible from the deposit alone; other bulk intermediate files that are regenerated deterministically from the source summary statistics by the deposited scripts (for example PLINK clumping inputs and harmonised files) are not archived", 1),
]


def apply_placeholder(text, ops, label):
    """Two-phase: replace all OLD with unique tokens, then tokens with NEW. Avoids chain collisions."""
    staged = text
    for i, (name, old, new, exp) in enumerate(ops):
        c = staged.count(old)
        if c == exp:
            staged = staged.replace(old, "@@R18_%s_%d@@" % (label, i))
        elif c == 0 and staged.count(new) == exp:
            pass
        else:
            ck(False, "%s/%s exact-count" % (label, name), "old=%d new=%d exp=%d" % (c, staged.count(new), exp))
    for i, (name, old, new, exp) in enumerate(ops):
        staged = staged.replace("@@R18_%s_%d@@" % (label, i), new)
    return staged


def main():
    print("=" * 78)
    print("code/482 — ROUND-18 REMEDIATION  [%s]" % ("APPLY" if APPLY else "DRY-RUN"))
    print("=" * 78)

    head_md = subprocess.check_output(["git", "show", "HEAD:docs/08_投稿稿_OA_BMD_fracture.md"],
                                      cwd=ROOT).decode("utf-8")
    raw_md = read(MD)
    ck(raw_md == read(MIRROR), "baseline md == mirror")

    # ---- full-text single scan: gather all OLD residue counts up front ----
    print("\n[SCAN] OLD-string distribution across carriers")
    all_old = []
    for grp in (D_OPS, B_OPS, A1_OPS, C_OPS, E_OPS):
        all_old += [op[1] for op in grp]
    all_old.append(A2_OLD)
    for s in all_old:
        hits = []
        for p in (MD, MIRROR, S11, S11M, S31, S31M, COVER, COVERM):
            c = read(p).count(s)
            if c: hits.append("%s:%d" % (os.path.basename(p), c))
        print("   ", repr(s[:42]), "->", ",".join(hits) if hits else "none")

    # ---- stage all carriers in memory ----
    st = {}

    # P1-D: S11 dual (placeholder two-phase)
    for p in (S11, S11M):
        st[p] = apply_placeholder(read(p), D_OPS, "D")

    # P1-B: md abstract (keep mirror in lockstep)
    md = apply_ops(raw_md, B_OPS, "B")
    # P1-A1: md body
    md = apply_ops(md, A1_OPS, "A1")
    # P1-A2: md inline Table S31
    md = apply_ops(md, [("A2", A2_OLD, A2_NEW, 1)], "A2")
    # P1-E: md data availability
    md = apply_ops(md, E_OPS, "E")
    st[MD] = md
    st[MIRROR] = md  # byte mirror

    # P1-A2 standalone S31 dual (keep in sync with inline; standalone hunk identical)
    for p in (S31, S31M):
        st[p] = apply_ops(read(p), [("A2", A2_OLD, A2_NEW, 1)], "A2s")

    # P1-C cover dual
    for p in (COVER, COVERM):
        st[p] = apply_ops(read(p), C_OPS, "C")

    # ---- invariants on staged text ----
    print("\n[INVARIANTS]")
    ck(nums(st[MD]) == nums(head_md), "numeric multiset unchanged vs HEAD (n=%d)" % sum(nums(st[MD]).values()))
    ha, hb = zones(head_md)
    ca, cb = zones(st[MD])
    wa, wb = words(ha), words(hb)
    nwa, nwb = words(ca), words(cb)
    ck(nwa <= wa, "abstract words net <= 0 vs HEAD (%d -> %d)" % (wa, nwa))
    ck(nwb <= wb, "body words net <= 0 vs HEAD (%d -> %d)" % (wb, nwb))
    ck(st[MD] == st[MIRROR], "staged md == staged mirror")
    ck(st[S11] == st[S11M], "staged S11 dual identical")
    ck(st[S31] == st[S31M], "staged S31 dual identical")
    ck(st[COVER] == st[COVERM], "staged cover dual identical")

    # zero-residue in staged for all OLD.
    # NOTE: two D_OPS OLD strings are also legitimate NEW strings of a predecessor
    # (chain S26->S27->S28 and S24->S25->S26). The two-phase placeholder already
    # resolves them; for these the correct assertion is an exact final count, not absence.
    CHAIN_OLDS = {"Full table: **Table S27**", "executed (Table S25)"}
    print("\n[RESCAN] OLD zero-residue in staged carriers")
    for s in all_old:
        for p in (MD, MIRROR, S11, S11M, S31, S31M, COVER, COVERM):
            if p in st:
                if s in CHAIN_OLDS and p in (S11, S11M):
                    ck(st[p].count(s) == 1, "chain-final count==1 %s in %s" % (repr(s[:34]), os.path.basename(p)),
                       "count=%d" % st[p].count(s))
                else:
                    ck(s not in st[p], "zero %s in %s" % (repr(s[:34]), os.path.basename(p)))

    # new strings present
    print("\n[RESCAN] NEW strings present")
    for label, s in [("B1-new", "seven phenotypes with clumped instruments"),
                     ("B2-new", "fixed-effect-significant at all five sites"),
                     ("A1-new", "detected no directional pleiotropy (p=0.20)"),
                     ("A2-new", "not magnitude-matched to, the univariate positive control"),
                     ("D-L5-new", "Tables S25–S29"),
                     ("C2-new", "without establishing a single shared set-point"),
                     ("C1-new", "retrospective preregistration-style protocol")]:
        carriers = [p for p in st if s in st[p]]
        ck(bool(carriers), "%s present (%s)" % (label, ",".join(os.path.basename(x) for x in carriers)))

    if FAIL:
        print("\nABORT: %d failures in dry-run; no files written." % FAIL)
        return

    if not APPLY:
        print("\nVERDICT: DRY-RUN OK (%d checks) — set APPLY=1 to write" % PASS)
        return

    # ---- atomic write ----
    print("\n[WRITE] atomic落盘")
    for p, s in st.items():
        if read(p) != s:
            write(p, s)
            print("   wrote", os.path.relpath(p, ROOT))

    # ---- rebuild derived artifacts ----
    print("\n[REBUILD] derived formats")
    for script in ("build_submission.py", "build_maintext.py", "code/180_cover_letter_md_to_docx.py"):
        r = subprocess.run([sys.executable, P(script)], cwd=ROOT, capture_output=True, text=True)
        ck(r.returncode == 0, "rebuild %s" % script, r.stdout[-200:] + r.stderr[-200:])

    # ---- post-write reverify ----
    print("\n[POST] re-read verification")
    ck(read(MD) == read(MIRROR), "post md == mirror")
    ck(nums(read(MD)) == nums(head_md), "post numeric multiset unchanged")
    ck(read(S11) == read(S11M) and read(S31) == read(S31M), "post supplementary duals identical")
    ck(read(COVER) == read(COVERM), "post cover dual identical")

    print("\nVERDICT: ROUND-18 EDITS LANDED AND VERIFIED (%d checks)" % PASS)

if __name__ == "__main__":
    main()
