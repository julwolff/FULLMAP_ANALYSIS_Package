#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Cumulative RDF analysis module.

Produces:
    rdf_cumulative.dat

Format:
    r  g_0-1000  g_0-2000 ...
"""

import numpy as np
from MDAnalysis.analysis.rdf import InterRDF


def compute_rdf_cumulative(
        u,
        sel1,
        sel2,
        n_segments=10,
        nbins=200,
        r_range=(0.0, 8.0),
        output_file="rdf_cumulative.dat"):
    """
    Compute cumulative RDFs from the beginning of the trajectory.

    Each RDF includes all frames from frame 0 to the end of
    the corresponding segment.

    Parameters
    ----------
    u : MDAnalysis.Universe
        Molecular dynamics system and trajectory.

    sel1, sel2 : str
        Atom selections.

    n_segments : int
        Number of cumulative sampling points.

    nbins : int
        Number of RDF bins.

    r_range : tuple
        RDF range in Å.

    output_file : str
        Output filename.

    Returns
    -------
    r : ndarray
        Distance grid.

    rdf_values : list
        Cumulative RDF arrays.

    labels : list
        Labels associated with each cumulative RDF.
    """

    print("")
    print("========================================")
    print(" CUMULATIVE RDF ANALYSIS")
    print("========================================")

    group1 = u.select_atoms(sel1)
    group2 = u.select_atoms(sel2)

    if len(group1) == 0 or len(group2) == 0:
        raise ValueError("At least one atom selection is empty.")

    n_frames = len(u.trajectory)

    if n_frames == 0:
        raise ValueError("The trajectory contains no frames.")

    if not 1 <= n_segments <= n_frames:
        raise ValueError(
            "n_segments must be between 1 and the number of frames."
        )

    print(f"Selection 1 : {sel1} ({len(group1)} atoms)")
    print(f"Selection 2 : {sel2} ({len(group2)} atoms)")
    print(f"Frames      : {n_frames}")
    print(f"Segments    : {n_segments}")
    print(f"Bins        : {nbins}")
    print(f"Range (Å)   : {r_range}")

    # Define cumulative endpoints.
    endpoints = np.linspace(
        1,
        n_frames,
        n_segments,
        dtype=int
    )

    # Remove duplicate endpoints if necessary.
    endpoints = np.unique(endpoints)

    rdf_values = []
    labels = []
    r = None

    for iseg, stop in enumerate(endpoints, start=1):

        print(
            f"\n[CUMULATIVE {iseg}/{len(endpoints)}] "
            f"frames 0 -> {stop}"
        )

        rdf = InterRDF(
            group1,
            group2,
            nbins=nbins,
            range=r_range
        )

        # stop is exclusive: includes frames 0 through stop - 1.
        rdf.run(start=0, stop=int(stop))

        if r is None:
            r = rdf.results.bins.copy()

        rdf_values.append(rdf.results.rdf.copy())
        labels.append(f"0-{stop}")

    # Assemble output matrix.
    rdf_matrix = np.column_stack([r] + rdf_values)

    header = "r " + " ".join(
        f"g_{label}" for label in labels
    )

    np.savetxt(
        output_file,
        rdf_matrix,
        header=header
    )

    print(f"\nSaved: {output_file}")
    print("========================================\n")

    return r, rdf_values, labels
