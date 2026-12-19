#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Average per-structure analysis outputs for the selected Structure_* folders."""

from pathlib import Path
import re

from config.averaging_selection import AVERAGING
from config.analysis_config import AVERAGE_STRUC, matrix_atom_type

from src.averaging.matrix import average_matrix
from src.averaging.diffusion import average_diffusion
from src.averaging.occupancy import average_site_occupancy
from src.averaging.residence import average_residence_time
from src.averaging.xrd import average_xrd
from src.averaging.count_sites_changes import count_site_type_changes
from src.averaging.matrix_jumps import site_transition_matrix
from src.averaging.LCA import accumulate_local_structures
from src.averaging.dispertion import average_dispertion
from src.averaging.coord_distrib import average_coord_distribution
from src.averaging.density_z import average_density
from src.averaging.matrix_coord import average_matrix_coord


STRUCTURE_PATTERN = re.compile(r"^Structure_(\d+)$")


def get_structure_dirs() -> list[Path]:
    """Return the structure folders included in the configured averaging range."""
    available = {}
    for path in Path.cwd().iterdir():
        match = STRUCTURE_PATTERN.match(path.name)
        if path.is_dir() and match:
            available[int(match.group(1))] = path

    if AVERAGE_STRUC is None:
        selected = [available[number] for number in sorted(available)]
    else:
        if (
            not isinstance(AVERAGE_STRUC, (tuple, list))
            or len(AVERAGE_STRUC) != 2
        ):
            raise ValueError(
                "AVERAGE_STRUC must be None or an inclusive pair such as (1, 5)."
            )

        first, last = AVERAGE_STRUC
        if (
            not isinstance(first, int)
            or not isinstance(last, int)
            or first < 1
            or last < first
        ):
            raise ValueError(
                f"Invalid AVERAGE_STRUC={AVERAGE_STRUC}; "
                "expected positive inclusive integer bounds."
            )

        missing = [
            number for number in range(first, last + 1)
            if number not in available
        ]
        if missing:
            names = ", ".join(f"Structure_{number}" for number in missing)
            raise FileNotFoundError(
                f"Cannot average the requested range: missing {names}."
            )

        selected = [available[number] for number in range(first, last + 1)]

    if not selected:
        raise RuntimeError(
            f"No Structure_* folders selected for averaging in {Path.cwd()}."
        )

    return selected


def get_files(name: str, structure_dirs: list[Path]) -> list[str]:
    """Collect one output file from each selected structure where it exists."""
    return [
        str(structure_dir / f"{name}.dat")
        for structure_dir in structure_dirs
        if (structure_dir / f"{name}.dat").is_file()
    ]


def average_if_available(
    name: str,
    structure_dirs: list[Path],
    function,
    output_file: str,
    *args,
    **kwargs,
) -> bool:
    """Run an averaging function when at least one selected input exists."""
    files = get_files(name, structure_dirs)
    if not files:
        print(f"[SKIP] {name}: no input files found in selected structures.")
        return False

    if len(files) != len(structure_dirs):
        print(
            f"[WARNING] {name}: found {len(files)} file(s) for "
            f"{len(structure_dirs)} selected structures."
        )

    print(f"[AVERAGE] {name} ({len(files)} structure(s))")
    function(files, output_file, *args, **kwargs)
    return True


def main() -> None:
    structure_dirs = get_structure_dirs()

    print("\n" + "=" * 60)
    print("AVERAGING ANALYSIS")
    print("=" * 60)
    print(f"Working directory: {Path.cwd()}")
    print(f"Selected structures: {', '.join(path.name for path in structure_dirs)}")

    # ------------------------------------------------------
    # Standard matrix outputs
    # ------------------------------------------------------

    matrix_files = [
        "msd_Li",
        "msd_Mn",
        "msd_O",
        "rdf_evolution",
        "coord_Mn",
        "Mn_coordination_distribution",
        "distortion",
        "energy",
    ]

    for name in matrix_files:
        if AVERAGING.get(name, False):
            average_if_available(
                name, structure_dirs, average_matrix, f"avg_{name}.dat"
            )

    # ------------------------------------------------------
    # Diffusion and site statistics
    # ------------------------------------------------------

    if AVERAGING.get("diffusion", False):
        average_if_available(
            "diffusion", structure_dirs, average_diffusion, "avg_diffusion.dat"
        )

    if AVERAGING.get("site_occupancy", False):
        average_if_available(
            "site_assignment",
            structure_dirs,
            average_site_occupancy,
            "avg_site_occupancy.dat",
        )

    if AVERAGING.get("residence_time", False):
        average_if_available(
            "residence_time",
            structure_dirs,
            average_residence_time,
            "avg_residence_time.dat",
        )

    if AVERAGING.get("count_sites_change", False):
        average_if_available(
            "site_assignment",
            structure_dirs,
            count_site_type_changes,
            "avg_sites_jumps.dat",
        )

    if AVERAGING.get("matrix_jumps", False):
        average_if_available(
            "site_assignment",
            structure_dirs,
            site_transition_matrix,
            "avg_sites_matrix.dat",
            matrix_atom_type,
        )

    # ------------------------------------------------------
    # XRD: discover available series across the selected set
    # ------------------------------------------------------

    if AVERAGING.get("xrd", False):
        xrd_names = sorted({
            path.name
            for structure_dir in structure_dirs
            for path in structure_dir.glob("xrd_*.dat")
        })

        if not xrd_names:
            print("[SKIP] XRD: no xrd_*.dat files found in selected structures.")

        for filename in xrd_names:
            files = [
                str(structure_dir / filename)
                for structure_dir in structure_dirs
                if (structure_dir / filename).is_file()
            ]
            if len(files) != len(structure_dirs):
                print(
                    f"[WARNING] {filename}: found {len(files)} file(s) for "
                    f"{len(structure_dirs)} selected structures."
                )
            if files:
                print(f"[AVERAGE] XRD: {filename}")
                average_xrd(files, f"avg_{filename}")

    # ------------------------------------------------------
    # Local composition analysis
    # ------------------------------------------------------

    if AVERAGING.get("LCA", False):
        average_if_available(
            "LCA",
            structure_dirs,
            accumulate_local_structures,
            "avg_LCA.dat",
        )

    # ------------------------------------------------------
    # Dispersion
    # ------------------------------------------------------

    if AVERAGING.get("dispertion", False):
        average_if_available(
            "dispertion_distances",
            structure_dirs,
            average_dispertion,
            "avg_dispertion.dat",
        )

    # ------------------------------------------------------
    # Coordination distributions
    # ------------------------------------------------------

    if AVERAGING.get("coord_distrib", False):
        average_if_available(
            "Mn_coordination_distribution",
            structure_dirs,
            average_coord_distribution,
            "avg_coord_distrib.dat",
        )

    if AVERAGING.get("coord_matrix", False):
        average_if_available(
            "coord_Mn_z",
            structure_dirs,
            average_matrix_coord,
            "avg_coord_z.dat",
        )

    # ------------------------------------------------------
    # Density profiles
    # ------------------------------------------------------

    if AVERAGING.get("density", False):
        for species in ("Mn", "O", "Li"):
            average_if_available(
                f"density_{species}_evolution",
                structure_dirs,
                average_density,
                f"avg_density_{species}.dat",
            )

    print("\n" + "=" * 60)
    print("AVERAGING COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()
