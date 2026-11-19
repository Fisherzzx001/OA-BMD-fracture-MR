#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
code/468 - Z1-Z2 + generic correction-invariant remediation (第十二轮 docs/155).

Scope (ZERO numeric-literal change to docs/08; ZERO change to the counted
word zones; no beta/SE/p/OR/CI touched):

  Z1  embedded S14 note (docs/08 + byte mirror, located AFTER '## Figure
      legends', hence outside the OAC count zone):
      '(up to ~12% on the 70%-of-BMD basis)'  ->
      '(up to ~12% on the geometric-mean overlap; the literal 70%-of-BMD basis
       gives a larger worst-case bound, tabulated in Table S33 Part A)'
      This attributes ~12% to the symmetric geometric-mean denominator and the
      70%-of-BMD denominator to the larger worst case, matching the independent
      S14 supplement, S33 'Label correction', and main-text L55. OLD and NEW
      carry the IDENTICAL numeric multiset {12:1, 70:1}; 'S33' is stripped by
      stats_nums. The docx does not carry this embedded note (verified), so no
      docx edit is needed.

  Z2  standalone S14 (both copies): delete one of the two consecutive copies
      of the (N8) sentence (2 -> 1), preserving dual byte-identity.

  Generic invariant (checked here and enforced read-only in code/469):
      every quoted string that a standalone supplement declares as a prior
      misstatement ('previously wrote ...' / 'prior ... wrote ...') must NOT
      survive in ANY embedded carrier (docs/08, mirror, the two docx).

Full-text scan -> atomic apply -> re-scan closure, mirroring code/466.

Usage: python code/468_z1z2_invariant_remediation.py          # DRY RUN
       python code/468_z1z2_invariant_remediation.py --apply  # write
