"""Evaluate test-set generalization and compare GP with the baseline."""

import json
import statistics

import numpy as np

from src.cellular_automaton import run_ca
from src.gp_representation import (
    evaluate_tree,
    tree_from_dict,
    tree_to_string,
)
from src.initialization import generate_initial_grid
from src.metrics import (
    analyze_air_components,
    calculate_air_density,
    calculate_connectivity,
    calculate_fitness,
)

from experiments.config import ExperimentConfig, load_config
from experiments.rules import describe_baseline_rule, make_baseline_rule


def evaluate_scenario(
    grid,
    rule,
    seed: int,
    config: ExperimentConfig,
) -> dict:
    """Evaluate one CA rule on one initial grid."""

    final_grid, steps = run_ca(
        grid,
        rule,
        max_steps=config.ca.max_steps,
    )

    density = calculate_air_density(final_grid)
    connectivity = calculate_connectivity(final_grid)
    fitness = calculate_fitness(
        final_grid,
        air_density_target=config.fitness.air_density_target,
        density_weight=config.fitness.density_weight,
        connectivity_weight=config.fitness.connectivity_weight,
    )
    components, largest_component, air_voxels = analyze_air_components(
        final_grid
    )

    return {
        "seed": seed,
        "steps": steps,
        "air_density": density,
        "connectivity": connectivity,
        "fitness": fitness,
        "components": components,
        "largest_component": largest_component,
        "air_voxels": air_voxels,
    }


def calculate_summary(results: list[dict]) -> dict[str, float]:
    """Calculate aggregate performance metrics across scenarios."""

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


def extract_paired_fitness(
    results: dict,
) -> tuple[np.ndarray, np.ndarray, list[int]]:
    """Extract fitness values for matching baseline and GP scenarios."""

    baseline_by_seed = {
        scenario["seed"]: scenario["fitness"]
        for scenario in results["baseline"]["scenarios"]
    }
    gp_by_seed = {
        scenario["seed"]: scenario["fitness"]
        for scenario in results["gp"]["scenarios"]
    }

    if set(baseline_by_seed) != set(gp_by_seed):
        raise ValueError("Baseline and GP scenarios must have matching seeds.")

    seeds = sorted(baseline_by_seed)
    baseline_fitness = np.array(
        [baseline_by_seed[seed] for seed in seeds],
        dtype=float,
    )
    gp_fitness = np.array(
        [gp_by_seed[seed] for seed in seeds],
        dtype=float,
    )

    return baseline_fitness, gp_fitness, seeds


def calculate_statistics(
    values: np.ndarray,
) -> dict[str, float | None]:
    """Calculate descriptive variability statistics."""

    mean = float(np.mean(values))
    std = float(np.std(values))

    return {
        "mean": mean,
        "std": std,
        "min": float(np.min(values)),
        "max": float(np.max(values)),
        "coefficient_of_variation": std / mean if mean else None,
    }


def calculate_paired_comparison(
    baseline_fitness: np.ndarray,
    gp_fitness: np.ndarray,
) -> dict[str, float | int]:
    """Calculate descriptive statistics for paired fitness differences."""

    differences = gp_fitness - baseline_fitness

    return {
        "mean_difference": float(np.mean(differences)),
        "std_difference": float(np.std(differences)),
        "min_difference": float(np.min(differences)),
        "max_difference": float(np.max(differences)),
        "gp_wins": int(np.count_nonzero(differences > 0)),
        "baseline_wins": int(np.count_nonzero(differences < 0)),
        "ties": int(np.count_nonzero(differences == 0)),
    }


