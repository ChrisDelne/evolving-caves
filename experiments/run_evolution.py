
"""Research question: can GP evolve a rule with high training fitness?"""

import csv
import json

from src.evolution import (
    generate_initial_population,
    run_evolution,
)
from src.gp_representation import tree_to_dict, tree_to_string
from src.initialization import generate_initial_grid

from experiments.config import load_config


def main() -> None:
    config = load_config()
    results_dir = config.paths.results_path
    results_dir.mkdir(parents=True, exist_ok=True)

    print("=== GENETIC PROGRAMMING: CAVE GENERATION ===")

    print("\nGenerating training scenarios...")

    training_grids = [
        generate_initial_grid(
            dimensions=config.grid.dimensions,
            num_seeds=config.grid.air_seed_count,
            min_distance=config.grid.min_chebyshev_distance,
            seed=seed,
        )
        for seed in config.scenarios.training_seeds
    ]

    print(f"Training scenarios: {len(training_grids)}")
    print(f"Training seeds: {config.scenarios.training_seeds}")

    print("\nGenerating initial population...")

    initial_population = generate_initial_population(
        seed=config.gp.population_seed,
        max_attempts=config.gp.operator_attempts,
        population_size=config.gp.population_size,
        min_depth=config.gp.minimum_target_depth,
        max_depth=config.gp.max_depth,
    )

    if len(initial_population) != config.gp.population_size:
        raise RuntimeError(
            f"Expected {config.gp.population_size} individuals, "
            f"got {len(initial_population)}."
        )

    print(f"Initial population: {len(initial_population)}")

    print("\nStarting evolution...")

    best_individual, history = run_evolution(
        initial_population=initial_population,
        initial_grids=training_grids,
        generations=config.gp.generations,
        seed=config.gp.evolution_seed,
        max_steps=config.ca.max_steps,
        elite_count=config.gp.elite_count,
        crossover_offspring_fraction=config.gp.crossover_offspring_fraction,
        max_depth=config.gp.max_depth,
        tournament_size=config.gp.tournament_size,
        max_subtree_depth=config.gp.mutation_subtree_depth,
        max_attempts=config.gp.operator_attempts,
        air_density_target=config.fitness.air_density_target,
        density_weight=config.fitness.density_weight,
        connectivity_weight=config.fitness.connectivity_weight,
    )

    best_rule = tree_to_string(best_individual)

    # Salva la storia di generazione in un CSV
    history_path = results_dir / "evolution_history.csv"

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
    rule_path = results_dir / "best_rule.txt"
    rule_path.write_text(best_rule, encoding="utf-8")

    # Salva l'intera struttura dell'albero come JSON
    tree_path = results_dir / "best_tree.json"

    with tree_path.open("w", encoding="utf-8") as file:
        json.dump(
            tree_to_dict(best_individual),
            file,
            indent=4,
        )

    # Salva configurazione (riproducibilità)
    config_path = results_dir / "experiment_config.json"

    with config_path.open("w", encoding="utf-8") as file:
        json.dump(config.to_dict(), file, indent=4)

    print("\n=== SAVED RESULTS ===")
    print(f"Best rule: {best_rule}")
    print(f"History: {history_path}")
    print(f"Best rule: {rule_path}")
    print(f"Tree structure: {tree_path}")
    print(f"Configuration: {config_path}")


if __name__ == "__main__":
    main()
