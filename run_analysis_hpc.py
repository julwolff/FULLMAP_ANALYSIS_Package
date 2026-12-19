#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Dec  8 13:51:46 2026

@author: jwjules
"""


import os
import subprocess
import shutil
import sys

from concurrent.futures import ProcessPoolExecutor, as_completed

from config.analysis_config import *


# ==========================================================
# HPC CONFIGURATION
# ==========================================================

# Maximum number of structures processed simultaneously.
# Adapt to your HPC allocation.
MAX_WORKERS = 5


# ==========================================================
# PATHS
# ==========================================================

ROOT_DIR = os.path.abspath(os.getcwd())

SRC_DIR = os.path.join(ROOT_DIR, "src")

ANALYSIS_SCRIPT = os.path.join(SRC_DIR, "analysis.py")

AVERAGE_SCRIPT = os.path.join(SRC_DIR, "average_analysis.py")

PLOT_SCRIPT = os.path.join(SRC_DIR, "plot.py")

DATA_TO_CIF_SCRIPT = os.path.join(ROOT_DIR, "data_to_cif.py")

CREATE_SITES_SCRIPT = os.path.join(ROOT_DIR, "create_sites.py")


os.environ["PYTHONPATH"] = (
    ROOT_DIR + ":" + os.environ.get("PYTHONPATH", "")
)


# ==========================================================
# PREPROCESSING
# ==========================================================

def preprocess_structure(structure_path, log):

    # 1. Convert LAMMPS data to CIF

    subprocess.run(
        [
            sys.executable,
            DATA_TO_CIF_SCRIPT
        ],
        cwd=structure_path,
        stdout=log,
        stderr=subprocess.STDOUT,
        check=True
    )

    # 2. Create sites

    subprocess.run(
        [
            sys.executable,
            CREATE_SITES_SCRIPT,
            "structure.cif"
        ],
        cwd=structure_path,
        stdout=log,
        stderr=subprocess.STDOUT,
        check=True
    )


# ==========================================================
# STRUCTURE ANALYSIS
# ==========================================================

def analyse_structure(struct, work_dir):

    structure_path = os.path.abspath(
        os.path.join(work_dir, struct)
    )

    log_dir = os.path.join(
        structure_path,
        "logs"
    )

    os.makedirs(
        log_dir,
        exist_ok=True
    )

    log_file = os.path.join(
        log_dir,
        "analysis.log"
    )

    try:

        with open(log_file, "w", encoding="utf-8") as log:

            print(
                f"[PREPROCESS] {struct}",
                flush=True
            )

            # ----------------------------------------------
            # STEP 1: PREPROCESSING
            # ----------------------------------------------

            preprocess_structure(
                structure_path,
                log
            )

            # ----------------------------------------------
            # STEP 2: ANALYSIS
            # ----------------------------------------------

            print(
                f"[ANALYSIS] {struct}",
                flush=True
            )

            subprocess.run(
                [
                    sys.executable,
                    ANALYSIS_SCRIPT
                ],
                cwd=structure_path,
                stdout=log,
                stderr=subprocess.STDOUT,
                check=True
            )

        return struct, True, None

    except Exception as error:

        return struct, False, str(error)


# ==========================================================
# PARALLEL ANALYSIS
# ==========================================================

def parallel_analysis(structures, temp_dir):

    print("")
    print("=" * 60)
    print("PARALLEL STRUCTURE ANALYSIS")
    print("=" * 60)

    print(
        f"Structures: {len(structures)}",
        flush=True
    )

    print(
        f"Workers: {MAX_WORKERS}",
        flush=True
    )

    failed_structures = []

    with ProcessPoolExecutor(
        max_workers=MAX_WORKERS
    ) as executor:

        futures = {

            executor.submit(
                analyse_structure,
                struct,
                temp_dir
            ): struct

            for struct in structures
        }

        for future in as_completed(futures):

            struct = futures[future]

            try:

                result_struct, success, error = future.result()

                if success:

                    print(
                        f"[DONE] {result_struct}",
                        flush=True
                    )

                else:

                    failed_structures.append(result_struct)

                    print(
                        f"[ERROR] {result_struct}: {error}",
                        flush=True
                    )

            except Exception as error:

                failed_structures.append(struct)

                print(
                    f"[ERROR] {struct}: {error}",
                    flush=True
                )

    if failed_structures:

        raise RuntimeError(
            "Analysis failed for: "
            + ", ".join(failed_structures)
            + ". Averaging cancelled."
        )

    print("")
    print("All structure analyses completed successfully.")


# ==========================================================
# START
# ==========================================================

print("=" * 60)
print("START ANALYSIS PIPELINE")
print("=" * 60)


# ==========================================================
# LOOP OVER SYSTEMS
# ==========================================================

for system in SUB_WORK_DIR:

    system_path = os.path.join(
        ROOT_DIR,
        WORK_DIR,
        str(system)
    )

    temp_dir = os.path.abspath(
        os.path.join(
            system_path,
            TRAJ_DIR
        )
    )

    if not os.path.isdir(temp_dir):

        print(
            f"[WARNING] Trajectory directory not found: {temp_dir}",
            flush=True
        )

        continue

    print("")
    print(f"[SYSTEM] {system}")


    # ======================================================
    # STEP 1: PARALLEL ANALYSIS
    # ======================================================

    structures = sorted(
        struct
        for struct in os.listdir(temp_dir)
        if (
            struct.startswith("Structure_")
            and os.path.isdir(
                os.path.join(temp_dir, struct)
            )
        )
    )

    print(
        f"\nFound {len(structures)} structures.",
        flush=True
    )

    parallel_analysis(
        structures,
        temp_dir
    )


    # ======================================================
    # STEP 2: AVERAGING
    # ======================================================

    print("")
    print("[STEP 2] AVERAGING")

    subprocess.run(
        [
            sys.executable,
            AVERAGE_SCRIPT
        ],
        cwd=temp_dir,
        check=True
    )


    # ======================================================
    # STEP 3: MOVE RESULTS
    # ======================================================

    print("")
    print("[STEP 3] MOVE RESULTS")

    destination = os.path.abspath(
        os.path.join(
            temp_dir,
            DESTINATION_DIR
        )
    )

    os.makedirs(
        destination,
        exist_ok=True
    )

    for file in os.listdir(temp_dir):

        if (
            file.startswith("avg_")
            and (
                file.endswith(".dat")
                or file.endswith(".png")
            )
        ):

            shutil.move(
                os.path.join(temp_dir, file),
                os.path.join(destination, file)
            )


    # ======================================================
    # STEP 4: GENERATE PLOTS
    # ======================================================

    print("")
    print("[STEP 4] GENERATING PLOTS")

    subprocess.run(
        [
            sys.executable,
            PLOT_SCRIPT
        ],
        cwd=destination,
        check=True
    )


# ==========================================================
# END
# ==========================================================

os.chdir(ROOT_DIR)

print("")
print("=" * 60)
print("ALL SYSTEMS PROCESSED")
print("=" * 60)
