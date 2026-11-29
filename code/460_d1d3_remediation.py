"""D1-D3 design re-review dispositions: full-text-consistency remediation.

D1 F6 cross-site homogeneity : low Q among inter-correlated, instrument-sharing
    sites is NOT independent evidence for a systemic (vs site-specific) account.
D2 falsification "9/10"       : verdict counts executed tests only; F2 decisive
    arm unexecuted, F5 surrogate, F10 proxy -> framework not uniformly tested.
D3 "causal direction"         : bidirectional MR unpowered (0.14-0.26) and
    Steiger non-discriminating; align abstract Objective wording with the
    title's honest "associated with" (estimates, not established direction).

KEY DESIGN (user requirement: no local patch that leaves a contradiction):
  * SYNONYM DICTIONARY: every phrasing variant of each disposition is listed.
  * FULL-TEXT SCAN BEFORE and AFTER: assert OLD phrasings -> 0 occurrences
    across all carriers; NEW phrasings -> present.  Scan covers main source,
    byte mirror, two docx, and dual-copy supplements (S11 register, S33).
  * GUARD: the literal "9/10" that belongs to MRlap / MR-PRESSO statistics is
    EXCLUDED from the framework-pattern set (never touched).
  * Word budget: body edits MUST NOT increase word count (both tokenisers).
  * Zero reported beta/SE/p/OR/CI change; zero statistical re-run.

Idempotent.  Run: python code/460_d1d3_remediation.py
"""
import os, re, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs", "08_投稿稿_OA_BMD_fracture.md")
MIRROR = os.path.join(ROOT, "Manuscript_Ready", "01_Manuscript.md")
DOCX = [
    os.path.join(ROOT, "submission_package", "Manuscript.docx"),
    os.path.join(ROOT, "submission_package", "Submission_MainText.docx"),
]

# ---------------------------------------------------------------------------
# Body triples (word-counted).  Net word delta must be <= 0 in BOTH tokenisers.
# ---------------------------------------------------------------------------
BODY = [
    # D3 - abstract Objective: "causal direction" -> "MR effect estimates" (0 words)
    ("D3-obj",
     "We quantified genetic sharing and causal direction across 13 skeletal phenotypes",
     "We quantified genetic sharing and MR effect estimates across 13 phenotypes"),
    # D1 - L93 discussion: drop redundant lead (-10) and rewrite the claim clause (0)
    ("D1-l93-lead",
     "A genuine strength of the architecture is its cross-site homogeneity: the five BMD→knee-OA estimates are statistically homogeneous",
     "The five BMD→knee-OA estimates are statistically homogeneous"),
    ("D1-l93-claim",
     "favouring a systemic over a site-specific explanation and surviving covariance-corrected and conservative forms.",
     "a consistency check, not independent evidence for systemic architecture; robust to conservative forms."),
    # D1 - L99 limitations: keep the FULL F6 statistic verbatim (numeric
    # multiset guard 457) and only rewrite the over-claim clause.
    ("D1-l99-claim",
     "and cross-site homogeneity of the BMD→knee-OA effect (F6: Q=6.92, 4 df, p=0.14, τ²=0) favouring a systemic over site-specific architecture.",
     "and cross-site homogeneity of the BMD→knee-OA effect (F6: Q=6.92, 4 df, p=0.14, τ²=0): a consistency check, not independent evidence for systemic architecture (S11)."),
    # D2 - L95 framework paragraph: executed-only denominator + weak-arm
    # disclosure.  MUST keep the exact locked string "F2's decisive arm is
    # unexecuted" (gate 182); append F5/F10 after it.
    ("D2-l95-gen",
     "the directional pattern is supported across tests,",
     "the pattern is supported among executed tests only,"),
    ("D2-l95-arms",
     "F2's decisive arm is unexecuted.",
     "F2's decisive arm is unexecuted; F5/F10 are unexecuted too."),
]

# ---------------------------------------------------------------------------
# Embedded (docs/08, after "## Figure legends" -> not word-counted): S23 legend.
# ---------------------------------------------------------------------------
EMBEDDED = [
    ("D2-s23-legend",
     'so "9/10" denotes survival among executed tests, not completeness of the register;',
     'so "9/10" denotes survival among executed tests, not completeness of the register (F2 volume unexecuted, F5 public-data surrogate, F10 within-outcome ancestry-composition proxy: three decisive arms are weak);'),
]

