# FULLMAP Analysis Package

A Python workflow for analysing molecular-dynamics simulations of battery materials, currently focused on Li–Mn–O systems such as Li₂MnO₃.

The package processes LAMMPS trajectories and thermodynamic logs, performs per-structure analyses, averages selected results across a configurable structure range, and generates plots.

## Workflow at a glance

The main entry point is `run_analysis.py`. For each system configured in `config/analysis_config.py`, it:

1. Finds folders named `Structure_<number>` under the configured trajectory directory.
2. Checks that required input files are present.
3. Converts each structure's LAMMPS data file to CIF and generates reference sites.
4. Runs the selected analyses for every structure, in parallel.
5. Stops before averaging if a structure analysis fails.
6. Averages enabled results using only the configured `AVERAGE_STRUC` range.
7. Moves averaged data files into the results directory and generates plots.
8. Prints a per-system execution summary.

The HPC entry point, `run_analysis_hpc.py`, delegates to the same workflow. Both entry points therefore use identical configuration and execution logic.

See [docs/WORKFLOW.md](docs/WORKFLOW.md) for directory layout, configuration, inputs, outputs, and analysis details.

## Requirements

The workflow uses Python and scientific packages including:

- NumPy
- MDAnalysis
- pymatgen
- Matplotlib
- ASE

Install the required packages in the Python environment used to run the workflow. The repository does not yet provide a pinned environment or packaging metadata, so dependencies and versions should be managed by the user.

## Configure a run

Edit:

- `config/analysis_config.py` — input paths, system names, trajectory/topology/log filenames, atom-type mapping, workflow settings, and analysis parameters.
- `config/analysis_selection.py` — enable or disable analyses for each structure.
- `config/averaging_selection.py` — enable or disable averaging operations across structures.

Important workflow settings in `analysis_config.py`:

- `MAX_PARALLEL_STRUCTURES = 5`: maximum number of structures analysed simultaneously.
- `AVERAGE_STRUC = (1, 5)`: average `Structure_1` through `Structure_5`, inclusive.
- `AVERAGE_STRUC = None`: average all available `Structure_<number>` folders.

The configured averaging range must exist in each system. For example, `(1, 5)` requires folders `Structure_1` to `Structure_5`.

The default paths and system names are examples for the current project layout. Check them against your simulation directories before running.

## Run

From the repository root:

```bash
python run_analysis.py
```

On an HPC allocation, use the site's normal job-submission procedure and launch:

```bash
python run_analysis_hpc.py
```

Both scripts resolve repository paths relative to their own location, so they can also be launched by providing their absolute path.

## Repository layout

```text
config/
  analysis_config.py       # Paths, workflow settings, and numerical parameters
  analysis_selection.py    # Per-structure analysis switches
  averaging_selection.py   # Averaging switches
src/
  analysis.py              # Per-structure analysis driver
  average_analysis.py      # Cross-structure averaging driver
  plot.py                  # Plot generation
  analysis/                # Analysis implementations
  averaging/               # Averaging implementations
run_analysis.py            # Shared workflow implementation
run_analysis_hpc.py        # HPC-compatible entry point
data_to_cif.py             # LAMMPS data -> CIF preprocessing
create_sites.py            # Reference-site generation
analysis.md                # Analysis catalogue
docs/WORKFLOW.md           # Operational documentation
```

## Current scope and limitations

The package is a research workflow under active development. Analysis switches and averaging switches are separate: enabling an analysis does not automatically enable its averaging step. Some analyses are experimental or require validation on representative trajectories. The switches named `RUN_VOLUME`, `RUN_COLLECTIVE_DIFFUSION`, and `RUN_DIFFUSION_NETWORK` are placeholders and are not implemented.

Generated Python cache files (`__pycache__` and `.pyc`) are not required to run the package and should not be treated as source files.
