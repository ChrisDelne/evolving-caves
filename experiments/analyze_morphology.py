
"""Compare morphology metrics separately from the fitness objective."""

import json
import statistics
from typing import Callable

from src.cellular_automaton import run_ca
from src.gp_representation import (
    evaluate_tree,
    tree_from_dict,
    tree_to_string,
)
from src.initialization import generate_initial_grid
from src.morphology import analyze_morphology

from experiments.config import ExperimentConfig, load_config
from experiments.rules import describe_baseline_rule, make_baseline_rule

MORPHOLOGY_METRICS = (
    "num_components",
    "largest_component",
    "largest_component_ratio",
    "num_endpoints",
    "num_junctions",
)


def evaluate_scenario(
    grid,
    rule: Callable[[int], bool],
    seed: int,
    config: ExperimentConfig,
) -> dict:
    """Evaluate the morphology of one generated cave."""

    final_grid, steps = run_ca(
        grid,
        rule,
        max_steps=config.ca.max_steps,
    )

    morphology = analyze_morphology(final_grid)

    return {
        "seed": seed,
        "steps": steps,
        **morphology,
    }


def calculate_summary(results: list[dict]) -> dict:
    """Calculate aggregate statistics across scenarios."""

    summary = {}

    for metric in MORPHOLOGY_METRICS:
        values = [result[metric] for result in results]

        summary[f"mean_{metric}"] = statistics.mean(values)
        summary[f"std_{metric}"] = statistics.pstdev(values)

    summary["mean_steps"] = statistics.mean(
        result["steps"] for result in results
    )

    return summary


def main():
    config = load_config()
    model_path = config.paths.results_path / "best_tree.json"
    output_path = config.paths.results_path / "morphology_analysis.json"
    baseline_rule = make_baseline_rule(
        config.baseline.keep_rock_if_n_less_than
    )

    # Carica l'albero GP evoluto
    with model_path.open("r", encoding="utf-8") as file:
        tree_data = json.load(file)

    best_tree = tree_from_dict(tree_data)

    def evolved_rule(n: int) -> bool:
        result = evaluate_tree(best_tree, n)

        if not isinstance(result, bool):
            raise TypeError("GP rule must return a boolean value.")

        return result

    print("=== MORPHOLOGICAL ANALYSIS ===")
    print(f"GP rule: {tree_to_string(best_tree)}")
    print(
        "Baseline rule: "
        f"{describe_baseline_rule(config.baseline.keep_rock_if_n_less_than)}"
    )

    # Genera lo scenario iniziale una volta sola e lo condivide con baseline e GP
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
        print(
            f"\nScenario {index}/{len(config.scenarios.test_seeds)} "
            f"(seed={seed})"
        )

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

        print(
            f"  Baseline: "
            f"{baseline_result['num_components']} components, "
            f"{baseline_result['num_endpoints']} endpoints, "
            f"{baseline_result['num_junctions']} junctions"
        )

        print(
            f"  GP:       "
            f"{gp_result['num_components']} components, "
            f"{gp_result['num_endpoints']} endpoints, "
            f"{gp_result['num_junctions']} junctions"
        )

    baseline_summary = calculate_summary(baseline_results)
    gp_summary = calculate_summary(gp_results)

    # Differenze: GP - baseline
    # positivo: il GP ha un valore della metrica maggiore
    # negativo: la baseline ha un valore maggiore
    differences = {}

    for metric in MORPHOLOGY_METRICS:
        scenario_differences = [
            gp[metric] - baseline[metric]
            for baseline, gp in zip(
                baseline_results,
                gp_results,
            )
        ]

        differences[f"mean_{metric}_difference"] = (
            statistics.mean(scenario_differences)
        )

    analysis = {
        "test_seeds": config.scenarios.test_seeds,
        "baseline_rule": describe_baseline_rule(
            config.baseline.keep_rock_if_n_less_than
        ),
        "gp_rule": tree_to_string(best_tree),
        "baseline": {
            **baseline_summary,
            "scenarios": baseline_results,
        },
        "gp": {
            **gp_summary,
            "scenarios": gp_results,
        },
        "comparison": differences,
    }

    print("\n========== MORPHOLOGY SUMMARY ==========")

    for metric in MORPHOLOGY_METRICS:
        print(f"\n{metric}:")

        print(
            f"  Baseline: "
            f"{baseline_summary[f'mean_{metric}']:.3f} "
            f"+/- {baseline_summary[f'std_{metric}']:.3f}"
        )

        print(
            f"  GP:       "
            f"{gp_summary[f'mean_{metric}']:.3f} "
            f"+/- {gp_summary[f'std_{metric}']:.3f}"
        )

        print(
            f"  Difference (GP - baseline): "
            f"{differences[f'mean_{metric}_difference']:+.3f}"
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(analysis, file, indent=4)

    print(f"\nResults saved to: {output_path}")


if __name__ == "__main__":
    main()
