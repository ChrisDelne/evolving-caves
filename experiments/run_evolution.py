
import csv
import json
from pathlib import Path

from src.evolution import (
    generate_initial_population,
    run_evolution,
)
from src.gp_representation import tree_to_dict, tree_to_string
from src.initialization import generate_initial_grid


# Configurazione dell'esperimento
POPULATION_SIZE = 30
GENERATIONS = 30
MAX_STEPS = 20

TRAINING_SEEDS = [101, 102, 103, 104, 105]

POPULATION_SEED = 42
EVOLUTION_SEED = 42

ELITE_COUNT = 2
CROSSOVER_PROBABILITY = 0.7
MAX_DEPTH = 5
TOURNAMENT_SIZE = 3

RESULTS_DIR = Path("results") / "evolution_run"


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    print("=== GENETIC PROGRAMMING: CAVE GENERATION ===")

    print("\nGenerating training scenarios...")

    training_grids = [
        generate_initial_grid(seed=seed)
        for seed in TRAINING_SEEDS
    ]

    print(f"Training scenarios: {len(training_grids)}")
    print(f"Training seeds: {TRAINING_SEEDS}")

    print("\nGenerating initial population...")

    initial_population = generate_initial_population(
        seed=POPULATION_SEED,
    )

    if len(initial_population) != POPULATION_SIZE:
        raise RuntimeError(
            f"Expected {POPULATION_SIZE} individuals, "
            f"got {len(initial_population)}."
        )

    print(f"Initial population: {len(initial_population)}")

    print("\nStarting evolution...")

    best_individual, history = run_evolution(
        initial_population=initial_population,
        initial_grids=training_grids,
        generations=GENERATIONS,
        seed=EVOLUTION_SEED,
        max_steps=MAX_STEPS,
        elite_count=ELITE_COUNT,
        crossover_probability=CROSSOVER_PROBABILITY,
        max_depth=MAX_DEPTH,
        tournament_size=TOURNAMENT_SIZE,
    )

    best_rule = tree_to_string(best_individual)

    # Salva la storia di generazione in un CSV
    history_path = RESULTS_DIR / "evolution_history.csv"

    with history_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "generation",
                "best_fitness",
                "mean_fitness",
                "best_fitness_std",
                "best_rule",
            ],
        )

        writer.writeheader()
        writer.writerows(history)

    # Salva la miglior regola come testo
    rule_path = RESULTS_DIR / "best_rule.txt"
    rule_path.write_text(best_rule, encoding="utf-8")

    # Salva l'intera struttura dell'albero come JSON
    tree_path = RESULTS_DIR / "best_tree.json"

    with tree_path.open("w", encoding="utf-8") as file:
        json.dump(
            tree_to_dict(best_individual),
            file,
            indent=4,
        )

    # Salva configurazione (riproducibilità)
    config = {
        "population_size": POPULATION_SIZE,
        "generations": GENERATIONS,
        "max_steps": MAX_STEPS,
        "training_seeds": TRAINING_SEEDS,
        "population_seed": POPULATION_SEED,
        "evolution_seed": EVOLUTION_SEED,
        "elite_count": ELITE_COUNT,
        "crossover_probability": CROSSOVER_PROBABILITY,
        "mutation_probability": 1.0 - CROSSOVER_PROBABILITY,
        "max_depth": MAX_DEPTH,
        "tournament_size": TOURNAMENT_SIZE,
    }

    config_path = RESULTS_DIR / "experiment_config.json"

    with config_path.open("w", encoding="utf-8") as file:
        json.dump(config, file, indent=4)

    print("\n=== SAVED RESULTS ===")
    print(f"Best rule: {best_rule}")
    print(f"History: {history_path}")
    print(f"Best rule: {rule_path}")
    print(f"Tree structure: {tree_path}")
    print(f"Configuration: {config_path}")


if __name__ == "__main__":
    main()