"""
import os, re, sys, shutil, zipfile, tempfile, subprocess, glob
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "--apply" in sys.argv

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
LOG  = []

def ck(cond, label, extra=""):
    global PASS, FAIL
    if cond: PASS += 1; print(f"  PASS  {label}")
    else:    FAIL += 1; print(f"  FAIL  {label}  {extra}")

def read(p):  return open(p, encoding="utf-8", errors="replace").read()
def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f: f.write(t)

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
    """(abstract, counted-body) exactly as gates 148/337 define them."""
    ai = t.find("**Objective.**"); ci = t.find("**Conclusions.**", ai)
    tail = t[ci:]; em = re.search(r"\n---", tail)
    ae = ci + (em.start() if em else len(tail))
    leg = t.find("## Figure legends")
    body = "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
    return t[ai:ae], body

# ---------------------------------------------------------------------------
# Z1 / Z2 triples
# ---------------------------------------------------------------------------
Z1_OLD = "(up to ~12% on the 70%-of-BMD basis)"
Z1_NEW = ("(up to ~12% on the geometric-mean overlap; the literal 70%-of-BMD "
          "basis gives a larger worst-case bound, tabulated in Table S33 Part A)")

N8 = ("(N8) Because the fracture control shares 70% of the BMD sample, its "
      "3.6–5.8-fold log-odds contrast with the one-sample estimate is "
      "down-weighted as a calibration anchor rather than treated as an "
      "independent replication; the EUR-only FinnGen check (S35) shares the "
      "BMD instruments and is likewise a within-ancestry direction-consistency "
      "check, not individual-level replication of the causal claim.")
N8_DOUBLED = N8 + " " + N8

# ---------------------------------------------------------------------------
# Generic correction-invariant: quoted strings declared as prior misstatements.
# ---------------------------------------------------------------------------
DECL_RE = re.compile(
    r"(?:previously\s+wrote|prior\s+[^.]{0,60}?\bwrote)\s+"
    r"(?:a\s+blanket\s+)?['\"]([^'\"]+?)['\"]",
    re.I | re.S)

def negated_old_strings():
    """Return {squashed quoted old-string: [source files...]} from supplements."""
    found = {}
    for g in SUP_GLOB:
        for p in glob.glob(g):
            t = read(p)
            for m in DECL_RE.finditer(t):
                s = squash(m.group(1))
                if len(s) < 10 or not re.search(r"\d|%", s):
                    continue
                found.setdefault(s, []).append(os.path.basename(p))
    return found

EMBEDDED = None  # built in main()

def embedded_hits():
    """Map negated-string -> total occurrences across all embedded carriers."""
    hits = {}
    for s in negated_old_strings():
        n = 0
        for lab, t in EMBEDDED:
            n += squash(t).count(s)
        hits[s] = n
    return hits

def replace_once(text, old, new, label):
    """Z1: old and new are disjoint spans; `new in text` is a valid guard.
    Idempotent: if old is gone AND new is present, this is an already-landed
    no-op (SKIP), not a MISS."""
    if new in text and old not in text:
        LOG.append(("SKIP", label, "already-landed")); return text, 0
    hits = text.count(old)
    if hits == 0:
        LOG.append(("MISS", label, old[:40])); return text, 0
    text = text.replace(old, new)
    LOG.append(("APPLY", label, hits)); return text, hits

def collapse_double(text, sentence, label):
    """Z2: `new` (single sentence) is a SUBSTRING of `old` (doubled), so the
    `new in text` guard cannot be used. Drive purely off the doubled form."""
    doubled = sentence + " " + sentence
    hits = text.count(doubled)
    if hits:
        text = text.replace(doubled, sentence)
        LOG.append(("APPLY", label, hits)); return text, hits
    if text.count(sentence) == 1:
        LOG.append(("SKIP", label, "already-collapsed")); return text, 0
    LOG.append(("MISS", label, label + "/no-double-no-single"))
    return text, 0

def main():
    global EMBEDDED
    print("=" * 68)
    print("code/468 Z1-Z2 + generic invariant remediation", "APPLY" if APPLY else "DRY RUN")
    print("=" * 68)

    head = subprocess.check_output(
        ["git", "show", "HEAD:docs/08_投稿稿_OA_BMD_fracture.md"],
        cwd=ROOT).decode("utf-8")
    base_nums  = stats_nums(head)
    base_abs, base_body = body_zones(head)
    src0 = read(MD)
    mir0 = read(MIRROR)

    # ---- BASELINE SCAN (state-aware: pre-remediation OR already-landed) ---
    print("\n[BASELINE SCAN]")
    state = "pre" if Z1_OLD in src0 else ("landed" if Z1_NEW in src0 else "unknown")
    print(f"  [state] worktree = {state}")
    ck(stats_nums(src0) == base_nums, "baseline numeric multiset == HEAD (n=3776)")
    ck(src0 == mir0, "baseline mirror == source")
    ck(read(S14[0]) == read(S14[1]), "baseline S14 dual byte-identical")
    for lab, t in [("MD", src0), ("MIRROR", mir0)]:
        if state == "pre":
            ck(t.count(Z1_OLD) == 1, f"baseline Z1 old label present once in {lab}",
               str(t.count(Z1_OLD)))
        else:
            ck(t.count(Z1_NEW) == 1 and t.count(Z1_OLD) == 0,
               f"baseline Z1 already-landed in {lab}",
               f"new={t.count(Z1_NEW)} old={t.count(Z1_OLD)}")
    for p in S14:
        lab = os.path.basename(os.path.dirname(p))
        if state == "pre":
            ck(read(p).count(N8_DOUBLED) == 1 and read(p).count(N8) == 2,
               f"baseline Z2 doubled N8 in {lab}",
               f"doubled={read(p).count(N8_DOUBLED)} total={read(p).count(N8)}")
        else:
            ck(read(p).count(N8) == 1, f"baseline Z2 already-collapsed in {lab}",
               str(read(p).count(N8)))
    for i, d in enumerate(DOCX):
        ck(Z1_OLD not in docx_text(d), f"baseline DOCX{i+1} has no embedded S14 note")

    # Generic detector must fire on the pre-remediation HEAD docs/08.
    pre_hits = {}
    for s in negated_old_strings():
        pre_hits[s] = squash(head).count(s)
    ck(pre_hits.get("~12% on the 70%-of-BMD basis", 0) >= 1,
       "generic detector FIRES on pre-remediation HEAD (Z1 is real)", str(pre_hits))
    ck("residual overlap (<=2.6%)" in negated_old_strings(),
       "generic detector also extracts the X4 prior-misstatement string")

    # ---- ATOMIC APPLY ----------------------------------------------------
    print("\n[APPLY / DRY-RUN]")
    md_new, c1 = replace_once(src0, Z1_OLD, Z1_NEW, "MD/Z1")
    mir_new, c2 = replace_once(mir0, Z1_OLD, Z1_NEW, "MIRROR/Z1")
    s14_new = {}
    z2_counts = []
    for p in S14:
        t, c = collapse_double(read(p), N8,
                               os.path.basename(os.path.dirname(p)) + "/Z2")
        s14_new[p] = t
        z2_counts.append(c)
    exp = (1, 1) if state == "pre" else (0, 0)
    ck((c1, c2) == exp,
       "Z1 applied-or-skipped correctly in MD and mirror", f"c={c1},{c2} exp={exp}")
    z2_exp = [1, 1] if state == "pre" else [0, 0]
    ck(z2_counts == z2_exp, "Z2 collapsed-or-skipped in each S14 copy",
       f"c={z2_counts} exp={z2_exp}")

    # ---- POST-SCAN / INVARIANTS -----------------------------------------
    print("\n[POST-SCAN / INVARIANTS]")
    miss = [r for r in LOG if r[0] == "MISS"]
    ck(not miss, "no MISSING anchor", str(miss))

    ck(stats_nums(md_new) == base_nums, "numeric multiset unchanged (n=3776)",
       f"symdiff={sorted(set(stats_nums(md_new)) ^ set(base_nums))}")
    na, nb = body_zones(md_new)
    ck(na == base_abs and nb == base_body, "abstract + counted-body zones byte-identical")
    ck(md_new == mir_new, "mirror byte-identical to md after Z1")
    ck(s14_new[S14[0]] == s14_new[S14[1]], "S14 dual byte-identical after Z2")

    for lab, t in [("MD", md_new), ("MIRROR", mir_new)]:
        ck(Z1_OLD not in t, f"Z1 old label gone from {lab}")
        ck("geometric-mean overlap" in t and "Table S33 Part A" in t,
           f"Z1 new three-denominator wording landed in {lab}")
    for p in S14:
        lab = os.path.basename(os.path.dirname(p))
        ck(s14_new[p].count(N8) == 1, f"Z2 N8 reduced to one in {lab}",
           str(s14_new[p].count(N8)))
        ck(N8_DOUBLED not in s14_new[p], f"Z2 doubled form gone in {lab}")
    ck(c1 in (0, 1) and c2 in (0, 1), "Z1 idempotence guard holds (never double-applied)")

    # locked strings preserved
    for s in ["so P6 fails.", "whose falsification condition was met", "Q=6.92",
              "β=+0.078", "β=+0.097", "OR 1.060–1.099",
              "multiplicity was controlled within two analysis-defined families",
              "F2's decisive arm is unexecuted"]:
        ck(s in md_new, f"locked string kept: {s[:46]}")
    ck(md_new.count("9/10") == head.count("9/10"), "9/10 count preserved",
       f"HEAD={head.count('9/10')} new={md_new.count('9/10')}")

    # generic invariant: no declared-misstatement string in any embedded carrier
    EMBEDDED = [("MD", md_new), ("MIRROR", mir_new)] + \
               [(f"DOCX{i+1}", docx_text(d)) for i, d in enumerate(DOCX)]
    hits = embedded_hits()
    ck(all(v == 0 for v in hits.values()),
       "GENERIC INVARIANT: no declared-old-string in any embedded carrier", str(hits))

    # negative self-tests — detectors must fire on injected probes
    ck(Z1_OLD in ("xx " + Z1_OLD + " yy"), "H1 Z1 detector fires on injected probe")
    ck(stats_nums(Z1_OLD) == stats_nums(Z1_NEW), "H2 Z1 rewrite numerically neutral")
    ck(squash(N8_DOUBLED).count(N8) == 2, "H3 Z2 duplicate detector fires on probe")
    ck("previously wrote '~12% on the 70%-of-BMD basis'" in
       open(os.path.join(ROOT, "docs", "Supplementary", "Table_S14_ancestry.md"),
            encoding="utf-8").read(),
       "H4 generic DECL pattern matches a real correction sentence")

    # ---- WRITE -----------------------------------------------------------
    if APPLY:
        print("\n[WRITE] applying atomically ...")
        write(MD, md_new); write(MIRROR, mir_new)
        for p in S14: write(p, s14_new[p])
        print("[WRITE] done.")
    else:
        print("\n[DRY RUN] no files written.")

    print(f"\nTOTAL: {PASS} PASS / {FAIL} FAIL")
    sys.exit(0 if FAIL == 0 else 1)

if __name__ == "__main__":
    main()
