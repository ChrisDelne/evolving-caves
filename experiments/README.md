# Experiment Questions and Guide

The root README provides a quick visual preview. This guide explains which
scientific questions the experiment scripts address and how to reproduce the
main analyses.

The helper modules `config.py` and `rules.py` are imported by the scripts; they
are not commands to run directly.

The [root README](../README.md) shows how to preview the saved rule without
running the GP training.

## Main scientific questions

| Question | Script | Main output |
| --- | --- | --- |
| Can Genetic Programming evolve a rule with high fitness on the training scenarios? | `run_evolution.py` | Best rule, generation history and run configuration |
| Does the evolved rule retain its performance on scenarios not used for training? | `compare_gp_with_baseline.py` | GP test metrics in `test_results.json` |
| Does the GP rule outperform the baseline on the same scenarios? | `compare_gp_with_baseline.py` | Paired comparison in `baseline_comparison.json` |

The last two questions use the same test scenarios. The script evaluates each
rule once per scenario and reuses the results for both the independent test
evaluation and paired comparison. Descriptive variability statistics are
produced in `robustness_analysis.json`; they are not a separate experiment and
do not establish universal robustness.

## Reproduce the main analyses

From the repository root, run the GP training and evaluate the saved rule
against the baseline:

```bash
uv run python -m experiments.run_evolution
uv run python -m experiments.compare_gp_with_baseline
```

The evaluation uses the held-out test seeds in `configs/default.toml` and
compares both rules on identical initial grids.

## Additional analysis

These analyses add context to the main results but are not required to run the
training and paired test:

- **Cave morphology:** compare component counts, endpoints and junctions.
  These are descriptive metrics and are not part of the fitness.

  ```bash
  uv run python -m experiments.analyze_morphology
  ```

- **Rule interpretation:** inspect the best tree and its truth table against
  the baseline. This reads the saved tree and does not run new CA simulations.

  ```bash
  uv run python -m experiments.interpret_evolved_rule
  ```

- **Visual comparison:** inspect one baseline and GP scenario interactively.
  This is the same preview command introduced in the
  [root README](../README.md); it is not saved automatically.

## Optional baseline checks

These scripts are demonstrations or supplementary checks, not part of the
main scientific workflow:

- **Single-scenario baseline demo:**

  ```bash
  uv run python -m experiments.baseline_demo
  ```

- **Baseline on the training scenarios:**

  ```bash
  uv run python -m experiments.evaluate_baseline_training
  ```

## Output files

Experiment outputs are written to the directory set in
`configs/default.toml` (by default, `results/evolution_run/`):

- `run_evolution.py` writes `best_tree.json`, `best_rule.txt`,
  `evolution_history.csv` and `experiment_config.json`.
- `compare_gp_with_baseline.py` writes `test_results.json`,
  `baseline_comparison.json` and `robustness_analysis.json`.
- `analyze_morphology.py` writes `morphology_analysis.json`.
- Visualization scripts display plots but do not save image files.

The scripts overwrite their corresponding output files when rerun. Archive
the results directory first if you need to preserve a previous run.
