
import json
import statistics
from pathlib import Path

from src.cellular_automaton import run_ca
from src.gp_representation import (
    evaluate_tree,
    tree_from_dict,
    tree_to_string,
)
from src.initialization import generate_initial_grid
from src.metrics import (
    calculate_air_density,
    calculate_connectivity,
    calculate_fitness,
)

TEST_SEEDS = list(range(201, 211))
MAX_STEPS = 20

MODEL_PATH = Path("results/evolution_run/best_tree.json")
OUTPUT_PATH = Path("results/evolution_run/baseline_comparison.json")


def baseline_rule(n: int) -> bool:
    """Return whether a rock voxel should remain rock."""
    return n < 22


def evaluate_scenario(grid, rule, seed: int) -> dict:
    """Evaluate one CA rule on one initial grid."""

    final_grid, steps = run_ca(
        grid,
        rule,
        max_steps=MAX_STEPS,
    )

    density = calculate_air_density(final_grid)
    connectivity = calculate_connectivity(final_grid)
    fitness = calculate_fitness(final_grid)

    return {
        "seed": seed,
        "steps": steps,
        "air_density": density,
        "connectivity": connectivity,
        "fitness": fitness,
    }


def calculate_summary(results: list[dict]) -> dict:
    """Calculate aggregate statistics across scenarios."""

    fitness_values = [result["fitness"] for result in results]
    density_values = [result["air_density"] for result in results]
    connectivity_values = [
        result["connectivity"] for result in results
    ]

    return {
        "mean_fitness": statistics.mean(fitness_values),
        "fitness_std": statistics.pstdev(fitness_values),
        "mean_air_density": statistics.mean(density_values),
        "mean_connectivity": statistics.mean(connectivity_values),
    }


def main() -> None:
    # Load the evolved GP tree.
    with MODEL_PATH.open("r", encoding="utf-8") as file:
        tree_data = json.load(file)

    best_tree = tree_from_dict(tree_data)

    evolved_rule = lambda n: evaluate_tree(best_tree, n)

    print("=== BASELINE VS GP COMPARISON ===")
    print(f"GP rule: {tree_to_string(best_tree)}")
    print(f"Baseline rule: n < 22")

    # Generate each initial scenario only once.
    initial_grids = [
        generate_initial_grid(seed=seed)
        for seed in TEST_SEEDS
    ]

    baseline_results = []
    gp_results = []
    scenario_differences = []

    for index, (seed, grid) in enumerate(
        zip(TEST_SEEDS, initial_grids),
        start=1,
    ):
        print(f"\nScenario {index}/{len(TEST_SEEDS)} (seed={seed})")

        baseline_result = evaluate_scenario(
            grid,
            baseline_rule,
            seed,
        )

        gp_result = evaluate_scenario(
            grid,
            evolved_rule,
            seed,
        )

        baseline_results.append(baseline_result)
        gp_results.append(gp_result)

        fitness_difference = (
            gp_result["fitness"] - baseline_result["fitness"]
        )

        scenario_differences.append(fitness_difference)

        print(
            f"  Baseline fitness: {baseline_result['fitness']:.4f}"
        )
        print(
            f"  GP fitness:       {gp_result['fitness']:.4f}"
        )
        print(
            f"  Difference:       {fitness_difference:+.4f}"
        )

    baseline_summary = calculate_summary(baseline_results)
    gp_summary = calculate_summary(gp_results)

    mean_difference = statistics.mean(scenario_differences)

    comparison = {
        "test_seeds": TEST_SEEDS,
        "baseline_rule": "n < 22",
        "gp_rule": tree_to_string(best_tree),
        "baseline": {
            **baseline_summary,
            "scenarios": baseline_results,
        },
        "gp": {
            **gp_summary,
            "scenarios": gp_results,
        },
        "comparison": {
            "mean_fitness_difference_gp_minus_baseline": (
                mean_difference
            ),
            "scenarios_won_by_gp": int(sum(
                difference > 0
                for difference in scenario_differences
            )),
            "scenarios_won_by_baseline": int(sum(
                difference < 0
                for difference in scenario_differences
            )),
            "scenarios_tied": int(sum(
                difference == 0
                for difference in scenario_differences
            )),
        },
    }

    print("\n========== COMPARISON SUMMARY ==========")

    print("\nBaseline:")
    print(f"  Mean fitness: {baseline_summary['mean_fitness']:.4f}")
    print(f"  Fitness std:  {baseline_summary['fitness_std']:.4f}")
    print(
        f"  Mean density: "
        f"{baseline_summary['mean_air_density']:.2%}"
    )
    print(
        f"  Mean connectivity: "
        f"{baseline_summary['mean_connectivity']:.4f}"
    )

    print("\nGP:")
    print(f"  Mean fitness: {gp_summary['mean_fitness']:.4f}")
    print(f"  Fitness std:  {gp_summary['fitness_std']:.4f}")
    print(f"  Mean density: {gp_summary['mean_air_density']:.2%}")
    print(
        f"  Mean connectivity: "
        f"{gp_summary['mean_connectivity']:.4f}"
    )

    print("\nDifference:")
    print(f"  Mean fitness difference: {mean_difference:+.4f}")
    print(
        f"  Scenarios won by GP: "
        f"{comparison['comparison']['scenarios_won_by_gp']}"
    )
    print(
        f"  Scenarios won by baseline: "
        f"{comparison['comparison']['scenarios_won_by_baseline']}"
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_PATH.open("w", encoding="utf-8") as file:
        json.dump(comparison, file, indent=4)

    print(f"\nResults saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
