"""Brief supervisor introduction, reviewed against the JCU profile on 9 Dec 2026.

The embedded display portrait was prepared from the public JCU profile photo:
https://portfolio.jcu.edu.au/api/photos/JCU45775
"""
from .portrait_data import PORTRAIT_DATA_URI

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

def portrait_data_uri():
    """Return the small, self-contained photo for any deployment path."""
    return PORTRAIT_DATA_URI
