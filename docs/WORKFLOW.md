# Workflow and implementation reference

This document describes the behaviour of the current scripts. It complements the scientific analysis catalogue in [analysis.md](../analysis.md).

## 1. Pipeline

Run `python run_analysis.py` or `python run_analysis_hpc.py`. Both entry points call the same workflow implementation in `run_analysis.py`; they therefore share all settings and behaviour.

Repository paths are resolved relative to the location of `run_analysis.py`, not the shell's current working directory. Simulation paths in the configuration are interpreted relative to the repository root.

The workflow loops over each entry in `SUB_WORK_DIR`. For each system, the trajectory directory is:

```text
WORK_DIR / system / TRAJ_DIR
```

Only directories named exactly `Structure_<number>` are treated as structures, and they are ordered numerically.

### Validation and per-structure stage

Before starting calculations, the workflow checks that:

- the configured system and trajectory directories exist;
- at least one `Structure_<number>` directory is present;
- the configured averaging range is valid and all requested structure folders exist;
- each structure contains the configured topology and trajectory files;
- the thermodynamic log is present when energy extraction is enabled.

Each structure is then processed independently, with up to `MAX_PARALLEL_STRUCTURES` workers running concurrently:

1. `data_to_cif.py` converts the LAMMPS data input into `structure.cif`.
2. `create_sites.py structure.cif` generates `sites.dat`.
3. `src/analysis.py` loads the configured topology and trajectory and executes the analyses enabled in `config/analysis_selection.py`.
4. Standard output and errors are written to `Structure_*/logs/analysis.log`.

If any structure fails, the workflow stops and does not start averaging or plotting for that system. The error message identifies the failed structure; details are in its log file.

### Averaging and plots

After all individual structure analyses have completed successfully:

1. `src/average_analysis.py` selects the structures specified by `AVERAGE_STRUC`, collects their output files, and runs the operations enabled in `config/averaging_selection.py`.
2. Generated files named `avg_*.dat` and `avg_*.png` are moved to the configured destination directory (default: `TRAJ/` inside the trajectory directory).
3. `src/plot.py` is run from that destination directory when averaged data files are available.

The workflow is sequential between systems in `SUB_WORK_DIR`; parallelism is applied to structures within one system.

## 2. Configuration

### `config/analysis_config.py`

Main workflow settings:

| Setting | Purpose |
|---|---|
| `WORK_DIR` | Root directory containing simulation systems, relative to the repository root |
| `SUB_WORK_DIR` | System subdirectories to process |
| `TRAJ_DIR` | Trajectory/results directory inside each system |
| `DESTINATION_DIR` | Subdirectory receiving averaged results |
| `TRAJ_FILE_NAME` | LAMMPS trajectory filename |
| `TOPOLOGY_FILE` | LAMMPS topology/data filename |
| `LOG_FILE` | Thermodynamic log filename |
| `MAX_PARALLEL_STRUCTURES` | Maximum number of structures analysed simultaneously |
| `AVERAGE_STRUC` | Inclusive structure-number range used for averaging, e.g. `(1, 5)`; set to `None` to average all available structures |

For example, `AVERAGE_STRUC = (1, 5)` averages the outputs from `Structure_1`, `Structure_2`, ..., `Structure_5`. It does not restrict individual analyses: all available structures are still preprocessed and analysed. The range must be present in each configured system; missing folders produce an explicit error rather than silently changing the selected set.

Other scientific settings include:

| Setting | Purpose |
|---|---|
| `TYPE_LI`, `TYPE_MN`, `TYPE_O` | MDAnalysis selections for the three atom types |
| `TYPE_TO_ELEMENT` | Mapping from LAMMPS atom types to element symbols |
| `TIMESTEP` | Time increment used to construct the trajectory time array |
| `CUTOFF_MNO` | Cutoff used by selected coordination/distortion analyses |
| `SITE_RADIUS` | Site-assignment radius |
| `matrix_atom_type` | Species included in the site-transition matrix |
| `dispertion_atom` | Atom selection used by the dispersion-distance analysis |

The current atom mapping is type 1 = Li, type 2 = Mn, and type 3 = O. Keep this mapping consistent with the LAMMPS data and trajectory files.

