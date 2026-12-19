#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Dec  4 12:52:11 2026

@author: jwjules
"""

import numpy as np


def average_density(file_list, output_file):

    matrices = [
        np.atleast_2d(np.loadtxt(f))
        for f in file_list
    ]

    # Check number of columns
    if len({m.shape[1] for m in matrices}) != 1:
        raise ValueError("All matrices must have the same number of columns.")

    # Use shortest matrix as reference
    min_rows = min(m.shape[0] for m in matrices)

    # Truncate all matrices to the shortest length
    matrices = [m[:min_rows, :] for m in matrices]

    # Average every cell
    mean = np.mean(np.stack(matrices), axis=0)

    # Save result
    np.savetxt(output_file, mean, fmt="%.6f")

    print(f"Saved average matrix: {output_file} ({min_rows} rows, {len(matrices)} structures)")

    return mean