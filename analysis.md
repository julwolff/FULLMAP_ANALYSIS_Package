# Analysis catalogue

## Purpose and scope

This document describes the scientific analyses available or envisaged in FULLMAP_ANALYSIS_Package, a workflow currently focused on molecular-dynamics simulations of lithium manganese oxide materials, including Li–Mn–O systems such as Li₂MnO₃.

It is a scientific reference, not a guarantee that every analysis is implemented, enabled by default, or validated for production use. Operational details—including entry points, configuration, folder layout, and output handling—are maintained in [docs/WORKFLOW.md](docs/WORKFLOW.md). Contribution and extension instructions are in [contributing.md](contributing.md).

## 1. Implementation status

The following status labels are used throughout this catalogue:

- **Implemented in the current analysis driver**: a `RUN_*` switch is present in `config/analysis_selection.py` and the driver calls the corresponding routine.
- **Implemented as a post-processing/averaging operation**: the aggregation code exists in `src/average_analysis.py` and its modules. It requires the appropriate per-structure output files.
- **Planned or not connected**: the scientific analysis may be useful, but it is not currently exposed as a complete executable analysis in the main driver.
- **Requires validation**: code exists, but its numerical behaviour and scientific assumptions still need testing on representative trajectories.

The per-structure switches and averaging switches are independent. Enabling an analysis does not automatically enable averaging, and enabling averaging does not generate missing per-structure inputs.

## 2. Analyses currently connected to the per-structure driver

The current per-structure driver is `src/analysis.py`. It reads the trajectory and executes the routines selected in `config/analysis_selection.py`.

| Analysis | Switch | Purpose | Status / notes |
|---|---|---|---|
| Energy extraction | `RUN_ENERGY` | Extract thermodynamic energy data from the MD log | Connected; requires the configured log file |
| Mean-squared displacement | `RUN_MSD` | Calculate species-resolved MSD and associated transport information | Connected; currently disabled by default |
| Density profile along z | `RUN_DENSITY_Z` | Calculate z-resolved density profiles for Li, Mn, and O | Connected; enabled by default |
| Dispersion distances | `RUN_DISPERTION` | Calculate the configured atom-selection dispersion-distance output | Connected; historical spelling retained in the switch |
| Segmented RDF | `RUN_RDF` | Calculate RDF information over trajectory segments | Connected; currently disabled by default |
| Cumulative RDF | `RUN_RDF_CUMUL` | Calculate cumulative RDF information | Connected; currently disabled by default |
| Coordination | `RUN_COORDINATION` | Calculate coordination using the configured selection and cutoff | Connected; currently disabled by default |
| Distortion | `RUN_DISTORTION` | Calculate local structural distortion around selected centres | Connected; currently disabled by default |
| Site assignment | `RUN_SITE_ASSIGNMENT` | Assign atoms to reference crystallographic sites over the trajectory | Connected; requires generated/reference site data |
| X-ray diffraction | `RUN_XRD` | Calculate an XRD series from trajectory windows | Connected; currently disabled by default |
| Local composition analysis | `RUN_LCA` | Sample local chemical compositions using the configured sampling procedure | Connected; currently disabled by default |
| Coordination profile along z | `RUN_COORDINATION_Z` | Calculate coordination as a function of the z coordinate | Connected; currently disabled by default |

The names and defaults above describe the current configuration and may change. Check `config/analysis_selection.py` before launching a run.

### 2.1 Important interpretation notes

- **MSD and diffusion:** a transport coefficient requires a justified fitting interval and correct time conversion. Do not interpret an MSD curve as a diffusion coefficient without checking the fitting regime, dimensionality, and sampling.
- **Density along z:** the current driver invokes the calculation separately for Li, Mn, and O. Check the binning, normalization, cell geometry, and units before comparing profiles.
- **RDF and coordination:** results depend on atom selections, periodic-boundary handling, cutoffs, and trajectory sampling. Record these choices when reporting results.
- **Site assignment:** assignment is based on the implemented geometric/reference-site procedure. An assignment alone does not establish a stable point defect; inspect assignment distances and the reference structure.
- **XRD:** simulated patterns depend on the selected frames, wavelength, angular range, and implementation settings. Keep these consistent when comparing systems.
- **LCA:** the current driver uses a configured sampling-box size and samples the last trajectory frame. The sampling seed is currently not fixed, so repeated runs may not produce identical sampled boxes.
- **Dispersion:** the switch retains the existing spelling `RUN_DISPERTION`; preserve this spelling when configuring the current code.

## 3. Cross-structure averaging and post-processing

Cross-structure operations are controlled independently by the `AVERAGING` dictionary in `config/averaging_selection.py` and executed by `src/average_analysis.py`.

The averaging driver currently provides routines for the following output families:

| Output family / operation | Averaging key | Expected per-structure input (basename) |
|---|---|---|
| Li MSD | `msd_Li` | `msd_Li.dat` |
| Mn MSD | `msd_Mn` | `msd_Mn.dat` |
| O MSD | `msd_O` | `msd_O.dat` |
| Segmented RDF | `rdf_evolution` | `rdf_evolution.dat` |
| Mn coordination | `coord_Mn` | `coord_Mn.dat` |
| Coordination-number distribution | `coord_distrib` | `Mn_coordination_distribution.dat` |
| Distortion | `distortion` | `distortion.dat` |
| Energy | `energy` | `energy.dat` |
| Diffusion | `diffusion` | `diffusion.dat` |
| Site occupation statistics | `site_occupancy` | `site_assignment.dat` |
| Residence time | `residence_time` | `residence_time.dat` |
| Site changes | `count_sites_change` | `site_assignment.dat` |
| Site-transition matrix | `matrix_jumps` | `site_assignment.dat` |
| XRD series | `xrd` | `xrd_*.dat` |
| Local composition | `LCA` | `LCA.dat` |
| Dispersion | `dispertion` | `dispertion_distances.dat` |
| Coordination profile | `coord_matrix` | `coord_Mn_z.dat` |
| Density profiles | `density` | `density_Li_evolution.dat`, `density_Mn_evolution.dat`, `density_O_evolution.dat` |

