# Contributing to FULLMAP_ANALYSIS_Package

Thank you for contributing to FULLMAP_ANALYSIS_Package. This guide describes the repository layout and the development workflow for adding analyses, changing the pipeline, or improving the documentation.

## 1. Development workflow

Work on a dedicated branch and open a pull request when the change is ready.

```bash
git checkout main
git pull
git checkout -b feature/short-description
```

Use a descriptive branch name, for example:

- `feature/add-bond-analysis`
- `fix/site-assignment-cutoff`
- `docs/update-analysis-guide`

Commit focused changes:

```bash
git add <files>
git commit -m "Describe the change"
git push -u origin feature/short-description
```

Open a pull request against `main`. Explain the motivation, the files changed, how the change was checked, and whether it changes scientific definitions or output formats.

Do not commit simulation outputs, temporary files, `__pycache__` directories, or `.pyc` files unless they are intentionally required.

## 2. Repository layout

The current project is organised as follows:

```text
config/
  analysis_config.py       # Paths, atom mappings, numerical parameters, workflow settings
  analysis_selection.py    # RUN_* switches for per-structure analyses
  averaging_selection.py   # Switches for cross-structure averaging
  plot_config.py           # Plot appearance and plot-selection switches

src/
  analysis.py              # Per-structure analysis driver
  average_analysis.py      # Cross-structure averaging driver
  plot.py                  # Plot generation
  analysis/
    dynamics/              # MSD, density profiles, dispersion, jumps, residence
    structure/             # RDF, coordination, distortion, XRD, local composition
    thermodynamics/        # Thermodynamic/log analysis
    sites/                 # Site assignment and site-related analysis
  averaging/               # Aggregation routines

run_analysis.py            # Main workflow entry point
run_analysis_hpc.py        # HPC entry point; delegates to run_analysis.py
data_to_cif.py             # LAMMPS data -> CIF preprocessing
create_sites.py            # Reference-site generation
analysis.md                # Scientific analysis catalogue
docs/WORKFLOW.md           # Operational workflow documentation
```

Configuration lives in the top-level `config/` directory. There is no `src/config/` directory.

## 3. Where changes belong

| Change | Main location |
|---|---|
| Input paths, filenames, atom types, timestep, scientific parameters | `config/analysis_config.py` |
| Enable/disable a per-structure analysis | `config/analysis_selection.py` |
| Enable/disable an averaging operation | `config/averaging_selection.py` |
| Plot appearance and plot switches | `config/plot_config.py` |
| Implement a per-structure analysis | Appropriate subpackage under `src/analysis/` |
| Connect a per-structure analysis to the pipeline | `src/analysis.py` |
| Implement an aggregation routine | `src/averaging/` |
| Connect aggregation to the workflow | `src/average_analysis.py` |
| Change orchestration, validation, parallelism, or file collection | `run_analysis.py` |
| Change the scientific explanation of an analysis | `analysis.md` |
| Change operational instructions | `README.md` or `docs/WORKFLOW.md` |

## 4. Adding a per-structure analysis

### Step 1 — Implement the calculation

Place the implementation in the relevant category:

- `src/analysis/dynamics/` for trajectory-dependent dynamical properties;
- `src/analysis/structure/` for structural descriptors;
- `src/analysis/thermodynamics/` for thermodynamic quantities;
- `src/analysis/sites/` for crystallographic-site operations.

Keep each module focused on one calculation or a closely related group of operations. Follow the naming conventions already used in that subpackage.

### Step 2 — Export the function when required

The driver imports analysis functions from the category packages. If the driver uses an import such as:

```python
from src.analysis.structure import *
```

make sure the new public function is exposed by `src/analysis/structure/__init__.py`, following the existing exports. Apply the equivalent rule to the other analysis subpackages.

### Step 3 — Add configuration parameters

Put user-adjustable scientific parameters in `config/analysis_config.py`, not as unexplained constants in the driver.

For example:

```python
BOND_CUTOFF = 3.0  # Angstrom
```

Document the physical meaning and units. Keep defaults consistent with the existing conventions and avoid changing established defaults without explaining the scientific reason.

