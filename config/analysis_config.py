#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# ==========================================================
# PATHS
# ==========================================================

WORK_DIR = "./Synth"
SUB_WORK_DIR = [
    "1-100-Term-1",
    "1-100-Term-2",
    "2-010",
    "3-001-Term-1",
    "3-001-Term-2",
]
TRAJ_DIR = "./PROD"

DESTINATION_DIR = "TRAJ"

TRAJ_FILE_NAME = "traj.lammpstrj"
TOPOLOGY_FILE = "in.data"
LOG_FILE = "log.lammps"
REFERENCE_CIF = "structure.cif"

# ==========================================================
# WORKFLOW
# ==========================================================

# Number of Structure_* folders analysed simultaneously.
MAX_PARALLEL_STRUCTURES = 5

# Inclusive range of structures used for averaging.
# Example: (1, 5) averages Structure_1 through Structure_5.
# Set to None to average all available Structure_* folders.
AVERAGE_STRUC = (1, 5)

# ==========================================================
# SPECIES
# ==========================================================

TYPE_LI = "type 1"
TYPE_MN = "type 2"
TYPE_O = "type 3"

TYPE_TO_ELEMENT = {
    "type 1": "Li",
    "type 2": "Mn",
    "type 3": "O",
}

# ==========================================================
# TIME
# ==========================================================

TIMESTEP = 0.002

# ==========================================================
# ENERGY
# ==========================================================

STEP_MIN = 10000
STEP_MAX = 2010000

# ==========================================================
# RDF
# ==========================================================

RDF_SEGMENTS = 5

# ==========================================================
# COORDINATION
# ==========================================================

CUTOFF_MNO = 4

# ==========================================================
# XRD
# ==========================================================

WAVELENGTH = "CuKa"
TWOTHETA_MIN = 10
TWOTHETA_MAX = 90

dump_fraction = 0.02
n_xrd = 6
xrd_window_fraction = 0.02

# ==========================================================
# SITE ANALYSIS
# ==========================================================

SITE_RADIUS = 1.5  # Å
matrix_atom_type = ["Li", "Mn"]

# ==========================================================
# LOCAL COMPOSITION ANALYSIS
# ==========================================================

box_size = 5

# ==========================================================
# DISPERSION
# ==========================================================

dispertion_atom = "type 2"
