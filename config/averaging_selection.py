#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Analysis selection.

False  -> run analysis
False -> skip analysis
"""

AVERAGING = {

    "msd_Li": True,
    "msd_Mn": True,
    "msd_O": True,

    "rdf_evolution": False,
    
    "coord_Mn": False,

    "distortion": False,
    
    "dispertion": False,

    "energy": True,

    "diffusion": False,

    "site_occupancy": False,

    "matrix_jumps": False,

    "residence_time": False,

    "xrd": False,
    
    "count_sites_change" : False,
    
    "LCA": False,
    
    "coord_distrib":False,
    
    "coord_matrix":True,
    
    "density" : True
}
