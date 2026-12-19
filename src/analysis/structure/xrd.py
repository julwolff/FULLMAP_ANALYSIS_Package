#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import time
import sys
import numpy as np

from pymatgen.core import Lattice, Structure
from pymatgen.analysis.diffraction.xrd import XRDCalculator

from scipy.interpolate import interp1d
from MDAnalysis.lib.mdamath import triclinic_vectors


def compute_xrd_series(
        u,
        wavelength="CuKa",
        twotheta_min=10,
        twotheta_max=90,
        n_xrd=6,
        xrd_window_fraction=0.01,
        verbose=True):

    """
    Compute averaged XRD patterns at uniformly distributed positions
    along an MD trajectory, with detailed progress reporting.

    Parameters
    ----------
    u : MDAnalysis.Universe
        MD trajectory and atomic system.

    wavelength : str
        X-ray wavelength used by pymatgen.

    twotheta_min, twotheta_max : float
        Angular range in degrees.

    n_xrd : int
        Number of XRD patterns to calculate.
        For n_xrd=6, positions are 0, 20, 40, 60, 80 and 100%.

    xrd_window_fraction : float
        Fraction of the trajectory spanned by each XRD window.
        For example, 0.01 means 1% of the trajectory.

    verbose : bool
        Print detailed progress information.

    Output
    ------
    xrd_000.dat, xrd_020.dat, ..., xrd_100.dat
    """

    global_start = time.time()

    def log(message):
        """Print a timestamped message immediately."""
        if verbose:
            elapsed = time.time() - global_start
            print(
                f"[XRD +{elapsed:8.1f}s] {message}",
                flush=True
            )

    def format_time(seconds):
        """Format a duration in seconds."""
        seconds = max(0, int(seconds))
        hours, remainder = divmod(seconds, 3600)
        minutes, seconds = divmod(remainder, 60)

        if hours:
            return f"{hours}h {minutes:02d}m {seconds:02d}s"
        elif minutes:
            return f"{minutes}m {seconds:02d}s"
        else:
            return f"{seconds}s"

    log("=" * 70)
    log("STARTING XRD SERIES")
    log("=" * 70)

    # ----------------------------------------------------------
    # 1. VALIDATION
    # ----------------------------------------------------------

    log("[1/7] Validating parameters...")

    if n_xrd < 2:
        raise ValueError("n_xrd must be at least 2.")

    if not 0 < xrd_window_fraction <= 1:
        raise ValueError(
            "xrd_window_fraction must be in the interval (0, 1]."
        )

    if twotheta_min >= twotheta_max:
        raise ValueError(
            "twotheta_min must be smaller than twotheta_max."
        )

    n_frames = len(u.trajectory)

    if n_frames < 1:
        raise ValueError("The trajectory contains no frames.")

    log(f"Number of trajectory frames : {n_frames:,}")
    log(f"Number of XRD patterns       : {n_xrd}")
    log(f"Window fraction              : {xrd_window_fraction:.4%}")
    log(f"2theta range                 : {twotheta_min}–{twotheta_max}°")

    # ----------------------------------------------------------
    # 2. INITIALIZATION
    # ----------------------------------------------------------

    log("[2/7] Initializing XRD calculator...")

    calculator = XRDCalculator(wavelength=wavelength)

    log(f"Wavelength                   : {wavelength}")
    log("XRD calculator initialized.")

    type_map = {
        1: "Li",
        2: "Ti",
        3: "Mn",
        4: "O"
    }

    log("Mapping atom types to chemical species...")

    species = []

    for atom in u.atoms:
        atom_type = int(atom.type)

        if atom_type not in type_map:
            raise ValueError(
                f"Unknown atom type {atom_type}. "
                f"Update type_map to include this atom type."
            )

        species.append(type_map[atom_type])

    log(f"Number of atoms               : {len(species):,}")

    unique_species, species_counts = np.unique(
        species,
        return_counts=True
    )

    for element, count in zip(unique_species, species_counts):
        log(f"  {element:<5}: {count:,}")

    # ----------------------------------------------------------
    # 3. DEFINE TRAJECTORY WINDOWS
    # ----------------------------------------------------------

    log("[3/7] Defining XRD sampling windows...")

    positions = np.linspace(0.0, 1.0, n_xrd)

    # Convert the requested trajectory fraction directly to frames.
    window_frames = max(
        1,
        int(round(xrd_window_fraction * (n_frames - 1))) + 1
    )

    half_window = window_frames // 2

    log(f"Requested window size          : {xrd_window_fraction:.4%}")
    log(f"Nominal number of frames       : {window_frames:,}")

    windows = []

    for index, position in enumerate(positions, start=1):

        center_frame = int(round(position * (n_frames - 1)))

        start_frame = max(
            0,
            center_frame - half_window
        )

        end_frame = min(
            n_frames - 1,
            start_frame + window_frames - 1
        )

        # Shift the window backwards at the end of the trajectory
        # to preserve its size whenever possible.
        start_frame = max(
            0,
            end_frame - window_frames + 1
        )

        actual_frames = end_frame - start_frame + 1
        percentage = int(round(position * 100))

        windows.append({
            "index": index,
            "percentage": percentage,
            "center_frame": center_frame,
            "start_frame": start_frame,
            "end_frame": end_frame,
            "nframes": actual_frames
        })

        log(
            f"XRD {index}/{n_xrd}: "
            f"position={percentage:3d}%, "
            f"center={center_frame:,}, "
            f"window=[{start_frame:,}:{end_frame:,}], "
            f"frames={actual_frames:,}"
        )

    total_frames_to_process = sum(
        window["nframes"] for window in windows
    )

    log(
        f"Total frame calculations planned: "
        f"{total_frames_to_process:,}"
    )

    # ----------------------------------------------------------
    # 4. PREPARE DIFFRACTION GRID
    # ----------------------------------------------------------

    log("[4/7] Preparing diffraction grid...")

    twotheta_grid = np.linspace(
        twotheta_min,
        twotheta_max,
        4000
    )

    log(f"Grid points                   : {len(twotheta_grid):,}")
    log("Diffraction grid ready.")

    # ----------------------------------------------------------
    # 5. CALCULATE XRD PATTERNS
    # ----------------------------------------------------------

    log("[5/7] Starting XRD calculations...")

    completed_frames = 0
    successful_patterns = 0
    failed_patterns = 0

    frame_times = []
    successful_outputs = []

    for window in windows:

        xrd_start = time.time()

        index = window["index"]
        percentage = window["percentage"]
        start_frame = window["start_frame"]
        end_frame = window["end_frame"]
        expected_frames = window["nframes"]

        output_file = f"xrd_{percentage:03d}.dat"

        log("")
        log("-" * 70)
        log(
            f"XRD {index}/{n_xrd} "
            f"| {percentage}% of trajectory"
        )
        log("-" * 70)

        log(f"Output file                   : {output_file}")
        log(f"First frame                   : {start_frame:,}")
        log(f"Last frame                    : {end_frame:,}")
        log(f"Frames to process             : {expected_frames:,}")

        intensity_sum = np.zeros_like(twotheta_grid)
        nframes_used = 0

        for iframe in range(start_frame, end_frame + 1):

            frame_start = time.time()

            # Load trajectory frame.
            u.trajectory[iframe]

            # Extract simulation cell.
            dimensions = u.dimensions.copy()

            lattice_matrix = triclinic_vectors(dimensions)

            lattice = Lattice(lattice_matrix)

            # Extract atomic coordinates.
            coords = u.atoms.positions.copy()

            # Construct periodic structure.
            structure = Structure(
                lattice,
                species,
                coords,
                coords_are_cartesian=True
            )

            # Calculate diffraction pattern.
            pattern = calculator.get_pattern(
                structure,
                two_theta_range=(
                    twotheta_min,
                    twotheta_max
                )
            )

            # Interpolate intensities onto the common grid.
            if len(pattern.x) == 0:

                failed_patterns += 1

                log(
                    f"WARNING: frame {iframe:,} produced "
                    "no diffraction peaks."
                )

                completed_frames += 1
                continue

            if len(pattern.x) == 1:

                frame_intensity = np.zeros_like(twotheta_grid)

                nearest = np.argmin(
                    np.abs(twotheta_grid - pattern.x[0])
                )

                frame_intensity[nearest] = pattern.y[0]

            else:

                interp = interp1d(
                    pattern.x,
                    pattern.y,
                    bounds_error=False,
                    fill_value=0.0
                )

                frame_intensity = interp(twotheta_grid)

            intensity_sum += frame_intensity

            nframes_used += 1
            successful_patterns += 1
            completed_frames += 1

            frame_elapsed = time.time() - frame_start
            frame_times.append(frame_elapsed)

            # Log every frame for real-time monitoring.
            elapsed = time.time() - global_start

            if frame_times:
                average_frame_time = np.mean(frame_times)

                remaining_frames = (
                    total_frames_to_process - completed_frames
                )

                eta = remaining_frames * average_frame_time

                overall_progress = (
                    100.0
                    * completed_frames
                    / total_frames_to_process
                )

            else:
                average_frame_time = 0.0
                eta = 0.0
                overall_progress = 0.0

            log(
                f"Frame {iframe:,}/{n_frames - 1:,} "
                f"| XRD {index}/{n_xrd} "
                f"| {completed_frames:,}/{total_frames_to_process:,} "
                f"total frames ({overall_progress:.1f}%) "
                f"| peaks={len(pattern.x):,} "
                f"| frame={frame_elapsed:.2f}s "
                f"| elapsed={format_time(elapsed)} "
                f"| ETA={format_time(eta)}"
            )

        # ------------------------------------------------------
        # 6. AVERAGE AND SAVE
        # ------------------------------------------------------

        log("")
        log(f"Finished calculating XRD at {percentage}%.")

        log(f"Valid frames                    : {nframes_used:,}")
        log(f"Invalid frames                  : {expected_frames - nframes_used:,}")

        if nframes_used == 0:

            log(
                f"WARNING: no valid patterns at {percentage}%. "
                "Output skipped."
            )

            continue

        log("Averaging intensities...")

        intensity = intensity_sum / nframes_used

        max_intensity = intensity.max()

        if max_intensity > 0:

            log(
                f"Maximum averaged intensity      : "
                f"{max_intensity:.6g}"
            )

            intensity /= max_intensity

        else:

            log(
                "WARNING: averaged intensity is zero everywhere."
            )

        log("Writing output file...")

        np.savetxt(
            output_file,
            np.column_stack([
                twotheta_grid,
                intensity
            ]),
            header="2theta Intensity"
        )

        output_size = __import__("os").path.getsize(output_file)

        successful_outputs.append(output_file)

        xrd_elapsed = time.time() - xrd_start

        log(f"Saved                           : {output_file}")
        log(f"File size                       : {output_size:,} bytes")
        log(f"Frames averaged                 : {nframes_used:,}")
        log(f"XRD calculation duration        : {format_time(xrd_elapsed)}")

    # ----------------------------------------------------------
    # 7. FINAL SUMMARY
    # ----------------------------------------------------------

    total_elapsed = time.time() - global_start

    log("")
    log("=" * 70)
    log("XRD SERIES COMPLETED")
    log("=" * 70)

    log(f"Requested XRD patterns           : {n_xrd}")
    log(f"Output files created             : {len(successful_outputs)}")
    log(f"Successful frame calculations    : {successful_patterns:,}")
    log(f"Frames without diffraction peaks  : {failed_patterns:,}")
    log(f"Total execution time             : {format_time(total_elapsed)}")

    log("Output files:")

    for filename in successful_outputs:
        log(f"  - {filename}")

    log("=" * 70)
