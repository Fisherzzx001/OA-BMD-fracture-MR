#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""code/471 — W1..W6 verification gate (round-13 pre-submission remediation).
=============================================================================
Locks every W-round edit landed by code/470 across all carriers, plus the
numeric/word invariants and negative self-tests so a green result is meaningful.

W1 sign bug + verdict; W2 GEFOS phenotype; W3 CI-overlap; W4 prereg addendum;
W5 prespecified/a-priori timing; W6 figure label.  No reported beta/SE/p/OR/CI
is altered (numeric multiset vs HEAD is asserted).

Run: python3 code/471_w1w6_verify.py
"""
import os, re, json, zipfile, subprocess, hashlib
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(r): return os.path.join(ROOT, r)
def read(p): return open(p, encoding="utf-8", errors="replace").read()
PASS = FAIL = 0
def ck(c, label, extra=""):
    global PASS, FAIL
    if c: PASS += 1
    else: FAIL += 1
    print(("  PASS  " if c else "  FAIL  ") + label + (("  " + str(extra)) if extra else ""))
def words(s): return len([x for x in s.split() if re.search(r"[^\W_]", x, re.UNICODE)])
def stats_nums(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    return Counter(re.findall(r"\d+\.?\d*", s))
def body_zone(t):
    ai = t.find("**Objective.**"); ci = t.find("**Conclusions.**", ai)
    tail = t[ci:]; em = re.search(r"\n---", tail); ae = ci + (em.start() if em else len(tail))
    leg = t.find("## Figure legends")
    return "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
def docx_text(p):
    z = zipfile.ZipFile(p); x = z.read("word/document.xml").decode("utf-8", "replace"); z.close()
    return re.sub(r"<[^>]+>", "", x)

MD = P("docs/08_投稿稿_OA_BMD_fracture.md")
MIR = P("Manuscript_Ready/01_Manuscript.md")
DOCX = [P("submission_package/Manuscript.docx"), P("submission_package/Submission_MainText.docx")]
S34 = [P("docs/Supplementary/Table_S34_m1_scale_reconstruction_validation.md"),
       P("Manuscript_Ready/Supplementary/Table_S34_m1_scale_reconstruction_validation.md")]
S12 = [P("docs/Supplementary/Table_S12_variant_selection.md"),
       P("Manuscript_Ready/Supplementary/Table_S12_variant_selection.md")]
CL = [P("docs/cover_letter_OAC.md"), P("Manuscript_Ready/02_Cover_letter.md")]
CLDOCX = P("submission_package/Cover_Letter.docx")
CSV = P("code/output/genetics/variant_selection_table.csv")
PREREG = P("docs/118_OSF预注册_OA_BMD_fracture.md")
C350 = P("code/350_m1_scale_reconstruction_validation.py")
C458 = P("code/458_m1m4_remediation.py")
C459 = P("code/459_m1m4_verify.py")
C120 = P("code/120_compute_selection_steiger_f.py")
PNGS = [P("code/output/genetics/m1_audit/Fig_M1_scale_sensitivity.png"),
        P("Figures_v18_Suppl/Fig_M1_scale_sensitivity.png"),
        P("Manuscript_Ready/Figures/Supplementary/Fig_M1_scale_sensitivity.png")]
JSON = P("code/output/genetics/m1_audit/m1_validation_results.json")

def main():
    print("=" * 70); print("code/471 W1..W6 verification gate"); print("=" * 70)
    head = subprocess.check_output(["git", "show", "HEAD:docs/08_投稿稿_OA_BMD_fracture.md"],
                                   cwd=ROOT).decode("utf-8")
    # Post-commit-robust pre-W snapshot for negative self-tests: newest revision
    # still carrying the W3/W5 old strings (walks history newest-first).  Before
    # commit this is HEAD; after commit it is the parent remediation commit.
    pre_w = None
    for c in subprocess.check_output(
            ["git", "rev-list", "HEAD", "--", "docs/08_投稿稿_OA_BMD_fracture.md"],
            cwd=ROOT).decode().split():
        blob = subprocess.check_output(
            ["git", "show", f"{c}:docs/08_投稿稿_OA_BMD_fracture.md"], cwd=ROOT).decode("utf-8")
        if "followed a prespecified rule" in blob and "with overlapping CIs — a cross-site" in blob:
            pre_w = blob
            break
    probe = pre_w if pre_w is not None else head
    md, mir = read(MD), read(MIR)

    print("\n[A. carrier integrity + invariants]")
    ck(md == mir, "A mirror == source byte-identical")
    # 2026-11-19 docs/157 P1-2: method-side author citation "Verbanck et al." adds 3 words
    # (4000 -> 3994 by round-14; -> 3998 by round-15; -> 3994 by round-18 P1-B word-neutral rewrite; -> 3998 by round-22 P1-6 F1 clarification)
    ck(words(body_zone(md)) == 4000, "A body word count 4000 (R26 P2-2/P2-5)", words(body_zone(md)))
    RETIRED = {"229", "345", "34", "0.364", "0.0043", "0.0086", "0.312", "314", "342", "350", "351", "494", "495", "118",
               # R27: superseded by an official (0.391 -> 0.348), a ten-site
               # (0.069 -> Table S16, 21.2 -> S9/S10 single-baseline) or a
               # withdrawn (0.011 implausible SEs, 0.99/1.10 achieved power,
               # 0.68 PC2 loading) value; each is itemised in docs/170.
               "0.011", "0.069", "0.391", "0.68", "0.99", "1.10", "21.2",
                "0.166", "0.311", "0.798", "0.855", "0.988", "64.49", "79.71", "82.05", "82.73", "83.39", "83.40",
               # R29: share tokens retired when the same-set baseline replaced the
               # height-independent-share claim (same four tokens as code/457).
               "15.4", "28.5", "38.5", "87"}
    _lost = sorted(set(stats_nums(head)) - set(stats_nums(md)) - RETIRED)
    ck(not _lost and sum(stats_nums(md).values()) == 4254,
       "A numeric multiset n=4254, no token lost vs HEAD (R26)", f"lost={_lost[:8]}")
    ck(read(S34[0]) == read(S34[1]), "A S34 dual identical")
    ck(read(S12[0]) == read(S12[1]), "A S12 dual identical")
    ck(read(CL[0]) == read(CL[1]), "A cover-letter dual identical")

    print("\n[B. W1 — sign bug + verdict]")
    j = json.load(open(JSON))
    fr = j["m1iii_scale_sensitivity"]["BMD_total->fracture"]
    ck(fr["survives_20pct_down"] is True, "B1 JSON fracture survives -20% = True")
    ck(abs(fr["factors"]["f0.8"]["OR_per_SD"] - 0.7636) < 1e-4, "B2 f0.8 OR unchanged 0.7636",
       fr["factors"]["f0.8"]["OR_per_SD"])
    ck("2 * norm.sf(abs(b_down / se_down))" in read(C350), "B3 norm.sf fix in code/350")
    for p in S34:
        t = read(p)
        ck("retains its protective direction and significance under −20 % scaling" in t,
           "B4 S34 protective-retained wording")
        ck("True (protective direction retained)" in t, "B5 S34 verdict True")
        ck("reverses its protective reading" not in t, "B6 old false claim gone")
    ck("reverses its protective reading" not in " ".join(read(p) for p in S34), "B7 phrase globally gone")

    print("\n[C. W2 — GEFOS phenotype]")
    NEW = "femoral-neck DXA-BMD estimate from a different consortium"
    for p in S34:
        ck(NEW in read(p), "C1 S34 femoral-neck phenotype")
        ck("heel quantitative ultrasound eBMD" not in read(p), "C2 S34 heel mislabel gone")
    ck("heel quantitative ultrasound eBMD" not in read(C458), "C3 code/458 injection source fixed")
    ck("femoral-neck DXA-BMD estimate from a different consortium" in read(C459), "C4 code/459 marker flipped")
    ck("DXA areal BMD vs GEFOS heel-eBMD" not in read(C459), "C5 code/459 docstring old phrase gone")
    # negative control: F10 heel-eBMD is a DIFFERENT fact and must survive
    ck("heel quantitative ultrasound" in read(P("code/output/genetics/L7_F2F5F10_public_data_recheck.json")),
       "C7 F10 heel-eBMD fact retained (negative control)")

    print("\n[D. W3 — CI overlap]")
    L57N = "(1.55): site-matched CIs intersect, cross-site not — directionally consistent, magnitude-bounded, not interchangeable"
    L67N = "site-matched agree with GEFOS; cross-site directionally consistent (OR 1.55, 1.48–1.63) [17]"
    for lab, t in [("MD", md), ("MIRROR", mir)]:
        ck(L57N in t and L67N in t, f"D1 W3 new strings in {lab}")
        ck("with overlapping CIs — a cross-site" not in t, f"D2 W3 old L57 gone in {lab}")
        ck("these agree with the published GEFOS" not in t, f"D3 W3 old L67 gone in {lab}")
    for i, d in enumerate(DOCX):
        dt = docx_text(d)
        ck("site-matched CIs intersect, cross-site not" in dt, f"D4 W3 L57 in DOCX{i+1}")
        ck("site-matched agree with GEFOS" in dt, f"D5 W3 L67 in DOCX{i+1}")
    for p in S34:
        t = read(p)
        ck("the site-matched interval intersects the literature interval, the cross-site interval does not" in t,
           "D6 S34 site-matched nuance")
        ck("and with overlapping CIs." not in t, "D7 S34 old 'overlapping CIs' gone")

    print("\n[E. W4 — prereg addendum + typo]")
    reg = read(PREREG)
    ck("N ≈ 31,873 each" in reg and "N ≈ 1.873 each" not in reg, "E1 typo fixed")
    ck("Adjudication addendum (W4): G6 scale propagation" in reg, "E2 addendum landed")
    ck("3.3882" in reg and "+0.069" in reg and "+0.692" in reg, "E3 addendum numbers present")
    _flat = re.sub(r"\s+", " ", reg)
    for s in ["## Adjudication note (P0-2): G6/G7 scale factors superseded",
              "neither factor was applied to any β, SE, p, OR or CI",
              "If hip-OA effect is positive **and ≥ knee effect** → P6 fails."]:
        ck(re.sub(r"\s+", " ", s) in _flat, f"E4 prereg lock retained: {s[:38]}")

    print("\n[F. W5 — prespecified/a-priori timing]")
    for lab, t in [("MD", md), ("MIRROR", mir)]:
        ck("analysis-stage rule" in t, f"F1 {lab} rule wording")
        ck("was excluded before clumping under an analysis-stage rule, leaving ten canonical" in t, f"F2 {lab} excluded wording")
        ck("all ten entered the prespecified family-2 panel" in t, f"F3 {lab} sites wording")
        ck("the instrument-selection cranial-head exclusion" in t, f"F4 {lab} legend wording")
        ck("a priori" not in t and "prespecified rule" not in t, f"F5 {lab} old timing gone")
    for i, d in enumerate(DOCX):
        dt = docx_text(d)
        ck("excluded before clumping under an analysis-stage rule" in dt
           and "all ten entered the prespecified family-2 panel" in dt,
           f"F6 DOCX{i+1} W5 body")
    for p in S12:
        t = read(p)
        ck("was excluded at instrument selection, before any clumping" in t, "F7 S12 wording")
        ck("Head (excluded at instrument selection)" in t, "F8 S12 table row")
        ck("Excluded a priori" not in t, "F9 S12 old wording gone")
        ck("Instrument-selection rule." in t, "F10 S12 selection rule")
        ck("extension site, Table S37" in t, "F11 gate-457 locked string retained (R22 form)")
    ck("Head (excluded at instrument selection)" in read(CSV), "F12 CSV wording")
    ck("Excluded a priori" not in read(CSV), "F13 CSV old wording gone")
    for p in CL:
        ck("a priori" not in read(p) and "excluded at instrument selection because" in read(p),
           "F14 cover-letter wording")
    ck("a priori" not in docx_text(CLDOCX) and "excluded at instrument selection" in docx_text(CLDOCX),
       "F15 cover-letter DOCX wording")
    c120 = read(C120)
    ck("Head (excluded at instrument selection)" in c120, "F16 code/120 label")
    ck("Excluded at instrument selection: not a load-bearing skeletal region; head BMD is" in c120,
       "F17 code/120 reason")
    ck("document that the instrument-selection exclusion is" in c120, "F18 code/120 comment")
    ck("Excluded a priori" not in c120, "F19 code/120 old wording gone")
    ck("N≈31,873 each" in md and "N≈1.873" not in md, "F20 MD gate-334 string intact")

    print("\n[G. W6 — figure label + three copies]")
    src = read(C350)
    ck("as-deposited per-SD scale" in src, "G1 new xlabel in code/350")
    ck("reported effect scaled" in src, "G2 new title in code/350")
    ck("reconstructed ×3.543 scale" not in src, "G3 old label gone")
    md5s = [hashlib.md5(open(p, "rb").read()).hexdigest() for p in PNGS]
    ck(len(set(md5s)) == 1, "G4 three PNG byte-identical", md5s[0][:12])

    print("\n[H. negative self-tests — detectors fire on probes]")
    ck("with overlapping CIs — a cross-site" in probe, "H1 W3 detector fires on pre-W snapshot")
    ck("followed a prespecified rule" in probe, "H2 W5 detector fires on pre-W snapshot")
    ck(stats_nums(probe + " 1.55") != stats_nums(probe), "H3 numeric detector distinguishes change")
    ck(words("a b c") == 3, "H4 word detector sane")

    print("\n" + "=" * 70)
    print(f"TOTAL: {PASS} PASS / {FAIL} FAIL")
    print("VERDICT: " + ("ALL W1-W6 EDITS LANDED AND VERIFIED" if FAIL == 0 else "FAILURES PRESENT"))
    print("=" * 70)
    return 0 if FAIL == 0 else 1

if __name__ == "__main__":
    raise SystemExit(main())
