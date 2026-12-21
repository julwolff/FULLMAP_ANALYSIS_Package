#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Run preprocessing, per-structure analyses, averaging, and plotting.

Run this script from any working directory:
    python /path/to/FULLMAP_ANALYSIS_Package/run_analysis.py

The HPC entry point (run_analysis_hpc.py) delegates to this same workflow.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from config.analysis_config import (  # noqa: E402
    AVERAGE_STRUC,
    DESTINATION_DIR,
    LOG_FILE,
    MAX_PARALLEL_STRUCTURES,
    SUB_WORK_DIR,
    TOPOLOGY_FILE,
    TRAJ_DIR,
    TRAJ_FILE_NAME,
    WORK_DIR,
)
from config.analysis_selection import RUN_ENERGY  # noqa: E402

SRC_DIR = ROOT_DIR / "src"
ANALYSIS_SCRIPT = SRC_DIR / "analysis.py"
AVERAGE_SCRIPT = SRC_DIR / "average_analysis.py"
PLOT_SCRIPT = SRC_DIR / "plot.py"
DATA_TO_CIF_SCRIPT = ROOT_DIR / "data_to_cif.py"
CREATE_SITES_SCRIPT = ROOT_DIR / "create_sites.py"

# Make the repository importable by child Python processes launched from
# individual Structure_* directories.
existing_pythonpath = os.environ.get("PYTHONPATH", "")
pythonpath_entries = [str(ROOT_DIR)]
if existing_pythonpath:
    pythonpath_entries.append(existing_pythonpath)
os.environ["PYTHONPATH"] = os.pathsep.join(pythonpath_entries)

STRUCTURE_PATTERN = re.compile(r"^Structure_(\d+)$")


def structure_number(folder_name: str) -> int | None:
    """Return the numeric suffix of a Structure_* folder."""
    match = STRUCTURE_PATTERN.match(folder_name)
    return int(match.group(1)) if match else None


def list_structures(trajectory_dir: Path) -> list[str]:
    """List Structure_* folders in numeric order."""
    structures = [
        path.name
        for path in trajectory_dir.iterdir()
        if path.is_dir() and structure_number(path.name) is not None
    ]
    return sorted(structures, key=structure_number)


def validate_average_range(structures: list[str]) -> None:
    """Ensure the configured averaging range is valid and available."""
    if AVERAGE_STRUC is None:
        return

    if (
        not isinstance(AVERAGE_STRUC, (tuple, list))
        or len(AVERAGE_STRUC) != 2
    ):
        raise ValueError(
            "AVERAGE_STRUC must be None or a pair such as (1, 5)."
        )

    first, last = AVERAGE_STRUC
    if not all(isinstance(value, int) for value in (first, last)):
        raise ValueError("AVERAGE_STRUC bounds must be integers.")
    if first < 1 or last < first:
        raise ValueError(
            f"Invalid AVERAGE_STRUC={AVERAGE_STRUC}; "
            "expected positive inclusive bounds (first, last)."
        )

    available = {structure_number(name) for name in structures}
    missing = [
        number for number in range(first, last + 1)
        if number not in available
    ]
    if missing:
        missing_names = ", ".join(f"Structure_{n}" for n in missing)
        raise FileNotFoundError(
            "The configured averaging range contains missing folders: "
            f"{missing_names}."
        )


def validate_structure_inputs(structures: list[str], trajectory_dir: Path) -> None:
    """Check all required input files before starting parallel work."""
    required_files = [TOPOLOGY_FILE, TRAJ_FILE_NAME]
    if RUN_ENERGY:
        required_files.append(LOG_FILE)

    problems = []
    for structure in structures:
        structure_dir = trajectory_dir / structure
        for filename in required_files:
            if not (structure_dir / filename).is_file():
                problems.append(f"{structure}/{filename}")

    if problems:
        details = "\n  - ".join(problems)
        raise FileNotFoundError(
            "Required input files are missing:\n  - " + details
        )


def run_command(
    command: list[str],
    *,
    cwd: Path,
    log,
) -> None:
    """Run a subprocess and append both output streams to its log."""
    subprocess.run(
        command,
        cwd=str(cwd),
        stdout=log,
        stderr=subprocess.STDOUT,
        check=True,
    )


def preprocess_structure(structure_dir: Path, log) -> None:
    """Convert the LAMMPS topology to CIF and generate crystallographic sites."""
    run_command(
        [sys.executable, str(DATA_TO_CIF_SCRIPT)],
        cwd=structure_dir,
        log=log,
    )
    run_command(
        [sys.executable, str(CREATE_SITES_SCRIPT), "structure.cif"],
        cwd=structure_dir,
        log=log,
    )


def analyse_structure(structure: str, trajectory_dir: str) -> tuple[str, bool, str | None]:
    """Preprocess and analyse one structure; write details to its log file."""
    structure_dir = Path(trajectory_dir) / structure
    log_dir = structure_dir / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "analysis.log"

    try:
        with log_file.open("w", encoding="utf-8") as log:
            print(f"[PREPROCESS] {structure}", flush=True)
            preprocess_structure(structure_dir, log)

            print(f"[ANALYSIS] {structure}", flush=True)
            run_command(
                [sys.executable, str(ANALYSIS_SCRIPT)],
                cwd=structure_dir,
                log=log,
            )
        return structure, True, None
    except Exception as error:  # noqa: BLE001 - report per-structure failures
        return structure, False, str(error)