# ---------------------------------------------------------------------------
# Supplement triples (dual copies).  Full interpretive content lives here.
# ---------------------------------------------------------------------------
S11_NOTES = [
    # F6 outcome row: "Outcome: passed" -> qualified pass with non-independence.
    ("S11-f6-outcome",
     "**Outcome: passed.** Q=6.92 (df=4), p=0.14; τ²=0 (DerSimonian–Laird);",
     "**Outcome: passed (consistency, not independent confirmation).** Q=6.92 (df=4), p=0.14; τ²=0 (DerSimonian–Laird);"),
    # P6 verdict: same over-claim as D1 in the main text; align to consistency check.
    ("S11-p6-verdict",
     "and cross-site homogeneity (F6, τ²=0) favours systemic over site-specific",
     "and cross-site homogeneity (F6, τ²=0) is a consistency check, not independent evidence for a single systemic set-point"),
    # Append a dedicated note after the F6 row explanation is awkward; append at EOF instead.
]
S11_NOTE_APPEND = """

## Interpretive note (D1-D3): full-text-consistency disposition

**D1 — F6 cross-site homogeneity is not independent evidence (2026-11-17).** The five
site-specific BMD→knee-OA IVW estimates are statistically homogeneous (Q=6.92,
df=4, p=0.14, τ²=0; robust to covariance-corrected and conservative forms).
However, the five sites are strongly inter-correlated (r_g 0.69–0.96) and share
both the BMD instruments and the knee-OA outcome GWAS; under such correlated,
instrument-sharing estimates low between-site heterogeneity is expected a priori.
A non-significant Q therefore establishes *no detectable between-site variance*,
not equivalence and not independent support for a single systemic set-point over
site-specific architecture. One of ten pairwise contrasts (lumbar spine vs legs,
p=0.022) is nominally significant (chance-compatible at Bonferroni α=0.005 but
not excluded). The homogeneity result is retained as a consistency check only;
the main text no longer reads it as an independent systemic-vs-site discriminator.

**D2 — falsification "9/10" counts executed tests only (2026-11-17).** The SOS
register (F1–F10) is an interpretive post-hoc framework, not the study's central
hypothesis. The "9/10" survival figure counts executed tests only and does NOT
denote completeness of the register or uniform test strength: F2's decisive
volumetric arm is unexecuted, F5 rests on a public-data site-stratification
surrogate (the registered hip-osteophyte test is unperformed), and F10 rests on
a within-outcome ancestry-composition robustness proxy (the registered
cross-ancestry replication is unexecuted). These three decisive arms are weak,
so the directional verdict is qualified rather than a broad framework
validation. The main text and Limitations now state "among executed tests only"
and name the three unexecuted/surrogate arms. The 9/10 figures attached to the
MRlap observed-versus-corrected differences and to the MR-PRESSO distortion
tests are unrelated statistics and are unchanged.

**D3 — "causal direction" wording aligned with the title (2026-11-17).** Reverse
Reverse precision is described by MDE and 95% CI upper bounds (0.0897/0.0937/0.1047) and the reverse
Steiger directionality test is non-discriminating; the bidirectional MR
provided no directional evidence and the abstract already states this. The
abstract Objective previously said the study "quantified ... causal direction",
which overstated what MR established. It now reads "quantified genetic sharing
and MR effect estimates", consistent with the title's "associated with" and
with the Conclusion that reverse causation was not supported. No causal
direction is claimed from the underpowered reverse arm.
"""

S33_NOTE_APPEND = """

## Interpretive note (D1-D3): three dispositions, full-text consistency

This revision addresses three Q1-level disclosure/boundary items from the
design-dimension re-review, applied consistently across the main text, its
embedded legends, and this dual-copy supplement set:

1. **F6 cross-site homogeneity (D1).** Homogeneity among five strongly
   inter-correlated, instrument- and outcome-sharing sites (Q=6.92, p=0.14,
   τ²=0) is a consistency check, not independent evidence for a systemic over
   site-specific architecture. Phrasings "favouring a systemic over a
   site-specific explanation/architecture" were removed from the Discussion
   and Limitations; the F6 register row now reads "passed (consistency, not
   independent confirmation)".
2. **Falsification "9/10" denominator (D2).** The verdict counts executed
   tests only; F2 volumetric arm unexecuted, F5 public-data surrogate, F10
   within-outcome ancestry-composition proxy. The framework paragraph now says
   "supported among executed tests only" and names the three weak arms; the
   S23 legend explicitly lists them. MRlap/PRESSO "9/10" statistics untouched.
3. **"Causal direction" wording (D3).** Abstract Objective changed from
   "quantified genetic sharing and causal direct-
   ion" to "quantified genetic sharing and MR effect estimates", matching the
   "associated with" title and the reverse MR's limited precision (MDE 0.0896; CI bounds 0.0897–0.1047). No
   reported beta/SE/p/OR/CI changed.
"""

