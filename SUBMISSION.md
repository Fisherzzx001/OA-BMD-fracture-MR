# Submission package — *Osteoarthritis and Cartilage*

This file tracks what is required to submit the manuscript and what has been prepared.
Values reflect the current submitted text.

## Delivery pack — read this before packaging
The uploadable archive is built by `code/150_build_submission_zip.py` → `Submission_Package_2026-10-17.zip`, assembled from `Manuscript_Ready/` + `submission_package/` + `code/output/genetics/`. `submission_package_v16/` is a stale archive kept for provenance: it still contains the retired `Figure 6`–`Figure 10` numbering and must not be uploaded, and the workspace must not be zipped wholesale. All three package directories are excluded from Git by `.gitignore`, so none is part of the deposit.

## Manuscript compliance (verified by `code/148_oac_compliance.py`)
- IMRaD body: **4,000 / 4,000 words** OK
- Abstract: **324 / 350 words** OK
- Highlights: **5 bullets**, each <= 85 characters OK
- References: Vancouver, continuous 1–50 OK
- Display items: Figure 1–5 + Table 1–3 = 8 (OAC cap 8); Graphical Abstract and Supplementary figures S1–S24 supplied separately

## Files ready for upload
| Item | File | Notes |
| --- | --- | --- |
| Manuscript (full text) | `docs/08_投稿稿_OA_BMD_fracture.md` | source of truth; .docx/.pdf rebuilt from it |
| Cover letter | `docs/cover_letter_OAC.md` | fill corresponding-author email at upload |
| STROBE-MR checklist | `docs/Supplementary/STROBE-MR_checklist.docx` (or `.pdf`/`.md`) | 20 main items; 2 sub-items N/A (11c, 17b) |
| Main figures | `Figures/Figure1_rg_heatmap_13`, `Figure2_MR_forest`, `Figure3_causal_network`, `Figure4_MR_scatter`, `Figure5_MRlap_overlap_correction` (`.png` + `.pdf`) | 5 main figures, exact stems |
| Graphical Abstract | `Figures/GraphicalAbstract.png` (+ `.pdf`) | |
| Supplementary figures | `Figures_v18_Suppl/SupplFig1`–`SupplFig24` (`.png`, with `.pdf`/`.tif` alongside) | S1–S24; assembled copies in `Manuscript_Ready/Figures/Supplementary/` |
| Supplementary tables | `docs/Supplementary/Table_S*.md` | S8, S9, S12–S17, S25–S37 (S18–S24 retired); mirrored under `Manuscript_Ready/Supplementary/` |
| CRediT author contributions | `docs/08` Author contributions table | |
| Analysis code + outputs | public GitHub repo + Zenodo concept DOI | reproducibility material |

## Pre-submission status
1. **Public GitHub repository** — DONE: <https://github.com/Fisherzzx001/OA-BMD-fracture-MR>.
2. **Zenodo DOI** — DONE: concept DOI `10.5281/zenodo.23400860` (<https://doi.org/10.5281/zenodo.23400860>), minted via the GitHub–Zenodo integration; resolves to the latest archived release.
3. **Data availability backfill** — DONE: real repository URL and DOI are in `docs/08`, the cover letter and the medRxiv title page. Revisions after the v2.8 archive snapshot are reflected in the repository and submitted text, not retroactively in the deposit.
4. **Preregistration** — DONE: the authors' independent preregistration archived in the same Zenodo deposit; OSF mirror at <https://doi.org/10.17605/OSF.IO/CSMP7>.
5. **Release v2.9** — PENDING: requires separate authorisation and a `.zenodo.json` version bump before publishing.
