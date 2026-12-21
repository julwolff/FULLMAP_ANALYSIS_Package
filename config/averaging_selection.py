#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Averaging switches for per-structure analysis outputs.

Each entry controls whether the corresponding output is aggregated across
the structures selected by AVERAGE_STRUC in config/analysis_config.py.

    True  -> attempt to average the output.
    False -> skip averaging the output.

These flags do not launch the underlying per-structure analysis. Enable the
matching RUN_* flag in config/analysis_selection.py as well, otherwise the
expected input files may not be produced.

Keys correspond to output basenames (without the .dat extension), except
where a specialised averaging routine reads a related output file.
"""

AVERAGING = {
    # Mean-squared displacement outputs
    "msd_Li": True,
    "msd_Mn": True,
    "msd_O": True,

    # Structural properties
    "rdf_evolution": False,
    "coord_Mn": False,
    "distortion": False,

    # Dispersion (legacy spelling retained in output names)
    "dispertion": False,

    # Thermodynamics
    "energy": True,

    # Transport and site statistics
    "diffusion": False,
    "site_occupancy": False,
    "matrix_jumps": False,
    "residence_time": False,
    "count_sites_change": False,

    # Diffraction and local composition
    "xrd": False,
    "LCA": False,

    # Coordination and density profiles
    "coord_distrib": False,
    "coord_matrix": True,
    "density": True,
}
