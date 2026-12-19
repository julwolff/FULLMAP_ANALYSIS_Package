#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import numpy as np


def average_matrix(
        file_list,
        output_file):

    matrices = [
        np.atleast_2d(np.loadtxt(f))
        for f in file_list
    ]

    # Check number of columns
    if len(set(m.shape[1] for m in matrices)) != 1:
        raise ValueError(
            "Input files have different numbers of columns."
        )

    # Common number of rows
    min_rows = min(m.shape[0] for m in matrices)

    # Truncate matrices
    matrices = [
        m[:min_rows]
        for m in matrices
    ]

    # Check X columns
    for matrix in matrices[1:]:

        if not np.allclose(
            matrices[0][:, 0],
            matrix[:, 0]
        ):
            raise ValueError(
                "X columns are different between files."
            )

    # Average
    mean = np.mean(
        np.stack(matrices),
        axis=0
    )

    # Save
    np.savetxt(
        output_file,
        mean
    )

    return mean
