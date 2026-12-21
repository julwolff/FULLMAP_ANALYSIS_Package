#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Per-structure analysis switches.

These flags are read by src/analysis.py.

    True  -> run the corresponding analysis.
    False -> skip the corresponding analysis.

The switches are independent: enabling one analysis does not automatically
enable its dependencies or its averaging step. Averaging is configured
separately in config/averaging_selection.py.

The FUTURE ANALYSES flags are placeholders. Enabling one currently only
prints a "not yet implemented" message; it does not perform an analysis.
"""

# ==========================================================
# THERMODYNAMICS
# ==========================================================

# Extract energy data from log.lammps.
RUN_ENERGY = True

# ==========================================================
# DYNAMICS
# ==========================================================

# Mean-squared displacement (MSD); diffusion data are derived by this routine.
RUN_MSD = False

# Species density profiles along the z axis.
RUN_DENSITY_Z = True

# ==========================================================
# STRUCTURE
# ==========================================================

# Radial distribution function, evaluated over trajectory segments.
RUN_RDF = False

# Cumulative radial distribution function.
RUN_RDF_CUMUL = False

# Mn-centred coordination analysis.
RUN_COORDINATION = False

# Octahedral distortion analysis around Mn.
RUN_DISTORTION = False

# XRD patterns over trajectory windows.
RUN_XRD = False

# Local composition analysis.
RUN_LCA = False

# Atom-to-atom dispersion analysis.
# The historical spelling "DISPERTION" is retained for compatibility.
RUN_DISPERTION = False

# Coordination profiles along the z axis.
RUN_COORDINATION_Z = False

# ==========================================================
# SITE ANALYSIS
# ==========================================================

# Assign atoms to crystallographic sites along the trajectory.
RUN_SITE_ASSIGNMENT = False

# ==========================================================
# FUTURE ANALYSES (NOT IMPLEMENTED)
# ==========================================================

RUN_VOLUME = False

RUN_COLLECTIVE_DIFFUSION = False

RUN_DIFFUSION_NETWORK = False
