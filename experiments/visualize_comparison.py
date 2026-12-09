"""Visualize GP and baseline caves side by side for qualitative inspection."""

import json

from src.cellular_automaton import run_ca
from src.gp_representation import evaluate_tree, tree_from_dict, tree_to_string
from src.initialization import generate_initial_grid
from src.visualization import visualize_interactive_comparison

from experiments.config import load_config
from experiments.rules import make_baseline_rule


def main() -> None:
    config = load_config()
    model_path = config.paths.results_path / "best_tree.json"
    baseline_rule = make_baseline_rule(
        config.baseline.keep_rock_if_n_less_than
    )

    # Carica il miglior individuo ottenuto dal GP
    with model_path.open("r", encoding="utf-8") as file:
        best_tree = tree_from_dict(json.load(file))

    print(f"GP rule: {tree_to_string(best_tree)}")

    # Genera la stessa griglia iniziale per entambi
    initial_grid = generate_initial_grid(
        dimensions=config.grid.dimensions,
        num_seeds=config.grid.air_seed_count,
        min_distance=config.grid.min_chebyshev_distance,
        seed=config.visualization.seed,
    )

    # Esegue il CA di base
    baseline_grid, baseline_steps = run_ca(
        initial_grid,
        baseline_rule,
        max_steps=config.ca.max_steps,
    )

    # Esegue il CA evoluto con GP
    def gp_rule(n: int) -> bool:
        return bool(evaluate_tree(best_tree, n))

    gp_grid, gp_steps = run_ca(
        initial_grid,
        gp_rule,
        max_steps=config.ca.max_steps,
    )

    print(f"Baseline steps: {baseline_steps}")
    print(f"GP steps: {gp_steps}")

    # Mostra le caverne affiancate
    # visualize_comparison(baseline_grid, gp_grid)
    visualize_interactive_comparison(baseline_grid, gp_grid)


if __name__ == "__main__":
    main()