The exact input availability depends on which per-structure switches were enabled and on the outputs produced by the corresponding routines. The averaging driver reports missing inputs and skips an operation when no input files are available; check warnings where only some selected structures contain an expected file.

### 3.1 Averaging range

The selected structure range is configured in `config/analysis_config.py` using `AVERAGE_STRUC`:

- `AVERAGE_STRUC = (1, 5)`: include `Structure_1` through `Structure_5`, inclusive.
- `AVERAGE_STRUC = (3, 8)`: include `Structure_3` through `Structure_8`, inclusive.
- `AVERAGE_STRUC = None`: include all available `Structure_<number>` directories.

This setting affects aggregation only. The main workflow still preprocesses and analyses all available structure directories. Every requested folder in the averaging range must exist.

## 4. Site-related quantities: interpretation

Site assignment can provide the input for several distinct analyses. They should not be conflated:

- **Occupation:** counts or fractions of atoms assigned to each crystallographic site or site class.
- **Antisite classification:** identifies assignments where the atom species differs from the species associated with the reference site. The precise column schema and reference-species definition must be checked against the site-assignment writer.
- **Site changes and transitions:** compare assignments across frames to count changes or build a transition matrix.
- **Residence time:** measures how long an atom remains associated with a site under the event definition used by the implementation.

These quantities depend on the reference-site construction, assignment cutoff, treatment of unassigned atoms, trajectory sampling interval, and handling of periodic boundaries. Always report these settings and verify the site-assignment file schema before interpreting or post-processing it.

The current averaging driver includes post-processing routines for site occupation, residence time, site changes, and transition matrices. This does not imply that every associated scientific diagnostic has a separate end-to-end validation or a dedicated `RUN_*` switch.

## 5. Additional scientific analyses and planned directions

The following analyses are scientifically relevant extensions, but should not be presented as complete features of the current main workflow unless a corresponding implementation is added, connected, and tested.

### 5.1 Migration networks

A migration network represents crystallographic sites as nodes and observed transitions as edges. Possible outputs include transition counts, normalized edge weights, and connectivity descriptors. A robust implementation needs a documented event definition, persistent atom IDs, consistent site labels, and a sampling interval sufficient to resolve the relevant motion.

### 5.2 Jump frequencies and event analysis

Jump frequencies quantify transitions per unit time or per atom. Their interpretation depends on how a jump is detected, whether a residence-time criterion is used, and whether multiple transitions can occur between saved frames. These choices must be explicit before rates are compared.

### 5.3 Structure–transport correlations

Structural descriptors such as coordination, local composition, site occupation, or antisite fraction can be compared with MSD, diffusion, or transition statistics. Correlation does not establish causation. Comparisons should control for temperature, vacancy concentration, simulation length, cell size, initial configuration, and analysis window.

### 5.4 Thermodynamic stability diagnostics

Temperature and energy time series can be used to inspect equilibration, drift, and simulation-stage boundaries. A stable temperature alone does not prove equilibration or validate the force field. Diagnostics should be interpreted in the context of the ensemble, thermostat/barostat, constraints, and simulation protocol.

## 6. Shared input data and scientific conventions

### 6.1 Trajectory

A trajectory supplies atomic coordinates over time and may also contain atom types and cell information.

For displacement, jump tracking, and time-dependent structural properties:

- atom identifiers must remain consistent between frames;
- periodic-cell information must be available;
- the timestep and saved-frame interval must be known;
- heating, cooling, equilibration, and production stages should be treated separately when their dynamics are not comparable.

### 6.2 Topology and atom mapping

The workflow uses a LAMMPS topology/data file and trajectory. The current example mapping in `config/analysis_config.py` is type 1 = Li, type 2 = Mn, and type 3 = O. This mapping must agree with the simulation inputs.

### 6.3 Site reference

Site-based calculations depend on a reference structure and the site data generated during preprocessing. The reference cell, coordinate convention, periodicity, site labels, and species associated with each site must be consistent with the trajectory.

### 6.4 Thermodynamic log

Energy extraction reads the configured MD log file. The required file and its columns depend on the writer and log format. Do not assume column meanings or units without checking the parser and source log.

## 7. Reproducibility checklist

For every reported result, retain:

- simulation identifier and material composition;
- vacancy concentration and initial-configuration identifier;
- temperature and simulation stage;
- topology and trajectory filenames;
- frame range and saved-frame interval;
- timestep and units;
- reference-site file and assignment settings, where relevant;
- cutoffs and neighbour definitions;
- normalization definitions;
- averaging range and enabled averaging keys;
- analysis software revision and configuration;
- fitting interval and uncertainty method for transport quantities.

## 8. Documentation status

This catalogue separates currently connected calculations from post-processing capabilities and potential future work. It should be updated whenever an analysis is added, removed, renamed, or scientifically redefined.

Before describing a calculation as production-ready, validate it on representative data and document its exact input schema, output schema, units, default parameters, assumptions, and known limitations.
