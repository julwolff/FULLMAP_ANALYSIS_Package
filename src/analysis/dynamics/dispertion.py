#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Compute all unique Ti-Ti pair distances for every trajectory frame,
with periodic boundary conditions (minimum-image convention).

Output columns:
frame  time  atom1_index  atom2_index  distance_A
Atom indices are zero-based MDAnalysis indices.
"""

import numpy as np
from MDAnalysis.lib.distances import self_distance_array


def dispertion_distances(
        u,
        selection,
        output_file="dispertion_distances.dat",
        verbose=True):
    """Calculate all unique pairwise distances for the selected atoms."""
    atoms = u.select_atoms(selection)

    if len(atoms) < 2:
        raise ValueError(
            f"Selection {selection!r} contains {len(atoms)} atom(s); "
            "at least two are required."
        )

    n_pairs = len(atoms) * (len(atoms) - 1) // 2
    n_frames = len(u.trajectory)

    if verbose:
        print("========================================")
        print(f" {selection} PAIR DISTANCES")
        print("========================================")
        print(f"Selection  : {selection}")
        print(f"Ti atoms   : {len(atoms)}")
        print(f"Pairs/frame: {n_pairs}")
        print(f"Frames     : {n_frames}")

    # Pair order matches self_distance_array:
    # (0,1), (0,2), ..., (N-2,N-1).
    local_i, local_j = np.triu_indices(len(atoms), k=1)
    global_i = atoms.indices[local_i]
    global_j = atoms.indices[local_j]

    all_rows = []

    for iframe, ts in enumerate(u.trajectory):
        distances = self_distance_array(
            atoms.positions,
            box=ts.dimensions
        )

        time = float(ts.time) if ts.time is not None else float("nan")

        frame_rows = np.column_stack((
            np.full(n_pairs, iframe, dtype=int),
            np.full(n_pairs, time),
            global_i,
            global_j,
            distances
        ))
        all_rows.append(frame_rows)

        if verbose and (
            iframe == 0
            or (iframe + 1) % max(1, n_frames // 10) == 0
            or iframe == n_frames - 1
        ):
            print(f"Processed frame {iframe + 1}/{n_frames}")

    rows = np.vstack(all_rows)

    np.savetxt(
        output_file,
        rows,
        fmt=["%d", "%.6f", "%d", "%d", "%.6f"],
        header="frame time atom1_index atom2_index distance_A"
    )

    if verbose:
        print(f"Saved: {output_file}")
        print("========================================")

    return rows


if __name__ == "__main__":
    print(
        "Import compute_ti_ti_distances(u, ...) from your analysis workflow "
        "and pass it an MDAnalysis Universe."
    )
