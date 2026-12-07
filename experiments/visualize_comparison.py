import json
from pathlib import Path

from src.cellular_automaton import run_ca
from src.gp_representation import evaluate_tree, tree_from_dict, tree_to_string
from src.initialization import generate_initial_grid
from src.visualization import visualize_interactive_comparison

SEED = 201
MAX_STEPS = 20
MODEL_PATH = Path("results/evolution_run/best_tree.json")


def baseline_rule(n: int) -> bool:
    return n < 22


def main() -> None:
    # Carica il miglior individuo ottenuto dal GP
    with MODEL_PATH.open("r", encoding="utf-8") as file:
        best_tree = tree_from_dict(json.load(file))

    print(f"GP rule: {tree_to_string(best_tree)}")

    # Genera la stessa griglia iniziale per entambi
    initial_grid = generate_initial_grid(seed=SEED)

    # Esegue il CA di base
    baseline_grid, baseline_steps = run_ca(
        initial_grid,
        baseline_rule,
        max_steps=MAX_STEPS,
    )

    # Esegue il CA evoluto con GP
    def gp_rule(n: int) -> bool:
        return bool(evaluate_tree(best_tree, n))

    gp_grid, gp_steps = run_ca(
        initial_grid,
        gp_rule,
        max_steps=MAX_STEPS,
    )

    print(f"Baseline steps: {baseline_steps}")
    print(f"GP steps: {gp_steps}")

    # Mostra le caverne affiancate
    # visualize_comparison(baseline_grid, gp_grid)
    visualize_interactive_comparison(baseline_grid, gp_grid)


if __name__ == "__main__":
    main()