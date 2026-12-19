#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Main analysis driver.

All parameters are stored in:

    config/analysis_config.py

All analysis switches are stored in:

    config/analysis_selection.py
"""


import MDAnalysis as mda
import numpy as np


from config.analysis_config import *
from config.analysis_selection import *

from src.analysis.dynamics import *
from src.analysis.structure import *
from src.analysis.thermodynamics import *
from src.analysis.sites import *

# ==========================================================
# LOAD TRAJECTORY
# ==========================================================

print("")
print("==================================================")
print(" LOADING TRAJECTORY")
print("==================================================")

u = mda.Universe(
    TOPOLOGY_FILE,
    TRAJ_FILE_NAME,
    atom_style="id type x y z",
    format="LAMMPSDUMP"
)

n_frames = len(u.trajectory)

time = np.arange(n_frames) * TIMESTEP

print(f"Trajectory : {TRAJ_FILE_NAME}")
print(f"Topology   : {TOPOLOGY_FILE}")
print(f"Frames     : {n_frames}")



# ==========================================================
# ENERGY
# ==========================================================

if RUN_ENERGY:

    print("")
    print("==================================================")
    print(" ENERGY")
    print("==================================================")

    extract_energy_from_log(
        logfile=LOG_FILE,
    )

# ==========================================================
# MSD + DIFFUSION
# ==========================================================

if RUN_MSD:

    print("")
    print("==================================================")
    print(" MSD + DIFFUSION")
    print("==================================================")

    run_msd_analysis(
        u,
        time,
        {
            "Li": TYPE_LI,
            "Mn": TYPE_MN,
            "O": TYPE_O
        }
    )

if RUN_DISPERTION:
    
    
    print("")
    print("==================================================")
    print(" DISPERTION")
    print("==================================================")
    
    dispertion_distances(
            u,
            dispertion_atom,
            output_file="dispertion_distances.dat",
            verbose=True)
# ==========================================================
# RDF
# ==========================================================

if RUN_RDF:

    print("")
    print("==================================================")
    print(" RDF")
    print("==================================================")

    compute_rdf_segments(
        u,
        TYPE_MN,
        TYPE_MN,
        nbins = 100,
        r_range=(0.0, 10),
        n_segments=RDF_SEGMENTS
    )
    
if RUN_RDF_CUMUL:
    
    print("")
    print("==================================================")
    print(" RDF CUMUL")
    print("==================================================")

    compute_rdf_cumulative(
        u,
        TYPE_MN,
        TYPE_MN,
        n_segments=RDF_SEGMENTS
    )
    

# ==========================================================
# COORDINATION
# ==========================================================

if RUN_COORDINATION:

    print("")
    print("==================================================")
    print(" COORDINATION")
    print("==================================================")

    compute_coordination(
        u,
        center_selection=TYPE_MN,
        neighbor_selection=TYPE_MN,
        cutoff=CUTOFF_MNO
    )

# ==========================================================
# DISTORTION
# ==========================================================

if RUN_DISTORTION:

    print("")
    print("==================================================")
    print(" DISTORTION")
    print("==================================================")

    compute_distortion(
        u,
        center_selection=TYPE_MN,
        oxygen_selection=TYPE_O,
        cutoff=CUTOFF_MNO
    )
    
# ==========================================================
# SITE ASSIGNMENT
# ==========================================================

if RUN_SITE_ASSIGNMENT:
    
    


    print("")
    print("==================================================")
    print(" SITE ASSIGNMENT")
    print("==================================================")
    


    
    assign_sites_trajectory(
        u,
        sites_file="sites.dat"
    )


# ==========================================================
# XRD
# ==========================================================

if RUN_XRD:

    print("")
    print("==================================================")
    print(" XRD")
    print("==================================================")

    compute_xrd_series(
            u,
            wavelength="CuKa",
            twotheta_min=10,
            twotheta_max=90,
            n_xrd=6,
            xrd_window_fraction=0.01)
    





# =============================================================================
# LOCAL COMPOSITION ANALYSIS
# =============================================================================

if RUN_LCA:

    print("")
    print("==================================================")
    print(" LCA")
    print("==================================================")


    local_composition_analysis(
        u,
        box_size,
        5000,
        TYPE_TO_ELEMENT,
        "LCA.dat",
        seed=None,
        debug=False,
        debug_every=100,
        frame = "last"
    )
    

# =============================================================================
# DENSITY ACCORDING TO AXE Z
# =============================================================================
    
if RUN_DENSITY_Z:
    
    print("")
    print("==================================================")
    print(" RUN DENSITY along z (axis)")
    print("==================================================")
    
    
    # PLOT O


    compute_density_z_segments(
    u,
    selection="type 1",
    n_segments=4,
    nbins=800,
    output_file="density_Li_evolution.dat"
)
    
    compute_density_z_segments(
    u,
    selection="type 2",
    n_segments=4,
    nbins=800,
    output_file="density_Mn_evolution.dat"
)
    
    compute_density_z_segments(
    u,
    selection="type 3",
    n_segments=4,
    nbins=800,
    output_file="density_O_evolution.dat"
)
    
if RUN_COORDINATION_Z:
    
    print("")
    print("==================================================")
    print(" RUN Coordinations along z (axis)")
    print("==================================================")
    
    
    compute_coordination_z(
            u,
            center_selection="type 2",
            neighbor_selection="type 3",
            cutoff=2.5,
            n_groups=5)
    

# ==========================================================
# FUTURE ANALYSES (NOT FUNCTIONNAL)
# ==========================================================

if RUN_VOLUME:

    print("")
    print("Volume analysis not yet implemented")

if RUN_COLLECTIVE_DIFFUSION:

    print("")
    print("Collective diffusion not yet implemented")

if RUN_DIFFUSION_NETWORK:

    print("")
    print("Diffusion network not yet implemented")

# ==========================================================
# DONE
# ==========================================================

print("")
print("==================================================")
print(" ANALYSIS COMPLETE")
print("==================================================")
print("")