def parallel_analysis(structures: list[str], trajectory_dir: Path) -> None:
    """Run per-structure processing concurrently and fail if any job fails."""
    if not structures:
        raise RuntimeError(f"No Structure_* folders found in {trajectory_dir}")

    if not isinstance(MAX_PARALLEL_STRUCTURES, int) or MAX_PARALLEL_STRUCTURES < 1:
        raise ValueError(
            "MAX_PARALLEL_STRUCTURES must be a positive integer."
        )
    worker_count = MAX_PARALLEL_STRUCTURES
    print("\n" + "=" * 60)
    print("PARALLEL STRUCTURE ANALYSIS")
    print("=" * 60)
    print(f"Structures: {len(structures)}")
    print(f"Workers: {worker_count}", flush=True)

    failed = []
    with ProcessPoolExecutor(max_workers=worker_count) as executor:
        futures = {
            executor.submit(analyse_structure, structure, str(trajectory_dir)): structure
            for structure in structures
        }
        for future in as_completed(futures):
            structure = futures[future]
            try:
                result_structure, success, error = future.result()
                if success:
                    print(f"[DONE] {result_structure}", flush=True)
                else:
                    failed.append(result_structure)
                    print(
                        f"[ERROR] {result_structure}: {error} "
                        f"(see {result_structure}/logs/analysis.log)",
                        flush=True,
                    )
            except Exception as error:  # noqa: BLE001
                failed.append(structure)
                print(f"[ERROR] {structure}: {error}", flush=True)

    if failed:
        raise RuntimeError(
            "Per-structure analysis failed for: "
            + ", ".join(sorted(failed))
            + ". Averaging and plotting were cancelled."
        )

    print("All per-structure analyses completed successfully.")


def move_average_outputs(trajectory_dir: Path) -> Path:
    """Move generated average data and figures into the destination folder."""
    destination = trajectory_dir / DESTINATION_DIR
    destination.mkdir(parents=True, exist_ok=True)

    outputs = [
        path for path in trajectory_dir.iterdir()
        if path.is_file()
        and path.name.startswith("avg_")
        and path.suffix in {".dat", ".png"}
    ]
    for output in outputs:
        shutil.move(str(output), str(destination / output.name))

    print(f"Moved {len(outputs)} averaged output file(s) to {destination}")
    return destination


def process_system(system: str) -> dict[str, int]:
    """Run the complete workflow for one configured simulation system."""
    system_dir = ROOT_DIR / WORK_DIR / str(system)
    trajectory_dir = (system_dir / TRAJ_DIR).resolve()

    if not system_dir.is_dir():
        raise FileNotFoundError(f"Configured system directory not found: {system_dir}")
    if not trajectory_dir.is_dir():
        raise FileNotFoundError(
            f"Trajectory directory not found for system {system}: {trajectory_dir}"
        )

    structures = list_structures(trajectory_dir)
    if not structures:
        raise RuntimeError(
            f"No folders named Structure_<number> found in {trajectory_dir}"
        )

    validate_average_range(structures)
    validate_structure_inputs(structures, trajectory_dir)

    selected = structures
    if AVERAGE_STRUC is not None:
        first, last = AVERAGE_STRUC
        selected = [
            name for name in structures
            if first <= structure_number(name) <= last
        ]

    print("\n" + "=" * 60)
    print(f"SYSTEM: {system}")
    print("=" * 60)
    print(f"Found {len(structures)} structure(s) for individual analysis.")
    print(
        "Averaging range: "
        + (
            "all available structures"
            if AVERAGE_STRUC is None
            else f"Structure_{AVERAGE_STRUC[0]} to Structure_{AVERAGE_STRUC[1]}"
        )
    )
    print(f"Structures selected for averaging: {', '.join(selected)}")

    # Analyse every available structure; AVERAGE_STRUC only controls aggregation.
    parallel_analysis(structures, trajectory_dir)

    print("\n[STEP 2] AVERAGING")
    subprocess.run(
        [sys.executable, str(AVERAGE_SCRIPT)],
        cwd=str(trajectory_dir),
        check=True,
        env=os.environ.copy(),
    )

    print("\n[STEP 3] COLLECT AVERAGED OUTPUTS")
    destination = move_average_outputs(trajectory_dir)

    plot_inputs = list(destination.glob("avg_*.dat"))
    if plot_inputs:
        print("\n[STEP 4] GENERATING PLOTS")
        subprocess.run(
            [sys.executable, str(PLOT_SCRIPT)],
            cwd=str(destination),
            check=True,
            env=os.environ.copy(),
        )
    else:
        print("\n[STEP 4] No averaged .dat files found; plotting skipped.")

    return {
        "analysed": len(structures),
        "averaging": len(selected),
        "outputs": len(plot_inputs),
    }


def main() -> int:
    """Run the configured systems and print a final execution summary."""
    print("=" * 60)
    print("START ANALYSIS PIPELINE")
    print("=" * 60)
    print(f"Repository: {ROOT_DIR}")
    print(f"Parallel structures: {MAX_PARALLEL_STRUCTURES}")

    if not SUB_WORK_DIR:
        raise ValueError("SUB_WORK_DIR is empty: no simulation systems configured.")

    summaries = {}
    for system in SUB_WORK_DIR:
        summaries[str(system)] = process_system(str(system))

    print("\n" + "=" * 60)
    print("WORKFLOW SUMMARY")
    print("=" * 60)
    for system, result in summaries.items():
        print(
            f"{system}: analysed={result['analysed']}, "
            f"averaged={result['averaging']}, "
            f"average data files={result['outputs']}"
        )
    print("\nALL SYSTEMS PROCESSED SUCCESSFULLY")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"\n[FATAL] {error}", file=sys.stderr, flush=True)
        raise SystemExit(1)
