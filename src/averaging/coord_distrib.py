#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Oct 27 08:43:37 2026

@author: jwjules
"""


import numpy as np


def average_coord_distribution(
        file_list,
        output_file="avg_coord.dat"):

    distributions = {}

    for filename in file_list:

        data = np.loadtxt(filename, comments="#", skiprows=1)
        data = np.atleast_2d(data)

        for row in data:
            coord = int(row[0])
            occurrences = row[1]
            percentage = row[2]

            if coord not in distributions:
                distributions[coord] = {
                    "Occurrences": [],
                    "Percentage": []
                }

            distributions[coord]["Occurrences"].append(occurrences)
            distributions[coord]["Percentage"].append(percentage)

    results = []

    for coord in sorted(distributions):

        mean_occurrences = np.mean(
            distributions[coord]["Occurrences"]
        )

        mean_percentage = np.mean(
            distributions[coord]["Percentage"]
        )

        results.append([
            coord,
            mean_occurrences,
            mean_percentage
        ])

    np.savetxt(
        output_file,
        results,
        fmt=["%d", "%.6f", "%.6f"],
        header="Coordination_Number Occurrences Percentage",
        comments="# "
    )

    return np.asarray(results)

