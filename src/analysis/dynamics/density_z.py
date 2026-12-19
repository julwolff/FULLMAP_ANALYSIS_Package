#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Nov 25 14:07:44 2026

@author: jwjules
"""

"""
Density profile analysis module.

Produces:
    density_z_evolution.dat

Format:
    z rho_0-1000 rho_1000-2000 ...
"""

import numpy as np


def compute_density_z_segments(
        u,
        selection,
        n_segments=1,
        nbins=200,
        z_range=None,
        output_file="density_z_evolution.dat"):
    """
    Compute atomic density profiles along Z by splitting
    the trajectory into several time segments.

    Parameters
    ----------
    u : MDAnalysis.Universe

    selection : str
        Atom selection (e.g. "type 1", "name O").

    n_segments : int
        Number of temporal trajectory segments.

    nbins : int
        Number of spatial bins along Z.

    z_range : tuple or None
        Z range in Å. If None, uses the simulation box.

    output_file : str
        Output filename.

    Returns
    -------
    z : ndarray
        Bin centers.

    density_values : list
        Density profiles for each segment (atoms/Å³).

    labels : list
        Labels associated with each segment.
    """

    print("")
    print("========================================")
    print(" DENSITY Z EVOLUTION ANALYSIS")
    print("========================================")

    group = u.select_atoms(selection)

    print(f"Selection : {selection} ({len(group)} atoms)")

    n_frames = len(u.trajectory)

    print(f"Frames    : {n_frames}")
    print(f"Segments  : {n_segments}")
    print(f"Bins      : {nbins}")

    if n_segments < 1 or n_segments > n_frames:
        raise ValueError("n_segments must be between 1 and n_frames.")

    if nbins < 1:
        raise ValueError("nbins must be >= 1.")

    # Determine Z range
    if z_range is None:
        u.trajectory[0]
        z_min = 0.0
        z_max = u.dimensions[2]
    else:
        z_min, z_max = z_range

    if z_max <= z_min:
        raise ValueError("Invalid z_range.")

    z_edges = np.linspace(z_min, z_max, nbins + 1)
    z = 0.5 * (z_edges[:-1] + z_edges[1:])

    dz = z_edges[1] - z_edges[0]

    density_values = []
    labels = []

    # Split trajectory into temporal segments
    frame_indices = np.array_split(
        np.arange(n_frames),
        n_segments
    )

    for iseg, frames in enumerate(frame_indices):

        start = frames[0]
        stop = frames[-1] + 1

        print("")
        print(
            f"[SEGMENT {iseg+1}/{n_segments}] "
            f"frames {start} -> {stop}"
        )

        density_sum = np.zeros(nbins)
        n_used = 0

        for iframe in frames:

            ts = u.trajectory[iframe]

            positions_z = group.positions[:, 2]

            counts, _ = np.histogram(
                positions_z,
                bins=z_edges
            )

            # Volume of each spatial bin
            lx, ly = ts.dimensions[0], ts.dimensions[1]
            bin_volume = lx * ly * dz

            density_sum += counts / bin_volume

            n_used += 1

        density = density_sum / n_used

        density_values.append(density)

        labels.append(f"{start}-{stop}")

    # Save results
    density_matrix = np.column_stack(
        [z] + density_values
    )

    header = (
        "z "
        + " ".join(
            [f"rho_{label}" for label in labels]
        )
        + " (atoms/Angstrom^3)"
    )

    np.savetxt(
        output_file,
        density_matrix,
        header=header
    )

    print("")
    print(f"Saved: {output_file}")
    print("========================================")
    print("")

    return z, density_values, labels


def compute_density_z(
        u,
        selection,
        nbins=200,
        z_range=None,
        output_file="density_z.dat"):
    """
    Standard atomic density profile over the whole trajectory.

    Output:
        density_z.dat

    Columns:
        z  rho(z)
    """

    z, density_values, _ = compute_density_z_segments(
        u=u,
        selection=selection,
        n_segments=1,
        nbins=nbins,
        z_range=z_range,
        output_file=output_file
    )

    return z, density_values[0]
