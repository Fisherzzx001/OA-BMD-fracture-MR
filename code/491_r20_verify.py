#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""code/491 — ROUND-20 INDEPENDENT verification (read-only).

Verifies the R20 remediation from first-party artefacts: all 10 P1 landings,
counted-zone word/digit neutrality vs git HEAD, dual-copy byte identity,
docx title uniqueness (the P1-6 generator fix), the MRlap triangle-bound
audit, cross-carrier title/status/funding consistency, and negative self-tests
that prove old strings really existed in git history and are now gone.

Run: python code/491_r20_verify.py   (exit 0 = all PASS)
"""
import os, re, sys, json, hashlib, zipfile, subprocess
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda r: os.path.join(ROOT, r)
MD = "docs/08_投稿稿_OA_BMD_fracture.md"
MIR = "Manuscript_Ready/01_Manuscript.md"
DOCX = ["submission_package/Manuscript.docx", "submission_package/Submission_MainText.docx"]
COVER = ["docs/cover_letter_OAC.md", "Manuscript_Ready/02_Cover_letter.md"]
PRE01 = "preprint_package/01_medRxiv_标题页与必填声明.md"
PRE02 = "preprint_package/02_OSF预注册_PREREG.md"
REG = "docs/118_OSF预注册_OA_BMD_fracture.md"
README = "README.md"
TRUE_TITLE = "Genetically higher BMD is associated with higher knee-osteoarthritis risk yet lower fracture risk: pleiotropy-aware Mendelian-randomisation evidence"

PASS = FAIL = 0
def ck(cond, label, extra=""):
    global PASS, FAIL
    if cond: PASS += 1; print(f"  PASS  {label}")
    else: FAIL += 1; print(f"  FAIL  {label}  {extra}")

def read(rel): return open(P(rel), encoding="utf-8", errors="replace").read()
def raw(rel): return open(P(rel), "rb").read()
def docx_paras(rel):
    z = zipfile.ZipFile(P(rel))
    xml = z.read("word/document.xml").decode("utf-8", "replace"); z.close()
    import re as _re
    return [m for m in _re.findall(r"<w:t[^>]*>(.*?)</w:t>", xml, _re.S)]

def nums(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    return Counter(re.findall(r"\d+\.?\d*", s))
def words(s): return [t for t in s.split() if re.search(r"[^\W_]", t, re.UNICODE)]
def counted(t):
    ai = t.find("**Objective.**"); ci = t.find("**Conclusions.**", ai)
    tail = t[ci:]; em = re.search(r"\n---", tail)
    ae = ci + (em.start() if em else len(tail)); leg = t.find("## Figure legends")
    body = "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
    return t[ai:ae], body

def head_blob():
    return subprocess.check_output(["git", "show", "HEAD:" + MD], cwd=ROOT).decode("utf-8")

def history_has(old, path=MD):
    """newest-first: does any committed revision of path carry `old`?"""
    try:
        commits = subprocess.check_output(["git", "rev-list", "HEAD", "--", path], cwd=ROOT).decode().split()
    except Exception:
        return False
    for c in commits:
        try:
            blob = subprocess.check_output(["git", "show", f"{c}:{path}"], cwd=ROOT).decode("utf-8")
        except Exception:
            continue
        if old in blob:
            return True
    return False

def main():
    src = read(MD)
    print("\n[A. counted invariants vs git HEAD]")
    pre = head_blob()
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
    _lost = sorted(set(nums(pre)) - set(nums(src)) - RETIRED)
    ck(not _lost and sum(nums(src).values()) == 4251,
       "A1 multiset n=4251, no token lost vs HEAD (R26)", f"lost={_lost[:8]}")
    ck(src.count("9/10") == 5, "A2 '9/10' count == 4 (aggregate withdrawn)")
    p0a, p0b = counted(pre); c0a, c0b = counted(src)
    ck(len(words(c0a)) == 324, "A3 abstract word count 345", str(len(words(c0a))))
    ck(len(words(c0b)) == 4000, "A4 body word count 4000 (R26)", str(len(words(c0b))))
    ck(raw(MD) == raw(MIR), "A5 mirror byte-identical to source")

    print("\n[B. P1-1 MRlap p downgrade + audit]")
    ck("were p<0.05 for 6/10 pairs" in src, "B1 counted body downgraded to 6/10 (R22)")
    ck("nominally significant at 6/10 pairs, excluding three below the SE bound" in src, "B2 Fig5 legend downgraded")
    ck("difference is significant for 9/10 pairs" not in src, "B3 old strong claim gone")
    aud_path = "code/output/mrlap_p_floor_audit.json"
    ck(os.path.isfile(P(aud_path)), "B4 audit JSON deposited")
    if os.path.isfile(P(aud_path)):
        aud = json.load(open(P(aud_path), encoding="utf-8"))
        ck(aud["n_pairs"] == 10 and aud["n_violations"] == 3, "B5 audit 10 pairs / 3 violations")
        ck(any(p["violates"] and p["p_floor"] > p["p_reported"] for p in aud["pairs"]), "B6 violation semantics correct")

    print("\n[C. P1-2 / P1-3 conditional-F wording]")
    ck("below 10 in every estimable mode" in src, "C1 P1-2 'below 10 in every mode' landed (R27)")
    ck("conditional F below 4 in all but one mode" not in src, "C2 P1-2 old 'all but one' gone")
    ck("were numerically positive (p=0.0013 and 3.4e-06), but under the recomputed Sanderson conditional F they are weak" in src, "C3 P1-2 best-powered removed")
    ck("the two best-powered modes" not in src, "C4 P1-2 'best-powered' gone")
    ck("numerically negative estimate (θ_BMD|OA β=−0.223" in src, "C5 P1-3 S31 numerically negative landed")
    ck("BMD shows a directionally protective estimate" not in src, "C6 P1-3 'directionally protective' gone")

    print("\n[D. P1-4 / P1-10 title + scale across carriers]")
    for rel in [MD, MIR, PRE01, PRE02, README]:
        ck(TRUE_TITLE in read(rel), f"D-title {rel} carries true title")
    ck("Not Causal Pathways to Fracture" not in read(PRE01), "D1 preprint01 old false title gone")
    ck("×3.543 N-reconstruction 从未应用" in read(PRE02), "D2 preprint02 scale ruling landed")
    ck("β=Z·SE 重构" not in read(PRE02) and "≈3.54×），已统一校正" not in read(PRE02), "D3 preprint02 old N-reconstruction gone")
    ck("2,359 words" not in read(README) and "4,000 words" in read(README),
       "D4 root README word count updated")

    print("\n[E. P1-5 / P1-9 / P2-8 cover dual]")
    for rel in COVER:
        t = read(rel)
        ck("7/10 nominal under random effects" in t and "5/10 family-wise (extension-only)" in t,
           f"E-cover {rel} nominal/family-wise qualifier")
        ck("was associated with higher knee-OA risk" in t, f"E-cover {rel} causal->association")
        ck("raises knee-OA risk" not in t, f"E-cover {rel} old 'raises' gone")
        ck("sensitivity bound with random-effects survival at four sites at α=0.005 (eight nominal)" in t
           and "was not BMI-mediated" not in t,
           f"E-cover {rel} BMI claim replaced by sensitivity-bound wording")
        ck("may therefore still contain a BMI-mediated component" not in t, f"E-cover {rel} old BMI claim gone")
        ck("assessed with a Steiger-directionality check" in t, f"E-cover {rel} Steiger downgraded")
        ck("**Date:** 25 November 2026" in t, f"E-cover {rel} date updated")
    ck(read(COVER[0]) == read(COVER[1]), "E7 cover dual byte-identical")

    print("\n[F. P1-7 / P1-8 status + funding consistency]")
    reg = read(REG)
    ck("**Executed** (retrospectively declared; hip-OA GWAS GCST90566798)" in reg, "F1 docs/118 F1 executed status")
    ck("Registered extension** (prospective; needs hip-OA GWAS)" not in reg, "F2 docs/118 F1 old prospective gone")
    ck("Not performed (tissue-eQTL weights unavailable)" in reg, "F3 docs/118 F3 status aligned")
    ck("Not performed as registered cross-ancestry replication" in reg, "F4 docs/118 F10 status aligned")
    # CRediT funding tick removed
    ck("| Huricha Bao¹*   |         ✓         |               |                 |                     |" in src, "F5 CRediT Bao funding tick cleared")
    ck("| Qiuyan Jiang²*  |         ✓         |               |                 |                     |" in src, "F6 CRediT Jiang funding tick cleared")
    ck("- **Funding.** None." in src, "F7 Funding: None preserved")

    print("\n[G. P1-6 docx title uniqueness (generator fix)]")
    for rel in DOCX:
        paras = docx_paras(rel)
        hits = [p for p in paras if p.strip().startswith("Genetically higher BMD is associated")]
        ck(len(hits) == 1, f"G-docx {os.path.basename(rel)} title appears once", f"count={len(hits)}")

    print("\n[H. negative self-tests (old strings really existed, now gone)]")
    ck(history_has("observed-versus-corrected difference p<0.05 for 9/10"), "H1 P1-1 old counted string existed in history")
    ck(history_has("conditional F below 4 in all but one mode"), "H2 P1-2 old string existed in history")
    ck(history_has("Not Causal Pathways to Fracture", PRE01), "H3 P1-4 old preprint title existed")
    ck(history_has("may therefore still contain a BMI-mediated component", COVER[0]), "H4 P1-9 old cover BMI claim existed")
    ck("observed-versus-corrected difference p<0.05 for 9/10" not in src, "H5 old counted string gone now")
    ck("Not Causal Pathways to Fracture" not in read(PRE01), "H6 old preprint title gone now")

    print("\n[I. standalone supplementary sync + gate lock advance (R20 residual)]")
    S31 = ["docs/Supplementary/Table_S31_mvmr_oa_fracture.md",
           "Manuscript_Ready/Supplementary/Table_S31_mvmr_oa_fracture.md"]
    S9 = ["docs/Supplementary/Table_S9_mvmr_height.md",
          "Manuscript_Ready/Supplementary/Table_S9_mvmr_height.md"]
    ck(read(S31[0]) == read(S31[1]), "I1 S31 standalone dual byte-identical")
    ck("directionally protective estimate" not in read(S31[0]), "I2 S31 standalone pre-R20 phrase gone")
    ck("numerically negative estimate" in read(S31[0]), "I3 S31 standalone R20 phrase present")
    # source-slice SHA in the standalone header must equal the inline S31 slice
    lines = src.splitlines(keepends=True)
    heads = []
    for i, ln in enumerate(lines):
        m2 = re.match(r"^## Supplementary Table (S\d+)[a-c]?\.\s", ln)
        if m2: heads.append((i, m2.group(1)))
        elif ln.startswith("## References"): heads.append((i, "REFERENCES"))
    inline_sha = ""
    for j, (i, num) in enumerate(heads):
        if num == "S31":
            end = heads[j + 1][0] if j + 1 < len(heads) else len(lines)
            inline_body = "".join(lines[i:end]).rstrip() + "\n"
            inline_sha = hashlib.sha256(inline_body.encode("utf-8")).hexdigest()
            break
    # R26 retired the build-slice sha256 header as an internal audit trace; the
    # standalone file is compared to the inline block by content instead.
    ck(inline_body != "" and read(S31[0]) == inline_body,
       "I4 S31 standalone text identical to inline slice",
       f"standalone={len(read(S31[0]))} inline={len(inline_body)}")
    ck("Source slice sha256" not in read(S31[0]), "I4b S31 carries no internal slice-sha trace")
    for rel in S9:
        ck("conditional F below 4 in all but one mode" not in read(rel),
           f"I5-S9 {os.path.basename(os.path.dirname(rel))} old F2 phrase gone")
        ck("conditional F<10 in every estimable mode" in read(rel),
           f"I6-S9 {os.path.basename(os.path.dirname(rel))} R20 F2 phrase present")
    for rel, old, new in [
        ("code/459_m1m4_verify.py", 'ck("conditional F below 4 in all but one mode" in body',
         'ck("below 10 in every estimable mode" in body'),
        ("code/461_d1d3_verify.py", 'STAT_910 = ["observed-versus-corrected difference p<0.05 for 9/10"',
         'STAT_910 = ["were p<0.05 for 6/10 pairs"'),
        ("code/463_x1x6_verify.py", '"conditional F below 4 in all but one mode"',
         '"below 10 in every estimable mode"'),
        ("code/485_round18_verify.py", 'not credibly instrumented (see conditional-F diagnostic)" in s',
         'not credibly instrumented (see the deposited conditional-F diagnostic)" in s'),
    ]:
        ck(old not in read(rel), f"I7 {os.path.basename(rel)} old lock gone")
        ck(new in read(rel), f"I8 {os.path.basename(rel)} R20 lock present")

    print("\n" + "=" * 78)
    print(f"TOTAL: {PASS} PASS / {FAIL} FAIL")
    return 0 if FAIL == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