### Step 4 — Add a selection switch

Add a boolean in `config/analysis_selection.py`:

```python
RUN_BOND_ANALYSIS = False
```

The convention is:

- `True`: run the calculation;
- `False`: skip it.

Describe the switch in the file's docstring/comments.

### Step 5 — Register it in `src/analysis.py`

Import the function through the appropriate analysis package and add a guarded execution block:

```python
if RUN_BOND_ANALYSIS:
    compute_bond_analysis(
        u,
        cutoff=BOND_CUTOFF,
    )
```

Use the loaded trajectory and configured parameters where appropriate. Ensure the output is written to the current `Structure_<number>` directory, because the workflow executes the analysis with that directory as its working directory.

## 5. Adding an averaging routine

Per-structure analysis and cross-structure averaging are separate stages. Creating an output file does not automatically make it part of the averaging workflow.

1. Implement a focused routine in `src/averaging/`.
2. Import that routine explicitly in `src/average_analysis.py`.
3. Add a corresponding key to the `AVERAGING` dictionary in `config/averaging_selection.py`.
4. Register the routine in `src/average_analysis.py`, using the existing helper functions where appropriate.
5. Confirm that it respects the selected structure directories passed by the averaging driver.

For example, the configuration key might be:

```python
AVERAGING = {
    "bond_analysis": False,
}
```

The averaging switch controls aggregation only. The corresponding `RUN_*` switch must also be enabled to generate the per-structure input files.

The selected structures are controlled by `AVERAGE_STRUC` in `config/analysis_config.py`. The range is inclusive: `(1, 5)` selects `Structure_1` through `Structure_5`; `None` selects all available structure folders.

## 6. Adding or changing plots

Plot settings belong in `config/plot_config.py`. Implement plotting functions in `src/plot.py` or a dedicated plotting module if the plotting code grows.

A plotting function should:
- read the averaged outputs from the configured results directory;
- handle missing optional inputs clearly;
- use configured figure size and resolution;
- save figures without changing the underlying numerical data.

Register the plot in the plot driver and add a corresponding configuration switch if it is independently selectable.

## 7. Output conventions

Per-structure calculations should write outputs to the current structure directory. Use descriptive, stable filenames and document:

- column names and order;
- units;
- whether the first column is a frame, timestep, time, distance, or another coordinate;
- normalization conventions;
- any header/comment lines.

Averaging routines should write clearly named `avg_*.dat` files. Preserve existing formats where possible because downstream averaging and plotting code may depend on them.

Do not silently change a scientific definition or output schema. If a format must change, update all dependent routines and document the migration.

## 8. Validation before submitting a pull request

Whenever possible, use a small representative dataset.

1. Check that the new module imports successfully.
2. Run the relevant per-structure calculation with its switch enabled.
3. Check that the expected output exists and has the documented columns, units, and dimensions.
4. Run its averaging routine on more than one structure.
5. Check the configured averaging range, including a non-default range if relevant.
6. Confirm that disabling the switch skips the calculation cleanly.
7. Check that existing analyses and output formats remain unaffected.

For workflow-level changes, test both entry points where possible:

```bash
python run_analysis.py
python run_analysis_hpc.py
```

The HPC entry point delegates to the same implementation, so orchestration changes normally belong in `run_analysis.py`.

If a full simulation dataset is not available, state clearly which checks were performed and which remain outstanding. Do not describe an unexecuted end-to-end workflow as tested.

## 9. Code and scientific documentation

- Prefer explicit, descriptive function and variable names.
- Keep scientific parameters configurable and document their units.
- Use docstrings for public functions, including inputs, outputs, units, and important assumptions.
- Avoid import-time work where practical.
- Keep analysis, averaging, plotting, and workflow orchestration responsibilities separate.
- Record assumptions and limitations, especially for site assignment, periodic boundaries, trajectory sampling, and transport fits.
- Update `analysis.md` when the scientific meaning or status of an analysis changes.
- Update `docs/WORKFLOW.md` when the operational pipeline or configuration behaviour changes.

Thank you for helping improve FULLMAP_ANALYSIS_Package.
