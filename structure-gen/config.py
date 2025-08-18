#!/usr/bin/env python3

# Strain parameters for all metals
# The following is an example of the strain parameters for all metals
# You can modify the strain parameters for each metal to generate different structures
STRAIN_PARAMS = {
    'Fe': [0.0, 0.0, 0.0],
    'Cr': [-0.017, 0.039, -0.008],
    'Mn': [-0.018, 0.040, -0.009],
    'Co': [-0.021, 0.043, -0.012],
    'Ni': [-0.022, 0.044, -0.013],
    'Cu': [-0.020, 0.042, -0.011],
    'Zn': [-0.021, 0.043, -0.012],
    'Mo': [-0.027, 0.050, -0.016],
    'Ru': [-0.026, 0.049, -0.015],
    'Rh': [-0.025, 0.048, -0.015],
    'Pd': [-0.023, 0.045, -0.014],
    'Ag': [-0.022, 0.044, -0.013],
    'Cd': [-0.021, 0.043, -0.012],
    'W':  [-0.029, 0.052, -0.018],
    'Re': [-0.028, 0.051, -0.017],
    'Os': [-0.028, 0.051, -0.017],
    'Ir': [-0.024, 0.047, -0.015],
    'Pt': [-0.027, 0.050, -0.016],
    'Au': [-0.025, 0.048, -0.015],
    'Al': [-0.016, 0.038, -0.007]
}

# Available metals
METALS = [
    'Cr', 'Mn', 'Fe', 'Co', 'Ni', 'Cu', 'Zn',
    'Mo', 'Ru', 'Rh', 'Pd', 'Ag', 'Cd',
    'W', 'Re', 'Os', 'Ir', 'Pt', 'Au', 'Al'
]

# Adsorption sites
TOP_SITES = [30, 31, 14, 15, 29, 28, 13, 12, 62, 63, 46, 47, 61, 60, 45, 44]

HOLLOW_REFS = {
    30: {'type': 'atoms', 'refs': [30, 29, 31]},
    31: {'type': 'relative', 'position': [1.287, -0.775, -0.388]},
    14: {'type': 'atoms', 'refs': [13, 14, 15]},
    15: {'type': 'relative', 'position': [1.287, -0.775, -0.388]},
    29: {'type': 'relative', 'position': [1.287, -0.775, -0.388]},
    28: {'type': 'atoms', 'refs': [28, 63, 13]},
    13: {'type': 'relative', 'position': [1.287, -0.775, -0.388]},
    12: {'type': 'relative', 'position': [1.287, -0.775, -0.388]},
    62: {'type': 'atoms', 'refs': [62, 61, 63]},
    63: {'type': 'relative', 'position': [1.287, -0.775, -0.388]},
    46: {'type': 'atoms', 'refs': [45, 46, 47]},
    47: {'type': 'relative', 'position': [1.287, -0.775, -0.388]},
    61: {'type': 'relative', 'position': [1.287, -0.775, -0.388]},
    60: {'type': 'relative', 'position': [1.287, -0.775, -0.388]},
    45: {'type': 'relative', 'position': [1.287, -0.775, -0.388]},
    44: {'type': 'relative', 'position': [1.287, -0.775, -0.388]}
}

ADSORBATES = {
    0: 'clean',
    1: 'O',
    2: 'OH',
    3: 'H'
}

SITE_TYPES = {
    1: 'top',
    2: 'hollow'
}