def main() -> None:
    config = load_config()
    model_path = config.paths.results_path / "best_tree.json"
    test_output_path = config.paths.results_path / "test_results.json"
    comparison_output_path = (
        config.paths.results_path / "baseline_comparison.json"
    )
    variability_output_path = (
        config.paths.results_path / "robustness_analysis.json"
    )
    baseline_rule = make_baseline_rule(
        config.baseline.keep_rock_if_n_less_than
    )

    with model_path.open("r", encoding="utf-8") as file:
        best_tree = tree_from_dict(json.load(file))

    def evolved_rule(n: int) -> bool:
        return bool(evaluate_tree(best_tree, n))

    baseline_description = describe_baseline_rule(
        config.baseline.keep_rock_if_n_less_than
    )
    print("=== TEST-SET GENERALIZATION AND BASELINE COMPARISON ===")
    print(f"GP rule: {tree_to_string(best_tree)}")
    print(f"Baseline rule: {baseline_description}")

    initial_grids = [
        generate_initial_grid(
            dimensions=config.grid.dimensions,
            num_seeds=config.grid.air_seed_count,
            min_distance=config.grid.min_chebyshev_distance,
            seed=seed,
        )
        for seed in config.scenarios.test_seeds
    ]

    baseline_results = []
    gp_results = []

    for index, (seed, grid) in enumerate(
        zip(config.scenarios.test_seeds, initial_grids),
        start=1,
    ):
        baseline_result = evaluate_scenario(
            grid,
            baseline_rule,
            seed,
            config,
        )
        gp_result = evaluate_scenario(
            grid,
            evolved_rule,
            seed,
            config,
        )
        baseline_results.append(baseline_result)
        gp_results.append(gp_result)

        difference = gp_result["fitness"] - baseline_result["fitness"]
        print(
            f"Scenario {index:02}/{len(initial_grids)} (seed={seed}): "
            f"baseline {baseline_result['fitness']:.4f}, "
            f"GP {gp_result['fitness']:.4f}, "
            f"delta {difference:+.4f}"
        )

    baseline_summary = calculate_summary(baseline_results)
    gp_summary = calculate_summary(gp_results)
    comparison = {
        "test_seeds": config.scenarios.test_seeds,
        "baseline_rule": baseline_description,
        "gp_rule": tree_to_string(best_tree),
        "baseline": {
            **baseline_summary,
            "scenarios": baseline_results,
        },
        "gp": {
            **gp_summary,
            "scenarios": gp_results,
        },
    }

    baseline_fitness, gp_fitness, seeds = extract_paired_fitness(comparison)
    differences = gp_fitness - baseline_fitness
    comparison["comparison"] = {
        "mean_fitness_difference_gp_minus_baseline": float(
            np.mean(differences)
        ),
        "scenarios_won_by_gp": int(np.count_nonzero(differences > 0)),
        "scenarios_won_by_baseline": int(np.count_nonzero(differences < 0)),
        "scenarios_tied": int(np.count_nonzero(differences == 0)),
    }
    variability = {
        "num_scenarios": len(seeds),
        "test_seeds": seeds,
        "baseline": calculate_statistics(baseline_fitness),
        "gp": calculate_statistics(gp_fitness),
        "paired_comparison": calculate_paired_comparison(
            baseline_fitness,
            gp_fitness,
        ),
    }

    test_results = {
        "rule": tree_to_string(best_tree),
        "test_seeds": config.scenarios.test_seeds,
        **gp_summary,
        "scenarios": gp_results,
    }

    print("\nTEST AND COMPARISON SUMMARY")
    for label, summary in (
        ("Baseline", baseline_summary),
        ("GP", gp_summary),
    ):
        print(
            f"{label}: fitness {summary['mean_fitness']:.4f} "
            f"+/- {summary['fitness_std']:.4f}, "
            f"density {summary['mean_air_density']:.2%}, "
            f"connectivity {summary['mean_connectivity']:.4f}"
        )

    print(
        "Paired result: "
        f"GP wins {comparison['comparison']['scenarios_won_by_gp']}, "
        f"baseline wins "
        f"{comparison['comparison']['scenarios_won_by_baseline']}, "
        f"ties {comparison['comparison']['scenarios_tied']}"
    )
    gp_cv = variability["gp"]["coefficient_of_variation"]
    baseline_cv = variability["baseline"]["coefficient_of_variation"]
    if gp_cv is None or baseline_cv is None:
        print("Test variability: coefficient of variation undefined for zero mean.")
    else:
        print(
            "Test variability: "
            f"GP CV {gp_cv:.6f}, baseline CV {baseline_cv:.6f}"
        )

    test_output_path.parent.mkdir(parents=True, exist_ok=True)
    with test_output_path.open("w", encoding="utf-8") as file:
        json.dump(test_results, file, indent=4)
    with comparison_output_path.open("w", encoding="utf-8") as file:
        json.dump(comparison, file, indent=4)
    with variability_output_path.open("w", encoding="utf-8") as file:
        json.dump(variability, file, indent=4)

    print(f"\nGP test results saved to: {test_output_path}")
    print(f"Paired comparison saved to: {comparison_output_path}")
    print(f"Test variability saved to: {variability_output_path}")


if __name__ == "__main__":
    main()