### `config/analysis_selection.py`

The `RUN_*` booleans control per-structure analyses. In the current configuration, energy extraction and z-resolved density are enabled by default; most other analyses are disabled.

Implemented switches include energy, MSD, density along z, RDF, cumulative RDF, coordination, distortion, XRD, local-composition analysis (LCA), dispersion distances, coordination along z, and site assignment.

The volume, collective-diffusion, and diffusion-network switches are placeholders: enabling them only prints a not-implemented message.

### `config/averaging_selection.py`

The `AVERAGING` dictionary independently controls cross-structure aggregation. A result must be generated in a structure and its averaging key must be enabled for an aggregate to be produced. Review this dictionary whenever changing `analysis_selection.py`.

The structure range is applied consistently to all averaging routines, including XRD, LCA, density, coordination, and the standard matrix outputs.

## 3. Inputs and outputs

Each `Structure_<number>` directory is expected to contain the configured topology/data file and trajectory. The thermodynamic log is required when energy extraction is enabled. Preprocessing writes `structure.cif` and `sites.dat` there. Individual analysis outputs are also written in the structure directory; diagnostic logs are placed in `logs/analysis.log`.

Averaged outputs are initially written in the system trajectory directory, then moved into `TRAJ/` (or the configured `DESTINATION_DIR`). Plots are generated in that destination directory.

## 4. Local composition analysis (LCA)

The per-structure LCA implementation is in `src/analysis/structure/local_composition.py`. When `RUN_LCA = True`, `src/analysis.py` calls `local_composition_analysis` with:

- the loaded MDAnalysis trajectory;
- `box_size` from `config/analysis_config.py` (currently 5 Å, used for a cubic sampling box);
- 5,000 random sampling boxes;
- the configured LAMMPS-type-to-element mapping;
- output file `LCA.dat`;
- `frame="last"`, so sampling is performed on the last trajectory frame.

The method wraps atoms into the primary periodic box, randomly samples local boxes, counts Li/Mn/O atoms in each box, and converts each local composition into a formula. The random seed is currently `None`, so repeated runs are not guaranteed to sample identical box centres.

The cross-structure aggregation is implemented in `src/averaging/LCA.py` and called by `src/average_analysis.py` when `AVERAGING["LCA"]` is true. It reads the per-structure `LCA.dat` files from the configured averaging range, reduces each formula to its simplest integer ratio (for example, `Li4Mn2O8` to `Li2Mn1O4`), sums counts for equivalent reduced formulas, and writes `avg_LCA.dat`.

Note that LCA generation and LCA averaging are controlled separately. Set both `RUN_LCA = True` and `AVERAGING["LCA"] = True` to obtain the aggregate.

## 5. Dispersion-distance analysis and averaging

The per-structure dispersion analysis is controlled by `RUN_DISPERTION` and writes `dispertion_distances.dat`. The current aggregation path in `src/average_analysis.py` imports `average_dispertion` from `src/averaging/dispertion.py`; it reads the fifth data column (zero-based index 4), builds a normalized histogram, and writes `avg_dispertion.dat`.

There is also a separate file, `src/averaging/untitled0.py`, containing another implementation of `average_dispertion`. **It is not imported by the current averaging driver**, so it is currently a standalone/unused duplicate rather than part of the active pipeline. Do not edit that file expecting the normal workflow to use it; update `src/averaging/dispertion.py` for changes to the active averaging behaviour. The file should be renamed, consolidated, or removed in a future cleanup after confirming it has no external use.

## 6. Important operational notes

- The entry points resolve repository paths relative to their own location; simulation paths in the configuration are relative to the repository root.
- Check all configured paths, system names, and structure ranges before running.
- Set `MAX_PARALLEL_STRUCTURES` according to the CPU resources available to the job.
- The local and HPC entry points share one implementation; workflow changes only need to be made in `run_analysis.py`.
- The analysis and averaging selection files are independent; verify both before interpreting missing aggregate outputs.
- The workflow has not been validated here against a fresh simulation dataset. Run a small representative test before relying on scientific results.
