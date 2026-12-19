#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import numpy as np
from MDAnalysis.analysis.msd import EinsteinMSD


#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import numpy as np
from MDAnalysis.analysis.msd import EinsteinMSD


def compute_msd_and_diff(
        u,
        time,
        selection,
        label):

    print(f"Computing MSD for {label}...")

    msd_results = {}

    for direction in ["xyz", "xy", "z"]:

        msd = EinsteinMSD(
            u,
            select=selection,
            msd_type=direction
        )

        msd.run()

        msd_results[direction] = msd.results.timeseries

    # Extract MSD
    msd_xyz = msd_results["xyz"]
    msd_xy = msd_results["xy"]
    msd_z = msd_results["z"]

    # Regression window
    start = int(0.3 * len(time))
    end = int(0.8 * len(time))

    # Compute diffusion coefficients
    slope_xyz = np.polyfit(
        time[start:end],
        msd_xyz[start:end],
        1
    )[0]

    slope_xy = np.polyfit(
        time[start:end],
        msd_xy[start:end],
        1
    )[0]

    slope_z = np.polyfit(
        time[start:end],
        msd_z[start:end],
        1
    )[0]

    D_xyz = slope_xyz / 6.0
    D_xy = slope_xy / 4.0
    D_z = slope_z / 2.0

    print(f"{label} diffusion:")
    print(f"  Dxyz = {D_xyz:.3e} A2/ps")
    print(f"  Dxy  = {D_xy:.3e} A2/ps")
    print(f"  Dz   = {D_z:.3e} A2/ps")

    # Save MSD
    np.savetxt(
        f"msd_{label}.dat",
        np.column_stack([
            time,
            msd_xyz,
            msd_xy,
            msd_z
        ]),
        header="Time(ps) MSDxyz(A2) MSDxy(A2) MSDz(A2)"
    )

    return {
        "Dxyz": D_xyz,
        "Dxy": D_xy,
        "Dz": D_z
    }


def run_msd_analysis(
        u,
        time,
        species):

    diffusion_results = {}

    for label, selection in species.items():

        diffusion_results[label] = (
            compute_msd_and_diff(
                u,
                time,
                selection,
                label
            )
        )

    # Save diffusion coefficients
    with open("diffusion.dat", "w") as f:

        f.write("# Species Dxyz(A2/ps) Dxy(A2/ps) Dz(A2/ps)\n")

        for label, values in diffusion_results.items():

            f.write(
                f"{label} "
                f"{values['Dxyz']:.8e} "
                f"{values['Dxy']:.8e} "
                f"{values['Dz']:.8e}\n"
            )

    return diffusion_results
