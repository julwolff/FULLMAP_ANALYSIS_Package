#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import numpy as np




def extract_energy_from_log(
        logfile="log.lammps",
        output_file="energy.dat"):

    print("")
    print("========================================")
    print(" ENERGY EXTRACTION")
    print("========================================")

    steps = []
    ke = []
    pe = []
    te = []

    reading = False
    columns = None

    with open(logfile, "r") as f:

        for line in f:

            words = line.split()

            if not words:
                continue

            # Detect energy table header
            if "Step" in words:

                if (
                    "PotEng" in words
                    and "KinEng" in words
                    and (
                        "TotEng" in words
                        or "Etot" in words
                    )
                ):

                    columns = words
                    reading = True

                else:
                    reading = False

                continue

            if not reading:
                continue

            # End of energy table
            if words[0] == "Loop":

                reading = False
                continue

            try:

                step = int(
                    float(words[columns.index("Step")])
                )

                KE = float(
                    words[columns.index("KinEng")]
                )

                PE = float(
                    words[columns.index("PotEng")]
                )

                if "TotEng" in columns:

                    TE = float(
                        words[columns.index("TotEng")]
                    )

                else:

                    TE = float(
                        words[columns.index("Etot")]
                    )

                steps.append(step)
                ke.append(KE)
                pe.append(PE)
                te.append(TE)

            except (ValueError, IndexError):
                continue

    data = np.column_stack(
        (
            steps,
            ke,
            pe,
            te
        )
    )

    np.savetxt(
        output_file,
        data,
        header="Step KE PE TE"
    )

    print(
        f"Saved {len(steps)} energy points "
        f"to {output_file}"
    )

    return (
        np.array(steps),
        np.array(ke),
        np.array(pe),
        np.array(te)
    )
