# -*- coding: utf-8 -*-
"""R25 canonical substitutions (derived from code/514_r25_text_remediation.py).

Applied AFTER canon_r25 by the byte-lock gates (465/467/469) so that the
R25 counted-zone prose corrections are recognised as authorised changes.
Only exact strings emitted by code/514 are covered; any other drift still fails.
"""

R26_ABSTRACT_BODY_CANON = [
    ('under random effects 7/10 nominal, 5/10 family-wise confirmed.', 'under random effects 7/10 nominal, 5/10 family-wise (extension-only).'),
    ('(7/10 nominal under random-effects IVW; 5/10 family-wise confirmed)', '(7/10 nominal under random-effects IVW; 5/10 family-wise, extension-only)'),
    ('One genetically indexed bone phenotype protects bone and harms the joint,', 'One genetically indexed bone phenotype shows opposing bone and joint effects,'),
    ('protects against fracture and, on the pleiotropy-aware evidence, raises knee-OA risk', 'tracks lower fracture and, on the pleiotropy-aware evidence, higher knee-OA risk'),
    ('67–91% survives height conditioning; BMI leaves it positive', '67–91% height-independent by estimate; BMI leaves it positive'),
    ('The knee-OA null reflects power: MR-expected knee-OA z is 1.0 at the median locus', 'The knee-OA null is endpoint-split: MR-expected knee-OA z is 1.0 at the median locus'),
    ('the cranial head site — the only non-load-bearing region, whose instruments carry non-skeletal pleiotropy', 'the cranial head site — a non-load-bearing cranial region, whose instruments carry non-skeletal pleiotropy'),
    ('(all ten entered MR; §2.3)', '(all ten entered MR; Methods)'),
    ('must satisfy three assumptions', 'must satisfy 3 assumptions'),
    ('site-specific 95% CIs 1.025–1.188', 'fixed-effect 95% CIs 1.025–1.188'),
    ('These are distinct regression objects and are not inter-convertible by inverse-N scaling', 'These distinct regression objects are not inter-convertible by inverse-N scaling (see S30c)'),
]


def canon_r26(text):
    """Apply the R25 substitutions; a no-op once they have landed."""
    for old, new in R26_ABSTRACT_BODY_CANON:
        if old in text:
            text = text.replace(old, new)
    return text
