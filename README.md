# FULLMAP Analysis Package

A Python workflow for analysing molecular-dynamics simulations of battery materials, currently focused on Li–Mn–O systems such as Li₂MnO₃.

The package processes LAMMPS trajectories and thermodynamic logs, performs per-structure analyses, averages selected results across structures, and generates plots.

## Workflow at a glance

The main entry point is `run_analysis.py`. For each system configured in `config/analysis_config.py`, it:

1. Finds the `Structure_*` directories under the configured trajectory directory.
2. Converts each structure's LAMMPS data file to CIF and generates reference sites.
3. Runs the selected analyses independently for each structure, in parallel.
4. Stops before averaging if any structure analysis fails.
5. Averages enabled results across structures.
6. Moves averaged data files into the results directory and generates plots.

The HPC entry point is `run_analysis_hpc.py`; it currently follows the same pipeline and uses the same configuration. Adjust its worker count to match the resources allocated to the job.

See [docs/WORKFLOW.md](docs/WORKFLOW.md) for directory layout, configuration, inputs, outputs, and analysis details.

## Requirements

The workflow uses Python and scientific packages including:

- NumPy
- MDAnalysis
- pymatgen
- Matplotlib

Install the required packages in the Python environment used to run the workflow. The repository does not yet provide a pinned environment or packaging metadata, so dependencies and versions should be managed by the user.

## Configure a run

Edit:

- `config/analysis_config.py` — input paths, system names, trajectory/topology/log filenames, atom-type mapping, timestep, and analysis parameters.
- `config/analysis_selection.py` — enable or disable analyses for each structure.
- `config/averaging_selection.py` — enable or disable averaging operations across structures.

The default paths and system names in the configuration are examples for the current project layout. Check them against your own simulation directories before running.

## Run

From the repository root:

```bash
python run_analysis.py
```

On an HPC allocation, run the HPC entry point using the site's normal job-submission procedure:

```bash
python run_analysis_hpc.py
```

Both scripts expect to be launched from the repository root because paths are resolved relative to the current working directory.

## Repository layout

```text
config/
  analysis_config.py       # Paths and numerical parameters
  analysis_selection.py    # Per-structure analysis switches
  averaging_selection.py   # Averaging switches
src/
  analysis.py              # Per-structure analysis driver
  average_analysis.py      # Cross-structure averaging driver
  plot.py                  # Plot generation
  analysis/                # Analysis implementations
  averaging/               # Averaging implementations
run_analysis.py            # Main pipeline
run_analysis_hpc.py        # HPC pipeline entry point
data_to_cif.py             # LAMMPS data -> CIF preprocessing
create_sites.py            # Reference-site generation
analysis.md                # Analysis catalogue
docs/WORKFLOW.md           # Operational documentation
```

## Current scope and limitations

The package is a research workflow under active development. Analysis switches and averaging switches are separate: enabling an analysis does not automatically enable its averaging step. Some analyses are experimental or require validation on representative trajectories. The switches named `RUN_VOLUME`, `RUN_COLLECTIVE_DIFFUSION`, and `RUN_DIFFUSION_NETWORK` are placeholders and are not implemented.

Generated Python cache files (`__pycache__` and `.pyc`) are not required to run the package and should not be treated as source files.
