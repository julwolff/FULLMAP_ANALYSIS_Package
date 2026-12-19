#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import numpy as np
from collections import Counter

from MDAnalysis.analysis import distances


def compute_coordination(
        u,
        center_selection="Mn",
        neighbor_selection="O",
        cutoff=2.5):
    """
    Compute coordination numbers over an MD trajectory.

    Two analyses are performed:

    1. Temporal evolution:
       Average coordination number of center atoms at each frame.
       Output: coord_Mn.dat

    2. Global distribution:
       Distribution of individual coordination numbers for all
       center atoms over all trajectory frames.
       Output: Mn_coordination_distribution.dat

    Parameters
    ----------
    u : MDAnalysis.Universe
        Universe containing the trajectory.

    center_selection : str
        Atom selection for center atoms (e.g. "Mn").

    neighbor_selection : str
        Atom selection for neighboring atoms (e.g. "O").

    cutoff : float
        Distance cutoff in Angstrom.

    Returns
    -------
    coordination : np.ndarray
        Average coordination number at each frame.
    """

    print("Computing coordination...")

    centers = u.select_atoms(center_selection)
    neighbors = u.select_atoms(neighbor_selection)

    if len(centers) == 0:
        raise ValueError(
            f"No atoms found for selection: {center_selection}"
        )

    if len(neighbors) == 0:
        raise ValueError(
            f"No atoms found for selection: {neighbor_selection}"
        )

    # Average coordination number at each frame
    coordination = []

    # Store individual coordination numbers across all frames
    all_coordination_numbers = []

    n_frames = len(u.trajectory)

    for frame_index, ts in enumerate(u.trajectory):

        # Calculate distances between all centers and all neighbors
        d = distances.distance_array(
            centers.positions,
            neighbors.positions,
            box=u.dimensions
        )

        # Individual coordination number of each center atom
        cn_per_center = np.sum(
            d < cutoff,
            axis=1
        )

        # Average coordination number for this frame
        cn_average = np.mean(cn_per_center)

        coordination.append(cn_average)

        # Add individual CN values to the global distribution
        all_coordination_numbers.extend(
            cn_per_center.astype(int)
        )

        if (frame_index + 1) % 100 == 0 or frame_index + 1 == n_frames:
            print(
                f"Processed frame {frame_index + 1}/{n_frames}"
            )

    coordination = np.array(coordination)

    # --------------------------------------------------
    # 1. Save temporal evolution
    # --------------------------------------------------

    time = np.arange(len(coordination))

    np.savetxt(
        "coord_Mn.dat",
        np.column_stack([time, coordination]),
        header="Frame Average_Coordination",
        fmt=["%d", "%.6f"]
    )

    print(
        f"Saved coord_Mn.dat ({len(coordination)} frames)"
    )

    # --------------------------------------------------
    # 2. Compute and save global coordination distribution
    # --------------------------------------------------

    counts = Counter(all_coordination_numbers)

    coordination_numbers = np.array(
        sorted(counts.keys()),
        dtype=int
    )

    occurrences = np.array(
        [counts[cn] for cn in coordination_numbers],
        dtype=int
    )

    total_observations = occurrences.sum()

    percentages = (
        100.0 * occurrences / total_observations
    )

    distribution = np.column_stack([
        coordination_numbers,
        occurrences,
        percentages
    ])

    np.savetxt(
        "Mn_coordination_distribution.dat",
        distribution,
        header=(
            "Coordination_Number "
            "Occurrences "
            "Percentage"
        ),
        fmt=["%d", "%d", "%.6f"]
    )

    print(
        "Saved Mn_coordination_distribution.dat"
    )

    print(
        f"Total individual coordination observations: "
        f"{total_observations}"
    )

    print(
        f"Number of distinct coordination numbers: "
        f"{len(coordination_numbers)}"
    )

    return coordination