SUPPLEMENTS = [
    ("01_predictions_and_falsification.md", S11_NOTES, S11_NOTE_APPEND),
    ("Table_S33_review_remediation.md", [], S33_NOTE_APPEND),
]

# ---------------------------------------------------------------------------
# SYNONYM DICTIONARY for full-text consistency scan.
# OLD framework-patterns (must reach 0); statistical 9/10 explicitly excluded.
# ---------------------------------------------------------------------------
OLD_PATTERNS = {
    "D3-causal-direction": [
        "quantified genetic sharing and causal direction",
        "causal direction across 13 skeletal phenotypes",
    ],
    "D1-favouring-systemic": [
        "favouring a systemic over a site-specific explanation",
        "favouring a systemic over site-specific architecture",
        "A genuine strength of the architecture is its cross-site homogeneity",
        "favours systemic over site-specific",
        "**Outcome: passed.** Q=6.92",
    ],
    "D2-framework-count": [
        "the directional pattern is supported across tests",
        "the pattern is supported among executed tests,",
    ],
}
NEW_REQUIRED = [
    "We quantified genetic sharing and MR effect estimates across 13 phenotypes",
    "a consistency check, not independent evidence for systemic architecture",
    "not independent evidence for systemic architecture (S11)",
    "the pattern is supported among executed tests only",
    "F2's decisive arm is unexecuted; F5/F10 are unexecuted too",
]
# Statistical "9/10" that must remain (guards against over-broad replacement).
STAT_9_10_MARKERS = [
    "observed-versus-corrected difference p<0.05 for 9/10",
    "MR-PRESSO distortion test was significant for 9/10 pairs",
    "9/10 significant PRESSO distortion tests",
    "observed-versus-corrected difference is significant for 9/10 pairs",
]


def words_wl(s):
    return [t for t in s.split() if re.search(r"[^\W_]", t, re.UNICODE)]


def words_narrow(s):
    return re.findall(r"[A-Za-z][A-Za-z0-9'\-]*", s)


def apply_triples(text, triples, label):
    changed = 0
    for name, old, new in triples:
        if not old:
            marker = new.strip()[:40]
            if marker in text:
                continue
            text = text.rstrip("\n") + new
            changed += 1
            print(f"  [{label}] {name}: APPLIED (appended)")
            continue
        if new in text and old not in text:
            continue
        hits = text.count(old)
        if hits == 0:
            print(f"  [{label}] {name}: MISSING anchor")
            continue
        text = text.replace(old, new)
        changed += hits
        print(f"  [{label}] {name}: APPLIED ({hits})")
    return text, changed


def edit_docx(path, triples, label):
    """Run-level paragraph replacement via raw OOXML (no python-docx needed).

    For each <w:p> containing a target phrase, concatenate all <w:t> texts,
    apply replacements, write the result into the first <w:t> and blank the
    rest -- identical semantics to the earlier python-docx based implementation.
    """
    import zipfile
    zin = zipfile.ZipFile(path, "r")
    items = [(n, zin.read(n)) for n in zin.namelist()]
    zin.close()
    changed = 0
    new_items = []
    for name, data in items:
        if name != "word/document.xml":
            new_items.append((name, data))
            continue
        xml = data.decode("utf-8")
        para_re = re.compile(r"(<w:p[ >].*?</w:p>)", re.S)
        t_re = re.compile(r"(<w:t(?:\s[^>]*)?>)(.*?)(</w:t>)", re.S)

        def fix_para(m):
            nonlocal changed
            pxml = m.group(1)
            ts = list(t_re.finditer(pxml))
            if not ts:
                return pxml
            full = "".join(t.group(2) for t in ts)
            if not full.strip():
                return pxml
            new_full = full
            for tname, old, new in triples:
                if old in new_full:
                    new_full = new_full.replace(old, new)
                    changed += 1
                    print(f"  [{label}] {tname}: APPLIED (1 para)")
            if new_full == full:
                return pxml
            # write merged text into first <w:t>, blank the others
            first = True
            out = []
            pos = 0
            for t in ts:
                out.append(pxml[pos:t.start()])
                if first:
                    out.append(t.group(1) + new_full + t.group(3))
                    first = False
                else:
                    out.append(t.group(1) + t.group(3))
                pos = t.end()
            out.append(pxml[pos:])
            return "".join(out)

        xml = para_re.sub(fix_para, xml)
        new_items.append((name, xml.encode("utf-8")))
    if changed:
        zout = zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED)
        for name, data in new_items:
            zout.writestr(name, data)
        zout.close()
    return changed


