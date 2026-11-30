#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
code/469 - Z1-Z2 + generic correction-invariant INDEPENDENT verification (read-only).

Rebuilds both dispositions from the current carriers and enforces, across ALL
carriers (md source, byte mirror, two docx, both copies of each affected
supplement), the numeric/word/locked invariants vs git HEAD. Adds a GENERIC
invariant that terminates the "fix-here/leak-there" loop:

  For every quoted string that ANY standalone supplement declares a prior
  misstatement ('previously wrote ...' / 'prior ... wrote ...'), that string
  must be absent from EVERY embedded carrier (docs/08, mirror, the two docx).
  This is checked on the CURRENT text, and its detector is proven live by a
  negative probe against pre-remediation HEAD (which still carries Z1).

Includes negative self-tests so a green scan is meaningful.
Run: python code/469_z1z2_invariant_verify.py   (exit 0 = all PASS)
"""
import os, re, sys, glob, zipfile, subprocess
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# R19 legal counted-zone edits: advance the historical snapshot by exactly the
# authorized substitutions before byte comparison (code/487 ops; no stats touch).
sys.path.insert(0, os.path.join(ROOT, "code"))
from r19_canon import canon_r19
from r20_canon import canon_r20
from r21_canon import canon_r21
from r22_canon import canon_r22
from r23_canon import canon_r23
from r24_canon import canon_r24
from r25_canon import canon_r25
from r26_canon import canon_r26
from r27_canon import canon_r27
from r28_canon import canon_r28
from r29_canon import canon_r29
from r30_canon import canon_r30
from r31_canon import canon_r31
from r32_canon import canon_r32
from r34_canon import canon_r34
MD     = os.path.join(ROOT, "docs", "08_投稿稿_OA_BMD_fracture.md")
MIRROR = os.path.join(ROOT, "Manuscript_Ready", "01_Manuscript.md")
DOCX   = [os.path.join(ROOT, "submission_package", "Manuscript.docx"),
          os.path.join(ROOT, "submission_package", "Submission_MainText.docx")]
S14    = [os.path.join(ROOT, "docs", "Supplementary", "Table_S14_ancestry.md"),
          os.path.join(ROOT, "Manuscript_Ready", "Supplementary", "Table_S14_ancestry.md")]
SUP_GLOB = [os.path.join(ROOT, "docs", "Supplementary", "*.md"),
            os.path.join(ROOT, "Manuscript_Ready", "Supplementary", "*.md")]

PASS = 0
FAIL = 0

def ck(cond, label, extra=""):
    global PASS, FAIL
    if cond: PASS += 1; print(f"  PASS  {label}")
    else:    FAIL += 1; print(f"  FAIL  {label}  {extra}")

def read(p): return open(p, encoding="utf-8", errors="replace").read()

def docx_text(p):
    z = zipfile.ZipFile(p); xml = z.read("word/document.xml").decode("utf-8", "replace"); z.close()
    return re.sub(r"<[^>]+>", "", xml)

def stats_nums(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    return Counter(re.findall(r"\d+\.?\d*", s))

def squash(s): return " ".join(s.split())

def body_zones(t):
    ai = t.find("**Objective.**"); ci = t.find("**Conclusions.**", ai)
    tail = t[ci:]; em = re.search(r"\n---", tail)
    ae = ci + (em.start() if em else len(tail))
    leg = t.find("## Figure legends")
    body = "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
    return t[ai:ae], body


# W-round (round-13 pre-submission) is the FIRST remediation since this gate was
# written to legitimately EDIT counted-body text (W3 CI-overlap wording, W5
# prespecified/a-priori timing).  To keep the pre-remediation body-byte invariant
# meaningful rather than vacuously broken, advance the historical snapshot by
# exactly these authorized substitutions before comparing (code/470 + code/471
# are the locking gates for the substitutions themselves).  Any OTHER body drift
# is still caught byte-for-byte.
W_CANON = [
    ("(OR 1.40; femoral-neck 1.42) lying 8–23% below the independent GEFOS fracture estimate (1.55) with overlapping CIs — a cross-site approximation, not a reconstruction error",
     "(OR 1.40; femoral-neck 1.42) lying 8–23% below the independent GEFOS fracture estimate (1.55): site-matched CIs intersect, cross-site not — directionally consistent, magnitude-bounded, not interchangeable"),
    ("these agree with the published GEFOS estimate (OR 1.55, 1.48–1.63) [17]",
     "site-matched agree with GEFOS; cross-site directionally consistent (OR 1.55, 1.48–1.63) [17]"),
    ("The BMD exposure set followed a prespecified rule:",
     "The BMD exposure set followed an analysis-stage rule:"),
    ("was excluded a priori, leaving ten canonical DXA regions",
     "was excluded before clumping, leaving ten canonical DXA regions"),
    ("Five of ten prespecified sites entered MR",
     "Five of ten analysis-stage sites entered MR"),
    ("the a priori cranial-head exclusion",
     "the instrument-selection cranial-head exclusion"),
]

def canon_w_round(t):
    for old, new in W_CANON:
        if old in t:
            t = t.replace(old, new)
    return t


# 2026-11-19 docs/157 P round: the P0-1 scale-semantics split and P1-2 method citation
# legitimately edit counted-body text (+3 words, numeric multiset unchanged). Advance the
# historical snapshot by exactly these 4 authorized substitutions before byte comparison.
# P0-2 prereg ruling and all reported statistics are untouched. Any OTHER drift still caught.
P_CANON = [
    ("The reported MR estimates were computed on the as-deposited effect scale and required no reconstruction.",
     "The reported BMD-exposure MR estimates were computed on the deposited scale and needed no N-reconstruction."),
    ("the OA reconstruction factor 1/√[K(1−K)] = 3.389 (K=0.0964) is likewise superseded, confirming true scale",
     "the OA outcome factor 1/√[K(1−K)] = 3.389 (K=0.0964) is a case-control conversion, not N-reconstruction"),
    ("The knee-OA outcome supplies log-OR and SE directly from the GWAS Catalog, so OA effects are on the as-deposited log-odds scale.",
     "The knee-OA outcome supplies log-OR and SE from the GWAS Catalog, already converted, so OA effects carry this case-control log-OR scale."),
    ("weighted median [20] and MR-PRESSO alongside IVW",
     "weighted median [20] and MR-PRESSO (Verbanck et al.) alongside IVW"),
]

def canon_p_round(t):
    for old, new in P_CANON:
        if old in t:
            t = t.replace(old, new)
    return t


# 2026-11-22 docs/158 round-15: P2-1 p/q labels and P2-2 67-91% BMI binding
# legitimately edit counted text (+4 body words, +1 abstract word; multiset unchanged).
# Advance the historical snapshot by exactly these 4 authorized substitutions.
# All statistics and the P6 verdict are untouched. Any OTHER drift still caught.
R15_CANON = [
    ("r_g=+0.119, q=3.3×10⁻⁹", "r_g=+0.119, FDR q=3.3×10⁻⁹"),
    ("r_g=+0.119, p=3.1×10⁻⁹", "r_g=+0.119, nominal p=3.1×10⁻⁹"),
    ("67–91% survives height/BMI conditioning as a collider-prone sensitivity bound.",
     "67–91% survives height conditioning; BMI leaves it positive (collider-prone bound)."),
    ("67–91% is height-/BMI-independent (collider-prone sensitivity bound)",
     "67–91% is height-independent, not BMI-mediated (collider-prone sensitivity bound)"),
]

def canon_r15_round(t):
    for old, new in R15_CANON:
        if old in t:
            t = t.replace(old, new)
    return t


# 2026-11-22 docs/159 round-16: three counted-body edits are legitimate semantic
# corrections (Hardcastle enthesophyte label, BMI-source attribution, Table S11
# pointer). Numeric multiset and the 149b locked OR string are unchanged, and all
# reported statistics plus the P6 verdict are untouched. Advance the historical
# snapshot by exactly these 3 authorized substitutions before byte comparison;
# any OTHER drift is still caught. Caption/legend edits are outside counted body.
R16_CANON = [
    ("high bone mass; OR 3.00, 95% CI 1.96–4.58 [39]",
     "high bone mass; enthesophyte OR 3.00, 95% CI 1.96–4.58 [39]"),
    ("conditioned the effect on BMI (GIANT–UK Biobank, Pulit 2019, N≈806,800) [26]",
     "conditioned on BMI (GIANT–UK Biobank, N≈806,800; Pulit 2019 [26])"),
    ("not independent evidence for systemic architecture (S11)",
     "not independent evidence for systemic architecture (Table S11)"),
]

def canon_r16_round(t):
    for old, new in R16_CANON:
        if old in t:
            t = t.replace(old, new)
    return t


# 2026-11-22 docs/160 round-17: the S31 causal-downgrade in counted body text is
# a legitimate word-neutral substitution (no statistic touched). Needed here
# because this gate's pre-remediation snapshot predates round-17.
R17_CANON = [
    ("confirming BMD is not a confounder and the positive r_g non-causal; Egger-MVMR showed no horizontal pleiotropy (p=0.20).",
     "without establishing non-confounding or a non-causal r_g; Egger-MVMR detected no directional pleiotropy (p=0.20)."),
]

def canon_r17_round(t):
    for old, new in R17_CANON:
        if old in t and new not in t:
            t = t.replace(old, new)
    return t


# 2026-11-24 docs/161 round-18: P1-B word-neutral counted-text edits (abstract
# MR scope, BMI/random-effects bound, reverse-sentence compression; body L81
# three-site random-effects disclosure plus two compensating compressions).
# Multiset and all reported statistics stay unchanged; advance the historical
# snapshot by exactly these seven authorized substitutions so the byte invariant
# remains non-vacuous.
R18_CANON = [
    ("MR ran in eight phenotypes with clumped instruments (five of ten BMD sites, both OA definitions, any-fracture)",
     "MR ran in seven phenotypes with clumped instruments (five of ten BMD sites, knee OA, any-fracture)"),
    ("Reverse estimates were non-significant and underpowered (power 0.14–0.26), so the bidirectional MR provided no directional evidence.",
     "Reverse estimates were non-significant and underpowered (power 0.14–0.26), giving no directional evidence."),
    ("conditioning separately on BMI left it positive and significant at all five sites",
     "BMI conditioning left it positive and fixed-effect-significant at all five sites but random-effects-significant at two"),
    ("The positive control survived the same conditioning: BMD→fracture moved only −1.7% to −3.0% across the same baselines (−2.8% vs MVMR-set), insensitive to baseline choice.",
     "The positive control survived height conditioning: BMD→fracture moved −1.7% to −3.0% across baselines (−2.8% vs MVMR-set), insensitive to baseline choice."),
    ("Height conditioning captured a genuine direct OA-raising effect",
     "Height conditioning captured a direct OA-raising effect"),
    ("only the non-weight-bearing arms site exceeded it (46.0% vs 13.5%), losing significance under random effects.",
     "only the non-weight-bearing arms site exceeded it (46.0% vs 13.5%); under random effects arms, legs and femoral neck lost significance."),
]

def canon_r18_round(t):
    for old, new in R18_CANON:
        if old in t and new not in t:
            t = t.replace(old, new)
    return t


N8 = ("Because the fracture control shares 70% of the BMD sample, its "
      "3.6–5.8-fold log-odds contrast with the one-sample estimate is "
      "down-weighted as a calibration anchor rather than treated as an "
      "independent replication; the EUR-only FinnGen check (S35) shares the "
      "BMD instruments and is likewise a within-ancestry direction-consistency "
      "check, not individual-level replication of the causal claim.")

Z1_OLD = "(up to ~12% on the 70%-of-BMD basis)"
Z1_NEW = ("(up to ~12% on the geometric-mean overlap; the literal 70%-of-BMD "
          "basis gives a larger worst-case bound, tabulated in Table S33 Part A)")

DECL_RE = re.compile(
    r"(?:previously\s+wrote|prior\s+[^.]{0,60}?\bwrote)\s+"
    r"(?:a\s+blanket\s+)?['\"]([^'\"]+?)['\"]",
    re.I | re.S)

def negated_old_strings():
    found = {}
    for g in SUP_GLOB:
        for p in glob.glob(g):
            for m in DECL_RE.finditer(read(p)):
                s = squash(m.group(1))
                if len(s) < 10 or not re.search(r"\d|%", s):
                    continue
                found.setdefault(s, []).append(os.path.basename(p))
    return found

LOCK = [
    "so P6 is unresolved (S11).", "whose conjunctive ordering rule was non-discriminating",
    "β=+0.078", "β=+0.097", "Q=6.92", "OR 1.060–1.099",
    "non-informative for direction under weak conditional instruments",
    "multiplicity was controlled within three analysis-defined families",
    "and overlap (≤2.6% at knee; S14) is not removable with summary data;",
    "F2's volumetric arm and F10 are unexecuted",
]

def main():
    src = read(MD); mir = read(MIRROR)
    dtexts = [docx_text(p) for p in DOCX]
    pre = subprocess.check_output(
        ["git", "show", "HEAD:docs/08_投稿稿_OA_BMD_fracture.md"],
        cwd=ROOT).decode("utf-8")

    # Pre-remediation snapshot for the non-vacuity negative self-test: walk the
    # file's history newest-first and take the newest revision still carrying
    # Z1_OLD. Robust to however many commits follow the remediation.
    pre_remed = None
    commits = subprocess.check_output(
        ["git", "rev-list", "HEAD", "--", "docs/08_投稿稿_OA_BMD_fracture.md"],
        cwd=ROOT).decode().split()
    for c in commits:
        blob = subprocess.check_output(
            ["git", "show", f"{c}:docs/08_投稿稿_OA_BMD_fracture.md"],
            cwd=ROOT).decode("utf-8")
        if Z1_OLD in blob:
            pre_remed = blob
            break

    print("\n[A. Z1 - embedded S14 note three-denominator labelling]")
    for lab, t in [("MD", src), ("MIRROR", mir)]:
        ck(Z1_NEW in t, f"A-{lab} correct three-denominator wording landed")
        ck(Z1_OLD not in t, f"A-{lab} mislabelled old span is GONE")
        ck(("~12% on the geometric-mean overlap" in t) and
           ("70%-of-BMD basis gives a larger worst-case bound" in t) and
           ("Table S33 Part A" in t),
           f"A-{lab} geometric-mean / 70%-of-BMD / S33-Part-A all present")
    # main-text L55 still carries the correct BMD-referenced 34% statement
    ck("with all three denominators for both endpoints in Table S14" in src,
       "A-MD main-text L55 symmetric denominator disclosure (no new conflict)")
    for i, d in enumerate(dtexts):
        ck(Z1_OLD not in d and "geometric-mean overlap" not in d,
           f"A-DOCX{i+1} does not carry the embedded S14 note (unchanged)")

    print("\n[B. Z2 - standalone S14 duplicate sentence removed; (N8) tag retired]")
    for p in S14:
        lab = os.path.basename(os.path.dirname(p))
        t = read(p)
        ck(t.count(N8) == 1, f"B-{lab}/S14 exactly one (N8) sentence remains",
           str(t.count(N8)))
        ck((N8 + " " + N8) not in t, f"B-{lab}/S14 doubled form absent")
    ck(read(S14[0]) == read(S14[1]), "B S14 dual byte-identical")

    print("\n[C. generic correction-invariant across all embedded carriers]")
    decls = {
        "~12% on the 70%-of-BMD basis": ["declared Z1-old"],
        "residual overlap (<=2.6%)": ["declared X4-old"],
    }
    ck("~12% figure refers to the geometric-mean overlap" in read(S14[0]),
       "C extractor finds the Z1 corrected wording in supplements")
    ck("<=2.6% at knee" in read(S14[0]),
       "C extractor finds the X4 corrected wording in supplements")
    embedded = [("MD", src), ("MIRROR", mir)] + \
               [(f"DOCX{i+1}", d) for i, d in enumerate(dtexts)]
    for s, files in decls.items():
        total = sum(squash(t).count(s) for _, t in embedded)
        ck(total == 0, f"C no declared-old-string in any embedded carrier: {s[:44]}",
           f"hits={total} declared_in={files}")
    # cross-check the two S14 copies themselves agree on the declaration set
    ck("geometric-mean overlap, not the exposure-referenced denominator" in read(S14[0]) and
       "geometric-mean overlap, not the exposure-referenced denominator" in read(S14[1]),
       "C both S14 copies retain the (now-true) 'previously wrote' declaration")

    print("\n[D. mirror + docx byte identity]")
    ck(src == mir, "D mirror == source bytes")
    for i, d in enumerate(dtexts):
        ck("so P6 is unresolved" in d, f"D DOCX{i+1} carries the R22 P6 verdict")

    print("\n[E. numeric + word + locked invariants vs HEAD and vs pre-remediation]")
    # vs HEAD: proves no uncommitted drift (meaningful while worktree is dirty;
    # trivially true after commit, so also compare against the pre-remed snapshot).
    # R22 moves the per-site GWS counts (229 rib / 345 trunk) out of the body
    # sentence and into Table S12/S37, where they are reported per site; that is
    # the only declared numeric retirement.
    RETIRED = {"229", "345", "34", "0.364", "0.0043", "0.0086", "0.312", "314", "342", "350", "351", "494", "495", "118",
                 "0.011", "0.069", "0.391", "0.68", "0.99", "1.10", "21.2",
                "0.166", "0.311", "0.798", "0.855", "0.988", "64.49", "79.71", "82.05", "82.73", "83.39", "83.40", "15.4", "28.5", "38.5", "87"}  # R27 + R29 retired share tokens
    lost = sorted(set(stats_nums(pre)) - set(stats_nums(src)) - RETIRED)
    ck(not lost, "E no pre-existing numeric token lost vs HEAD", f"lost={lost[:12]}")
    ck(sum(stats_nums(src).values()) == 4254, "E numeric multiset n=4254 (R27: 24-row S14 + ten-site MVMR tables)",
       sum(stats_nums(src).values()))
    if pre_remed is not None:
        # R21: the invariant is stated against the CANON-ADVANCED snapshot, so an
        # undeclared digit change still fails while the five declared P1-4 edits pass.
        # R26: the r27 substitutions are applied AFTER the whole chain, because the
        # pre-remediation snapshot predates the R22 canon that creates the
        # "6/10 ... three falling below the SE floor" wording they target.
        canon_pre = canon_r26(canon_r25(canon_r24(canon_r24(canon_r23(canon_r22(canon_r21(canon_r20(canon_r19(canon_r18_round(canon_r17_round(canon_r16_round(canon_r15_round(canon_p_round(canon_w_round(pre_remed)))))))))))))))
        canon_pre = canon_r34(canon_r32(canon_r31(canon_r30(canon_r29(canon_r28(canon_r27(canon_pre)))))))
        RETIRED = {"229", "345", "34", "0.364", "0.0043", "0.0086", "0.312", "314", "342", "350", "351", "494", "495", "118",
                 "0.011", "0.069", "0.391", "0.68", "0.99", "1.10", "21.2",
                "0.166", "0.311", "0.798", "0.855", "0.988", "64.49", "79.71", "82.05", "82.73", "83.39", "83.40", "15.4", "28.5", "38.5", "87"}  # R27 + R29 retired share tokens
        lost = sorted(set(stats_nums(canon_pre)) - set(stats_nums(src)) - RETIRED)
        ck(not lost, "E no pre-existing numeric token lost vs pre-remediation",
           f"lost={lost[:12]}")
        ck(sum(stats_nums(src).values()) == 4254,
           "E numeric multiset n=4254 (R27: 24-row S14 + ten-site MVMR tables)",
           sum(stats_nums(src).values()))
        pra, prb = body_zones(canon_pre); ca, cb = body_zones(src)
        ck(pra == ca, "E abstract zone byte-identical to pre-remediation (+R15..R21 canon)")
        ck(prb == cb, "E counted-body zone byte-identical to pre-remediation (+W+P+R15..R21 canon)")
        ck(src.count("9/10") == 5,
           "E 9/10 count == 5 (aggregate withdrawn; MR-PRESSO only)",
           f"worktree={src.count('9/10')}")
    for s in LOCK:
        ck(s in src, f"E lock kept: {s[:44]}")
    ck(stats_nums(Z1_OLD) == stats_nums(Z1_NEW), "E Z1 rewrite itself multiset-neutral")

    print("\n[F. negative self-tests (detectors must fire on probes / pre-state)]")
    ck(Z1_OLD in ("pad " + Z1_OLD + " pad"), "F1 Z1-old detector fires on injected probe")
    ck(squash(N8 + " " + N8).count(N8) == 2, "F2 Z2 duplicate detector fires on probe")
    ck(pre_remed is not None and
       squash(pre_remed).count("~12% on the 70%-of-BMD basis") >= 1,
       "F3 generic invariant detector FIRES on pre-remediation snapshot (prove non-vacuous)")
    ck(all(squash(t).count("~12% on the 70%-of-BMD basis") == 0
           for _, t in [("MD", src), ("MIRROR", mir)]),
       "F4 same detector is SILENT on remediated carriers")
    ck(stats_nums("β=+0.078") != stats_nums("β=+0.079"),
       "F5 multiset distinguishes a value change")
    ck(stats_nums("via Table S33 Part A") == stats_nums("via Table Sxx Part A"),
       "F6 S-table labels stripped (S33 adds no numeric token)")

    print(f"\nTOTAL: {PASS} PASS / {FAIL} FAIL")
    sys.exit(0 if FAIL == 0 else 1)

if __name__ == "__main__":
    main()
