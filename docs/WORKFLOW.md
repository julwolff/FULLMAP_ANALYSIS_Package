# Workflow and implementation reference

This document describes the behaviour of the current scripts. It is intended to complement the scientific analysis catalogue in [analysis.md](../analysis.md).

## 1. Pipeline

Run `python run_analysis.py` from the repository root. The script reads `config/analysis_config.py` and loops over each entry in `SUB_WORK_DIR`.

For each system, the configured trajectory directory is:

```text
WORK_DIR / system / TRAJ_DIR
```

Within that directory, every subdirectory whose name starts with `Structure_` is treated as an independent structure.

### Per-structure stage

Each structure is processed in a separate worker (up to `MAX_WORKERS` concurrently):

1. `data_to_cif.py` is run from the structure directory to convert the LAMMPS data input into `structure.cif`.
2. `create_sites.py structure.cif` generates `sites.dat`.
3. `src/analysis.py` loads the configured topology, trajectory, and log and executes the analyses enabled in `config/analysis_selection.py`.
4. Standard output and errors are written to `Structure_*/logs/analysis.log`.

If any structure fails, the pipeline raises an error and cancels averaging for that system. This avoids silently averaging an incomplete set of structures.

### Averaging and plots

After all structures have completed successfully:

1. `src/average_analysis.py` collects files from `Structure_*/` and executes the operations enabled in `config/averaging_selection.py`.
2. Files named `avg_*.dat` and `avg_*.png` are moved to the configured destination directory (default: `TRAJ/`).
3. `src/plot.py` is run from that destination directory.

The workflow is sequential between systems in `SUB_WORK_DIR`; parallelism is applied to structures within one system.

## 2. Configuration

### `config/analysis_config.py`

Main settings currently include:

| Setting | Purpose |
|---|---|
| `WORK_DIR` | Root directory containing simulation systems |
| `SUB_WORK_DIR` | System subdirectories to process |
| `TRAJ_DIR` | Trajectory/results directory inside each system |
| `DESTINATION_DIR` | Subdirectory receiving averaged results |
| `TRAJ_FILE_NAME` | LAMMPS trajectory filename |
| `TOPOLOGY_FILE` | LAMMPS topology/data filename |
| `LOG_FILE` | Thermodynamic log filename |
| `REFERENCE_CIF` | Configured reference CIF filename |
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

The `AVERAGING` dictionary independently controls cross-structure aggregation. A result must be generated in each structure and its averaging key must be enabled for an aggregate to be produced. Review this dictionary whenever changing `analysis_selection.py`.

## 3. Inputs and outputs

Each `Structure_*` directory is expected to contain the configured topology/data file, trajectory, and thermodynamic log. The preprocessing stage writes `structure.cif` and `sites.dat` there. Individual analysis outputs are also written in the structure directory; diagnostic logs are placed in `logs/analysis.log`.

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

The cross-structure aggregation is implemented in `src/averaging/LCA.py` and called by `src/average_analysis.py` when `AVERAGING["LCA"]` is true. It reads the per-structure `LCA.dat` files, reduces each formula to its simplest integer ratio (for example, `Li4Mn2O8` to `Li2Mn1O4`), sums counts for equivalent reduced formulas, and writes `avg_LCA.dat`.

Note that LCA generation and LCA averaging are controlled separately. Set both `RUN_LCA = True` and `AVERAGING["LCA"] = True` to obtain the aggregate.

## 5. Dispersion-distance analysis and averaging

The per-structure dispersion analysis is controlled by `RUN_DISPERTION` and writes `dispertion_distances.dat`. The current aggregation path in `src/average_analysis.py` imports `average_dispertion` from `src/averaging/dispertion.py`; it reads the fifth data column (zero-based index 4), builds a normalized histogram, and writes `avg_dispertion.dat`.

There is also a separate file, `src/averaging/untitled0.py`, containing another implementation of `average_dispertion`. **It is not imported by the current averaging driver**, so it is currently a standalone/unused duplicate rather than part of the active pipeline. Do not edit that file expecting the normal workflow to use it; update `src/averaging/dispertion.py` for changes to the active averaging behaviour. The file should be renamed, consolidated, or removed in a future cleanup after confirming it has no external use.

## 6. Important operational notes

- Launch from the repository root; the scripts derive paths from the current working directory.
- Check all configured paths and system names before running.
- Match the worker count to available CPU resources. The current `MAX_WORKERS` is 5 in both entry points.
- The regular and HPC entry points currently contain nearly identical pipeline logic. Keep them synchronised when changing workflow behaviour.
- The analysis and averaging selection files are independent; verify both before interpreting missing aggregate outputs.
- The workflow has not been validated here against a fresh simulation dataset. Run a small representative test before relying on scientific results.
