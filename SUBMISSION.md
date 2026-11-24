# Submission package — *Osteoarthritis and Cartilage*

This file tracks what is required to submit the manuscript and what has been prepared.
Values reflect the current submitted text (after the round-18 remediation).

## Manuscript compliance (verified by `code/148_oac_compliance.py`)
- IMRaD body: **3,994 / 4,000 words** OK
- Abstract: **344 / 350 words** OK
- Highlights: **5 bullets**, each <= 85 characters OK
- References: Vancouver, continuous 1–50 OK
- Display items: Figure 1–5; Supplementary figures S1–S24

## Files ready for upload
| Item | File | Notes |
| --- | --- | --- |
| Manuscript (full text) | `docs/08_投稿稿_OA_BMD_fracture.md` | source of truth; .docx/.pdf rebuilt from it |
| Cover letter | `docs/cover_letter_OAC.md` | fill corresponding-author email at upload |
| STROBE-MR checklist | `docs/Supplementary/STROBE-MR_checklist.docx` (or `.pdf`/`.md`) | 20 main items; 2 sub-items N/A (11c, 17b) |
| Main figures | `Figures/Figure1.png` ... `Figure5.png` (+ `.pdf`) | 5 main figures |
| Graphical Abstract | `Figures/GraphicalAbstract.png` (+ `.pdf`) | |
| Supplementary figures | `Figures_v18_Suppl/SupplFig*.png` and `Figures/SupplFig*.png` | S1–S24; see Data availability for the authoritative deposit |
| Supplementary tables | `docs/Supplementary/*.md` | S9–S34; mirrored under `Manuscript_Ready/Supplementary/` |
| CRediT author contributions | `docs/08` Author contributions table | |
| Analysis code + outputs | public GitHub repo + Zenodo concept DOI | reproducibility material |

## Pre-submission status
1. **Public GitHub repository** — DONE: <https://github.com/Fisherzzx001/OA-BMD-fracture-MR>.
2. **Zenodo DOI** — DONE: concept DOI `10.5281/zenodo.23400860` (<https://doi.org/10.5281/zenodo.23400860>), minted via the GitHub–Zenodo integration; resolves to the latest archived release.
3. **Data availability backfill** — DONE: real repository URL and DOI are in `docs/08`, the cover letter and the medRxiv title page. Revisions after the v2.8 archive snapshot are reflected in the repository and submitted text, not retroactively in the deposit.
4. **Preregistration** — DONE: `docs/118_OSF预注册_OA_BMD_fracture.md` archived in the same Zenodo deposit; OSF mirror at <https://doi.org/10.17605/OSF.IO/CSMP7>.
5. **Release v2.9** — PENDING: requires separate authorisation and a `.zenodo.json` version bump before publishing.