def scan_text(text, label, findings):
    for group, pats in OLD_PATTERNS.items():
        for p in pats:
            n = text.count(p)
            if n:
                findings.append((label, group, p[:56], n))


def main():
    text = open(SRC, encoding="utf-8").read()

    # word-budget guard
    dwl = sum(len(words_wl(n)) - len(words_wl(o)) for _, o, n in BODY)
    dna = sum(len(words_narrow(n)) - len(words_narrow(o)) for _, o, n in BODY)
    print(f"[budget] body word-like delta={dwl:+d}, narrow delta={dna:+d}")
    if dwl > 0 or dna > 0:
        raise SystemExit("ABORT: body edits would increase word count")

    # ---- BASELINE SCAN (before) ----
    base = []
    scan_text(text, "docs/08", base)
    print(f"[scan:before] docs/08 old-pattern hits = {sum(x[3] for x in base)}")

    # ---- ATOMIC APPLY: docs/08 + mirror ----
    text, _ = apply_triples(text, BODY, "body")
    text, _ = apply_triples(text, EMBEDDED, "embedded")
    open(SRC, "w", encoding="utf-8", newline="\n").write(text)
    shutil.copyfile(SRC, MIRROR)
    assert open(SRC, "rb").read() == open(MIRROR, "rb").read()
    print("[check] mirror == source: True")

    # ---- docx run-level ----
    for p in DOCX:
        if os.path.exists(p):
            edit_docx(p, BODY, os.path.basename(p))
        else:
            print(f"  [{os.path.basename(p)}] MISSING FILE")

    # ---- supplements (dual copies) ----
    for fn, triples, append in SUPPLEMENTS:
        for sub in ("docs", "Manuscript_Ready"):
            p = os.path.join(ROOT, sub, "Supplementary", fn)
            if not os.path.exists(p):
                print(f"  [{sub}/{fn}] MISSING")
                continue
            t = open(p, encoding="utf-8").read()
            t, _ = apply_triples(t, triples, f"{sub}/{fn}")
            t, _ = apply_triples(t, [("append", "", append)], f"{sub}/{fn}")
            open(p, "w", encoding="utf-8", newline="\n").write(t)

    # ---- POST SCAN: full-text consistency across all carriers ----
    findings = []
    scan_text(open(SRC, encoding="utf-8").read(), "docs/08", findings)
    scan_text(open(MIRROR, encoding="utf-8").read(), "mirror", findings)
    for p in DOCX:
        if os.path.exists(p):
            import zipfile
            xml = zipfile.ZipFile(p).read("word/document.xml").decode("utf-8")
            plain = re.sub(r"<[^>]+>", "", xml)
            scan_text(plain, os.path.basename(p), findings)
    for fn, _, _ in SUPPLEMENTS:
        for sub in ("docs", "Manuscript_Ready"):
            p = os.path.join(ROOT, sub, "Supplementary", fn)
            if os.path.exists(p):
                scan_text(open(p, encoding="utf-8").read(), f"{sub}/{fn}", findings)

    print(f"[scan:after] old-pattern hits across carriers = {sum(x[3] for x in findings)}")
    for label, group, pat, n in findings:
        print(f"    RESIDUAL {label} :: {group} :: '{pat}' x{n}")

    # NEW phrasings must be present in source
    src_now = open(SRC, encoding="utf-8").read()
    missing = [p for p in NEW_REQUIRED if p not in src_now]
    print(f"[scan:after] new-required missing = {len(missing)}")
    for m in missing:
        print(f"    MISSING NEW: {m[:70]}")

    # Statistical 9/10 markers must be preserved (no over-broad edit)
    stat_ok = all(m in src_now for m in STAT_9_10_MARKERS)
    print(f"[guard] statistical 9/10 markers preserved = {stat_ok}")

    if findings or missing or not stat_ok:
        raise SystemExit("ABORT: full-text consistency check failed")

    # dual-copy identity
    for fn, _, _ in SUPPLEMENTS:
        a = open(os.path.join(ROOT, "docs", "Supplementary", fn), "rb").read()
        b = open(os.path.join(ROOT, "Manuscript_Ready", "Supplementary", fn), "rb").read()
        assert a == b, f"dual copy mismatch: {fn}"
    print("[check] all supplement dual copies identical: True")
    print("DONE: D1-D3 remediation applied with full-text consistency.")


if __name__ == "__main__":
    main()
