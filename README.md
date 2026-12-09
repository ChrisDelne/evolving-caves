# Evolving Cellular Automata Rules for 3D Cave Generation

This project investigates whether **Genetic Programming (GP)** can evolve local
rules for a three-dimensional **Cellular Automaton (CA)** to generate cave-like
structures.

The GP does not create cave maps directly. It evolves a Boolean function that
the CA applies to rock voxels; the resulting structure emerges over repeated
simulation steps.  

## Repository layout

```text
evolving-caves/
├── src/          CA, GP, fitness, morphology and visualization modules
├── experiments/  scripts for baseline, evolution, evaluation and analysis
├── tests/        automated tests for the core modules and analyses
├── configs/      shared, validated experiment settings
├── results/      saved experiment outputs
└── docs/         project overview and module responsibilities
```

See the [project overview](docs/project_overview.md) for the experimental
background, results, limitations and possible extensions. See
[responsibilities](docs/responsibilities.md) for the responsibilities of the
individual modules and experiment scripts.

## How it works

- The CA grid has dimensions `24 × 16 × 24`. Voxels are represented as `0`
  (air) or `1` (rock).
- Each initial grid contains five randomly placed air seeds. Their positions
  are reproducible from a random seed, kept at least three cells apart by
  Chebyshev distance, and do not touch the fixed rock boundary.
- The CA uses a 26-neighbour Moore neighbourhood and synchronous updates.
  Excavation is irreversible: air remains air.
- The CA handles the cases with 25 and 26 rock neighbours directly. GP evolves
  the rule for rock voxels with 0–24 rock neighbours, using Boolean expression
  trees built from integer comparisons and `AND`, `OR`, and `NOT`.
- Evolution selects rules using tournament selection, subtree crossover and
  mutation, with elitism.

The fitness combines air density and connectivity:

`fitness = 0.4 × density_fitness + 0.6 × connectivity`

The density target is 35% of the interior grid. Connectivity is the fraction
of all air voxels belonging to the largest air component, using 6-neighbour
connectivity. During training, each individual is evaluated on the same five
initial grids (seeds `101–105`). The best evolved rule is then evaluated on ten
separate test grids (seeds `201–210`).

## Requirements

- Python 3.14 or newer
- [uv](https://docs.astral.sh/uv/getting-started/installation/)

From the repository root, synchronize the environment from the locked
dependencies:

```bash
uv sync --locked
```

Run the test suite with:

```bash
uv run python -m pytest
```

## Configure an experiment

Edit [`configs/default.toml`](configs/default.toml) to change shared experiment
settings. Its sections cover grid and seed placement, CA step limit, GP
population and operator parameters, fitness target and weights, training/test
seeds, baseline threshold, visualization seed, and results directory.
Experiment scripts load this file through [`experiments/config.py`](experiments/config.py);
the run's effective settings are saved as `experiment_config.json` alongside
the results.

Some model choices are intentionally fixed in code rather than exposed as run
settings. The TOML comments point to their locations: for example, the CA
neighbourhood and special transitions are in `src/cellular_automaton.py`, the
GP grammar and allowed operators are in `src/gp_representation.py`, and the
6-neighbour air connectivity is in `src/metrics.py`. Output filenames and
formats are defined by the corresponding scripts in `experiments/`.

## Run the experiments

Run commands from the repository root so that the project modules and
`results/` paths resolve correctly.

### Optional: run the single-scenario baseline

This runs the manually defined rule `n < 22` on one initial grid (seed `42`),
prints basic results and opens a visualization:

```bash
uv run python -m experiments.baseline
```

To evaluate the baseline on the five training scenarios instead:

```bash
uv run python -m experiments.evaluate_baseline
```

### Evolve and evaluate a rule

First run the evolutionary experiment. It generates the training scenarios,
evolves the population and saves the best rule and run history:

```bash
uv run python -m experiments.run_evolution
```

Then evaluate the saved rule on the independent test scenarios:

```bash
uv run python -m experiments.evaluate
```

Compare the evolved rule with the baseline on the same test scenarios:

```bash
uv run python -m experiments.compare_baseline
```

### Further analysis and visualization

These scripts use the saved best tree; robustness analysis also requires the
comparison output from the previous step.

```bash
uv run python -m experiments.analyze_robustness
uv run python -m experiments.analyze_morphology
uv run python -m experiments.analyze_rule
uv run python -m experiments.visualize_comparison
```

The visualization scripts open Matplotlib windows. They display results rather
than saving image files automatically.

## Results

Experiment outputs are written to `results/evolution_run/`. The evolution run
creates the best tree and readable rule, the generation history, and an
experiment configuration snapshot. Evaluation and analysis scripts add test,
comparison, morphology and robustness results to the same directory.

The scripts use fixed output paths, so rerunning an experiment can overwrite
previous results. Copy or archive a run's output directory first if you need to
preserve it.
