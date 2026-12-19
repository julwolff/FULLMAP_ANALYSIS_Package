#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Nov 30 11:44:15 2026

@author: jwjules
"""

import numpy as np

from MDAnalysis.analysis import distances


def compute_coordination_z(
        u,
        center_selection="Mn",
        neighbor_selection="O",
        cutoff=2.5,
        n_groups=5):

    """
    Compute coordination numbers as a function of time,
    separating center atoms into groups according to their
    initial Z coordinates.

    Output:
        coord_Mn_z.dat

    Columns:
        Time
        Group_1
        Group_2
        ...
        Group_n

    Groups are defined using the initial Z positions of
    center atoms and remain fixed throughout the trajectory.
    """

    print("Computing coordination according to Z...")

    centers = u.select_atoms(center_selection)
    neighbors = u.select_atoms(neighbor_selection)

    if len(centers) == 0:
        raise ValueError("No center atoms found.")

    if len(neighbors) == 0:
        raise ValueError("No neighbor atoms found.")

    # --------------------------------------------------
    # Define groups according to initial Z coordinates
    # --------------------------------------------------

    z_initial = centers.positions[:, 2].copy()

    z_min = np.min(z_initial)
    z_max = np.max(z_initial)

    z_edges = np.linspace(
        z_min,
        z_max,
        n_groups + 1
    )

    # Assign each center atom to a group
    group_indices = np.digitize(
        z_initial,
        z_edges[1:-1]
    )

    groups = [
        np.where(group_indices == i)[0]
        for i in range(n_groups)
    ]

    print("\nZ groups:")

    for i, group in enumerate(groups):

        print(
            f"Group {i+1}: "
            f"{z_edges[i]:.3f} - {z_edges[i+1]:.3f} Å "
            f"({len(group)} atoms)"
        )

    # --------------------------------------------------
    # Temporal coordination
    # --------------------------------------------------

    n_frames = len(u.trajectory)

    coordination = np.zeros(
        (n_frames, n_groups)
    )

    time = np.zeros(n_frames)

    for frame_index, ts in enumerate(u.trajectory):

        time[frame_index] = ts.time

        # Distance matrix
        d = distances.distance_array(
            centers.positions,
            neighbors.positions,
            box=u.dimensions
        )

        # Coordination of every center atom
        cn_per_center = np.sum(
            d < cutoff,
            axis=1
        )

        # Average coordination for each Z group
        for i, group in enumerate(groups):

            if len(group) > 0:

                coordination[frame_index, i] = np.mean(
                    cn_per_center[group]
                )

            else:

                coordination[frame_index, i] = np.nan

        if (frame_index + 1) % 100 == 0 or frame_index + 1 == n_frames:

            print(
                f"Processed frame {frame_index + 1}/{n_frames}"
            )

    # --------------------------------------------------
    # Save results
    # --------------------------------------------------

    output = np.column_stack([
        time,
        coordination
    ])

    header = "Time " + " ".join(
        [f"Group_{i+1}" for i in range(n_groups)]
    )

    np.savetxt(
        "coord_Mn_z.dat",
        output,
        header=header,
        fmt="%.6f"
    )

    print("\nSaved coord_Mn_z.dat")

    return coordination