#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
code/477 - ROUND-16 (docs/159) independent verification (read-only).

验证 P0/P1/P2 落盘后的全载体一致性，不修改任何文件：
  A 锁定不变量   词数/multiset/149b 锁定串/P6 判决/四载体镜像
  B P0-1         Hardcastle enthesophyte 语义：正文 + 图注 + 图源 + S21 三副本
  C P1-6         Pulit/806,800 归属：正文数字守恒 + S16 双份
  D P1-1         STROBE 生成器 / md 双份 / docx / pdf 四格式同步
  E P1-3         SUBMISSION.md 现稿状态（无陈旧值）
  F P1-4         cover letter 双份 + docx + preprint DOI
  G P1-2/P2-3    Table S11 显式化 + prospective 限定（正文 + S27 双份）
  H 负向自检     对整改前 git HEAD 快照，每个检测器必须 FIRE

Run: python3 code/477_round16_verify.py   (exit 0 = all PASS)
"""
import os, re, sys, glob, zlib, zipfile, hashlib, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(rel): return os.path.join(ROOT, rel)

MD      = P("docs/08_投稿稿_OA_BMD_fracture.md")
MIRROR  = P("Manuscript_Ready/01_Manuscript.md")
DOCX    = [P("submission_package/Manuscript.docx"),
           P("submission_package/Submission_MainText.docx")]
S16     = [P("docs/Supplementary/Table_S16_mvmr_bmi.md"),
           P("Manuscript_Ready/Supplementary/Table_S16_mvmr_bmi.md")]
S27     = [P("docs/Supplementary/Table_S27_hip_oa_replication.md"),
           P("Manuscript_Ready/Supplementary/Table_S27_hip_oa_replication.md")]
STROBE_MD  = [P("docs/Supplementary/STROBE-MR_checklist.md"),
              P("Manuscript_Ready/Supplementary/STROBE-MR_checklist.md")]
STROBE_DOCX = P("docs/Supplementary/STROBE-MR_checklist.docx")
STROBE_PDF  = P("docs/Supplementary/STROBE-MR_checklist.pdf")
STROBE_GEN  = P("code/50_make_strobe_checklist.py")
SUBM    = P("SUBMISSION.md")
COVER   = [P("docs/cover_letter_OAC.md"), P("Manuscript_Ready/02_Cover_letter.md")]
COVER_DOCX = P("submission_package/Cover_Letter.docx")
PREPRINT = P("preprint_package/01_medRxiv_标题页与必填声明.md")
C263    = P("code/263_build_proposed_figs.py")
S21     = [P("Figures_Proposed/FigNEW_C_sos.png"),
           P("Figures_v18_Suppl/SupplFig21_sos_hypothesis.png"),
           P("Manuscript_Ready/Figures/Supplementary/SupplFig21_sos_hypothesis.png")]
S21_PDF = [P("Figures_Proposed/FigNEW_C_sos.pdf"),
           P("Figures_v18_Suppl/SupplFig21_sos_hypothesis.pdf"),
           P("Manuscript_Ready/Figures/Supplementary/SupplFig21_sos_hypothesis.pdf")]
S21_TIF = [P("Figures_Proposed/FigNEW_C_sos.tif"),
           P("Figures_v18_Suppl/SupplFig21_sos_hypothesis.tif")]

PASS = FAIL = 0
def ck(cond, label, extra=""):
    global PASS, FAIL
    if cond: PASS += 1; print("  PASS  " + label)
    else: FAIL += 1; print("  FAIL  " + label + "  " + str(extra))

def read(p): return open(p, encoding="utf-8", errors="replace").read()
def md5(p): return hashlib.md5(open(p, "rb").read()).hexdigest()
def words(s): return len([x for x in s.split() if re.search(r"[^\W_]", x, re.UNICODE)])
def stats_nums(s):
    s = re.sub(r"\bS\d+[A-Za-z]?\b", "", s)
    s = re.sub(r"\b1000G\b", "", s)
    s = re.sub(r"\bF\d+\b", "", s)
    from collections import Counter
    return Counter(re.findall(r"\d+\.?\d*", s))
def body_zone(t):
    ai = t.find("**Objective.**"); ci = t.find("**Conclusions.**", ai)
    tail = t[ci:]; em = re.search(r"\n---", tail)
    ae = ci + (em.start() if em else len(tail))
    leg = t.find("## Figure legends")
    body = "\n".join(l for l in t[ae:leg].splitlines() if not l.strip().startswith("|"))
    return t[ai:ae], body
def docx_text(p):
    z = zipfile.ZipFile(p); xml = z.read("word/document.xml").decode("utf-8", "replace"); z.close()
    return re.sub(r"<[^>]+>", "", xml)
def pdf_text(p):
    """reportlab emits ASCII85Decode + FlateDecode streams with no newline before endstream."""
    import base64
    data = open(p, "rb").read(); chunks = []
    for m in re.finditer(rb"stream\r?\n(.*?)endstream", data, re.S):
        raw = m.group(1).strip()
        try: raw = base64.a85decode(raw, adobe=True)
        except Exception: pass
        try: chunks.append(zlib.decompress(raw).decode("latin-1"))
        except Exception: pass
    # reportlab splits long lines across Tj operators; rejoin them so figure labels stay contiguous.
    s = "\n".join(chunks)
    return re.sub(r"\\?\)\s+Tj\s+T\*\s+\\?\(", " ", s)
def git_pre_remed(rel, marker):
    """Newest revision of rel still carrying marker.

    HEAD alone is insufficient: after the remediation commit, HEAD is the
    post-fix state and every detector would (correctly) stay silent, producing
    false FAILs. Walk history newest-first and take the last pre-remed state.
    """
    rel = rel.replace("\\", "/")
    commits = subprocess.check_output(["git", "rev-list", "HEAD", "--", rel],
                                      cwd=ROOT).decode().split()
    for c in commits:
        r = subprocess.run(["git", "show", c + ":" + rel], cwd=ROOT, capture_output=True)
        if r.returncode != 0: continue
        s = r.stdout.decode("utf-8", "replace")
        if marker in s: return s
    return ""

def main():
    print("=" * 78)
    print("code/477 - ROUND-16 INDEPENDENT VERIFICATION")
    print("=" * 78)

    md = read(MD); mir = read(MIRROR); abs_, body = body_zone(md)
    aw, bw = words(abs_), words(body); nums = stats_nums(md)

    print("\n[A] locked invariants")
    ck(md == mir, "A1 md==mirror byte-identical")
    ck(aw == 344, "A2 abstract 344", aw)
    ck(bw == 3994, "A3 body 3994", bw)
    ck(sum(nums.values()) == 3792, "A4 numeric multiset n=3792 (R21: +16 — P1-1/P1-2 values, P2-1/P2-8 locus names)", sum(nums.values()))
    ck("OR 3.00, 95% CI 1.96–4.58" in md, "A5 149b locked OR string")
    ck("carries an OA OR of 3.00" not in md, "A6 old OA-OR mislabel gone")
    ck("so P6 fails" in md, "A7 P6 verdict kept")
    ck("positive AND ≥ knee" in md, "A8 preregistered P6 criterion kept")
    ck(all("enthesophyte OR 3.00" in docx_text(p) for p in DOCX), "A9 docx P0-1 label")
    ck(all("carries an OA OR of 3.00" not in docx_text(p) for p in DOCX), "A10 docx old label gone")

    print("\n[B] P0-1 Hardcastle semantic + S21 figure")
    ck("high bone mass; enthesophyte OR 3.00, 95% CI 1.96–4.58 [39]" in md, "B1 main-text semantic label")
    ck("for enthesophytes in HBM cases versus controls" in md, "B2 figure-caption semantic label")
    ck(md.count("high bone mass; enthesophyte OR 3.00") == 1
       and md.count("for enthesophytes in HBM cases versus controls") == 1,
       "B3 both semantic labels appear exactly once")
    src = read(C263)
    ck("→ enthesophyte OR 3.00 in HBM vs controls" in src, "B4 figure source new label")
    ck("→ OA OR 3.00" not in src, "B5 figure source old label gone")
    ck(len(set(map(md5, S21))) == 1, "B6 S21 PNG three copies identical", list(map(md5, S21)))
    ck(len(set(map(md5, S21_PDF))) == 1, "B7 S21 PDF three copies identical", list(map(md5, S21_PDF)))
    ck(len(set(map(md5, S21_TIF))) == 1, "B8 S21 TIF copies identical", list(map(md5, S21_TIF)))

    print("\n[C] P1-6 Pulit/806,800 attribution")
    ck("Pulit 2019, N≈806,800" not in md, "C1 old attribution gone in text")
    ck("conditioned on BMI (GIANT–UK Biobank, N≈806,800; Pulit 2019 [26])" in md, "C2 new attribution in text")
    for i, p in enumerate(S16, 1):
        s = read(p)
        ck("Pulit et al. 2019 [26] is a separate WHRadjBMI GWAS with N=694,649" in s,
           f"C2.{i} S16 cites Pulit as separate WHRadjBMI GWAS")
        ck("[38]" not in s, f"C3.{i} S16 stale [38] gone")
        ck("N≈806,800" in s, f"C4.{i} S16 tool-source N retained")
    ck(read(S16[0]) == read(S16[1]), "C5 S16 double copies identical")

    print("\n[D] P1-1 STROBE four-format sync")
    OLD_FIGS = ["Figure 9", "Figures 3-6", "Figure 10", "Figure S11", "<=12% BMD to fracture", "robustness grid"]
    NEW_FIGS = ["Fig. S17", "Figures 2, 4, S2", "Figure 5", "Fig. S20", "6.9% self-reported", "8.4% fracture"]
    for i, p in enumerate(STROBE_MD, 1):
        s = read(p)
        ck(not any(x in s for x in OLD_FIGS), f"D1.{i} STROBE md old refs gone")
        ck(all(x in s for x in NEW_FIGS), f"D2.{i} STROBE md new refs present")
    ck(read(STROBE_MD[0]) == read(STROBE_MD[1]), "D3 STROBE md double copies identical")
    gen = read(STROBE_GEN)
    ck(not any(x in gen for x in OLD_FIGS), "D4 generator old refs gone")
    ck(all(x in gen for x in NEW_FIGS), "D5 generator new refs present")
    for tag, extract, path in [("docx", docx_text, STROBE_DOCX), ("pdf", pdf_text, STROBE_PDF)]:
        s = extract(path)
        ck(not any(x in s for x in OLD_FIGS), f"D6 {tag} old refs gone")
        ck(all(x in s for x in NEW_FIGS), f"D7 {tag} new refs present")

    print("\n[E] P1-3 SUBMISSION.md")
    sub = read(SUBM)
    for label, x in [("body", "3,994 / 4,000"), ("abstract", "344 / 350"),
                     ("refs", "1–50"), ("doi", "23400860"),
                     ("figures", "Figure 1–5"), ("suppl", "S1–S24")]:
        ck(x in sub, "E1 " + label + " current")
    for x in ["2,375", "210 / 250", "1–36", "23400861", "Figure 1–10", "S1–S8"]:
        ck(x not in sub, "E2 stale " + x + " gone")

    print("\n[F] P1-4 cover letter + preprint DOI")
    for i, p in enumerate(COVER, 1):
        s = read(p)
        ck("(§6)" not in s, f"F1.{i} cover stale section gone")
        ck("Strengths and limitations (§4)" in s, f"F2.{i} cover current section")
        ck("F1–F3, F5 and F10 registered as extensions" in s
           and "prospective in the register" not in s, f"F3.{i} cover retrospective prereg tense")
    cv = docx_text(COVER_DOCX)
    ck("Strengths and limitations (§4)" in cv and "(§6)" not in cv, "F4 cover docx section")
    ck("registered as extensions" in cv and "prospective in the register" not in cv,
       "F5 cover docx retrospective prereg tense")
    pr = read(PREPRINT)
    ck("10.5281/zenodo.23400860" in pr and "10.5281/zenodo.23400861" not in pr, "F6 preprint DOI")

    print("\n[G] P1-2 / P2-3")
    ck("systemic architecture (S11)" not in md and "systemic architecture (Table S11)" in md, "G1 Table S11 explicit")
    ck("prospective cross-site test within a retrospectively declared framework" in md, "G2 main-text S27 framing")
    ck("the prospective registered-extension same-pipeline hip estimate" in md, "G3 main-text prospective limit")
    for i, p in enumerate(S27, 1):
        s = read(p)
        ck("within a retrospectively declared framework" in s and "registered-extension" in s,
           f"G4.{i} S27 extension language")
        ck("F1 was pre-registered as a prospective cross-site test of the BMD->OA finding" not in s,
           f"G5.{i} S27 old unqualified phrase gone")
    ck(read(S27[0]) == read(S27[1]), "G6 S27 double copies identical")

    print("\n[H] negative self-test against pre-remediation HEAD")
    old_md = git_pre_remed("docs/08_投稿稿_OA_BMD_fracture.md", "carries an OA OR of 3.00")
    old_c263 = git_pre_remed("code/263_build_proposed_figs.py", "→ OA OR 3.00")
    old_strobe = git_pre_remed("docs/Supplementary/STROBE-MR_checklist.md", "Figure 9")
    old_cover = git_pre_remed("docs/cover_letter_OAC.md", "(§6)")
    old_subm = git_pre_remed("SUBMISSION.md", "2,375")
    old_pre = git_pre_remed("preprint_package/01_medRxiv_标题页与必填声明.md", "23400861")
    old_s27 = git_pre_remed("docs/Supplementary/Table_S27_hip_oa_replication.md",
                            "as a prospective cross-site test of the BMD->OA finding")
    ck("carries an OA OR of 3.00" in old_md and "carries an OA OR of 3.00" not in md, "H1 P0-1 detector fires")
    ck("Pulit 2019, N≈806,800" in old_md and "Pulit 2019, N≈806,800" not in md, "H2 P1-6 detector fires")
    ck("→ OA OR 3.00" in old_c263 and "→ OA OR 3.00" not in src, "H3 figure-label detector fires")
    ck("Figure 9" in old_strobe and "Figure 9" not in read(STROBE_MD[0]), "H4 STROBE detector fires")
    ck("(§6)" in old_cover and "(§6)" not in read(COVER[0]), "H5 cover detector fires")
    ck("2,375" in old_subm and "2,375" not in sub, "H6 SUBMISSION detector fires")
    ck("23400861" in old_pre and "23400861" not in pr, "H7 preprint detector fires")
    ck("as a prospective cross-site test of the BMD->OA finding" in old_s27
       and "as a prospective cross-site test of the BMD->OA finding" not in read(S27[0]),
       "H8 S27 detector fires")

    print("\n" + "=" * 78)
    print(f"VERDICT: {PASS} PASS / {FAIL} FAIL")
    return 0 if FAIL == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
