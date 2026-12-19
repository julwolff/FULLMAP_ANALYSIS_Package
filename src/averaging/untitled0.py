#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Oct 26 16:35:09 2026

@author: jwjules
"""

#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import numpy as np


def average_dispertion(
        file_list,
        output_file="avg_dispertion.dat",
        bins=100):

    all_distances = []

    # Collect all distances from all files
    for filename in file_list:

        data = np.loadtxt(filename, comments="#")
        data = np.atleast_2d(data)

        # Distance is in the fifth column (index 4)
        all_distances.extend(data[:, 4])

    all_distances = np.asarray(all_distances)

    # Compute the normalized distribution
    distribution, bin_edges = np.histogram(
        all_distances,
        bins=bins,
        density=True
    )

    bin_centers = 0.5 * (
        bin_edges[:-1] + bin_edges[1:]
    )

    # Save distance and distribution
    np.savetxt(
        output_file,
        np.column_stack((bin_centers, distribution)),
        fmt="%.8e",
        header="Distance_A Distribution"
    )

    print(f"Distribution saved to {output_file}")
