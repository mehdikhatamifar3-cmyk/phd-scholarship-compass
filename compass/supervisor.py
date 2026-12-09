"""Brief supervisor introduction, reviewed against the JCU profile on 9 Dec 2026.

The unmodified portrait in static/ is from the same public JCU profile:
https://portfolio.jcu.edu.au/api/photos/JCU45775
"""
from .candidate import NAME, EMAIL, PROFILE

ROLE = 'Senior Lecturer in Mechanical Engineering'
UNIVERSITY = 'James Cook University'
BIO = (
    'I combine CFD, finite element modelling, heat transfer and physics-informed AI '
    'to study practical engineering problems. My aim is to build reliable models '
    'that help with design, optimisation and decisions. I welcome conversations '
    'with prospective research students who can connect their interests and '
    'experience to a useful engineering question.'
)
RESEARCH_THEMES = (
    'CFD & ventilation',
    'FEM & structural resilience',
    'Thermal management & energy',
    'Physics-informed AI',
    'Digital twins & surrogate models',
    'Agriculture & aquaculture',
)

def portrait_url(base_path=''):
    """Serve the bundled photo without putting image bytes into every rerun."""
    return '/' + '/'.join(part for part in (base_path.strip('/'), 'app/static/mehdi_khatamifar.png') if part)
