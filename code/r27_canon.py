# -*- coding: utf-8 -*-
"""R26 canonical substitutions (derived from code/517 / 518 / 519).

Applied AFTER canon_r26 by the byte-lock gates (465/467/469) so that the R26
delivery-layer trace cleanup and the P1-3 per-arm rewording are recognised as
authorised counted-zone changes.  Only exact strings emitted by the three R26
scripts are covered; any other drift still fails.
"""

R27_BODY_CANON = [
    # P1-3 -- the three-in-one "unexecuted" clause contradicted the per-arm
    # S11 register (F5 = public-data surrogate; F10 = executed proxy).
    # Word-neutral: -2 ("in brief,") +2 ("volumetric arm ... surrogate").
    ('S11; in brief, the pattern is supported among executed tests only',
     'S11; the pattern is supported among executed tests only'),
    ("F2's decisive arm is unexecuted; F5/F10 are unexecuted too.",
     "F2's volumetric arm and F10 are unexecuted; F5 is a surrogate."),
    # P1-1 -- internal audit identifiers stripped from counted text.
    ('*Adjudication of the negative intercepts (N7).*',
     '*Adjudication of the negative intercepts.*'),
    ('overlap (Table S14) remains (N8).', 'overlap (Table S14) remains.'),
    ('## Supplementary Table S36. Independent-locus audit of GW-significant knee-OA SNPs (N11)',
     '## Supplementary Table S36. Independent-locus audit of GW-significant knee-OA SNPs'),
    ('independent knee-OA SNPs (N11): PLINK clumping',
     'independent knee-OA SNPs: PLINK clumping'),
    # P1-1 -- self-referential "this audit" removed from counted text.
    ('No reported β/SE/p/OR/CI was changed by this audit.',
     'No reported β/SE/p/OR/CI is affected.'),
    # P1-1 -- repository paths replaced by public cross-references.
    ('machine-readable Markdown/CSV in the submission repository (`docs/Supplementary/`).',
     'machine-readable Markdown/CSV in the Supplementary Material.'),
    ('honest boundaries (docs/Supplementary/Table_S30_ldsc_site_rg.md).',
     'honest boundaries (Table S30).'),
    ('explicitly remaining unexecuted (`docs/Supplementary/Table_S32_f10_ancestry_proxy.md`).',
     'explicitly remaining unexecuted (Table S32).'),
    # P2-6 -- Supplementary table range must include S37.
    ('supplementary tables S8–S17, S25–S36 and the STROBE-MR checklist',
     'supplementary tables S8–S17, S25–S37 and the STROBE-MR checklist'),
    # P2-7 -- the S23 legend must use association wording, matching Figure 2.
    ('operationalised as areal BMD, which protects the whole bone yet raises knee-OA risk at the joint',
     'operationalised as areal BMD, which tracks lower fracture risk yet higher knee-OA risk at the joint'),
    # P2-2 -- the MRlap 6/10 rule is now stated rather than implied.
    ('were p<0.05 for 6/10 pairs, three falling below the SE floor',
     'were p<0.05 for 6/10 pairs, excluding three below the SE floor'),
    ('nominally significant at 6/10 pairs, three below the SE bound (c).',
     'nominally significant at 6/10 pairs, excluding three below the SE bound (c).'),
    # P2-5 -- the ~4x10^6 requirement is scoped to the strongest locus.
    ('and genome-wide significance needs ~4×10⁶ participants (S8).',
     'and genome-wide significance at the strongest locus needs ~4×10⁶ participants (S8).'),
]


def canon_r27(text):
    """Apply the R26 substitutions; a no-op once they have landed."""
    for old, new in R27_BODY_CANON:
        if old in text:
            text = text.replace(old, new)
    return text
