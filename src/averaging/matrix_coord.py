#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Nov 30 15:04:04 2026

@author: jwjules
"""



import numpy as np


def average_matrix_coord(file_list, output_file):

    matrices = [
        np.atleast_2d(np.loadtxt(f))
        for f in file_list
    ]

    # Check number of columns
    n_columns = {m.shape[1] for m in matrices}

    if len(n_columns) != 1:
        raise ValueError("All matrices must have the same number of columns.")

    # Use the shortest matrix as reference
    min_rows = min(m.shape[0] for m in matrices)

    matrices = [
        m[:min_rows, :]
        for m in matrices
    ]

    # Stack matrices
    stack = np.stack(matrices)

    # Preserve time column
    time = stack[0, :, 0]

    # Check time consistency
    for i in range(1, len(matrices)):
        if not np.allclose(time, stack[i, :, 0]):
            raise ValueError(
                f"Time columns differ between files 0 and {i}."
            )

    # Average remaining columns
    mean = np.mean(stack[:, :, 1:], axis=0)

    result = np.column_stack([time, mean])

    # Save result
    header = "Time " + " ".join(
        [f"Group_{i+1}" for i in range(mean.shape[1])]
    )

    np.savetxt(
        output_file,
        result,
        header=header,
        fmt="%.6f"
    )

    print(
        f"Saved average matrix: {output_file} "
        f"({min_rows} rows, {len(matrices)} structures)"
    )

    return result