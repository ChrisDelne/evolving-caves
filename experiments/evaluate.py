
import json
from pathlib import Path

from src.gp_representation import tree_from_dict, tree_to_string, evaluate_tree
from src.initialization import generate_initial_grid
from src.cellular_automaton import run_ca
from src.metrics import (
    calculate_air_density,
    calculate_connectivity,
    calculate_fitness,
    analyze_air_components,
)

TEST_SEEDS = list(range(201, 211))
MAX_STEPS = 20

MODEL_PATH = Path("results/evolution_run/best_tree.json")


def main() -> None:
    print("=== BEST GP RULE: INDEPENDENT TEST ===")

    # Load the evolved tree.
    with MODEL_PATH.open("r", encoding="utf-8") as file:
        tree_data = json.load(file)

    best_tree = tree_from_dict(tree_data)

    print(f"\nLoaded rule: {tree_to_string(best_tree)}")

    def evolved_rule(n: int) -> bool:
        return evaluate_tree(best_tree, n)

    results = []

    print("\nEvaluating independent test scenarios...")

    for index, seed in enumerate(TEST_SEEDS, start=1):
        initial_grid = generate_initial_grid(seed=seed)

        final_grid, steps = run_ca(
            initial_grid,
            evolved_rule,
            max_steps=MAX_STEPS,
        )

        density = calculate_air_density(final_grid)
        connectivity = calculate_connectivity(final_grid)
        fitness = calculate_fitness(final_grid)

        components, largest_component, air_voxels = (
            analyze_air_components(final_grid)
        )

        results.append(
            {
                "seed": seed,
                "steps": steps,
                "air_density": density,
                "connectivity": connectivity,
                "fitness": fitness,
                "components": components,
                "largest_component": largest_component,
                "air_voxels": air_voxels,
            }
        )

        print(f"\nScenario {index}/{len(TEST_SEEDS)} (seed={seed})")
        print(f"  Iterations: {steps}")
        print(f"  Air density: {density:.2%}")
        print(f"  Connectivity: {connectivity:.4f}")
        print(f"  Fitness: {fitness:.4f}")
        print(f"  Air components: {components}")
        print(f"  Largest component: {largest_component}/{air_voxels}")

    mean_fitness = sum(r["fitness"] for r in results) / len(results)
    mean_density = sum(r["air_density"] for r in results) / len(results)
    mean_connectivity = (
        sum(r["connectivity"] for r in results) / len(results)
    )

    import statistics

    std_fitness = statistics.pstdev(
        [r["fitness"] for r in results]
    )

    print("\n========== TEST SUMMARY ==========")
    print(f"Test scenarios: {len(results)}")
    print(f"Mean fitness: {mean_fitness:.4f}")
    print(f"Fitness standard deviation: {std_fitness:.4f}")
    print(f"Mean air density: {mean_density:.2%}")
    print(f"Mean connectivity: {mean_connectivity:.4f}")

    # Save detailed test results.
    output_path = Path("results/evolution_run/test_results.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(
            {
                "rule": tree_to_string(best_tree),
                "test_seeds": TEST_SEEDS,
                "mean_fitness": mean_fitness,
                "fitness_std": std_fitness,
                "mean_air_density": mean_density,
                "mean_connectivity": mean_connectivity,
                "scenarios": results,
            },
            file,
            indent=4,
        )

    print(f"\nResults saved to: {output_path}")


if __name__ == "__main__":
    main()
