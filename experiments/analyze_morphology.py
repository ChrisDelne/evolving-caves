
import json
import statistics
from pathlib import Path
from typing import Callable

from src.cellular_automaton import run_ca
from src.gp_representation import (
    evaluate_tree,
    tree_from_dict,
    tree_to_string,
)
from src.initialization import generate_initial_grid
from src.morphology import analyze_morphology

TEST_SEEDS = list(range(201, 211))
MAX_STEPS = 20

MODEL_PATH = Path("results/evolution_run/best_tree.json")
OUTPUT_PATH = Path("results/evolution_run/morphology_analysis.json")

MORPHOLOGY_METRICS = (
    "num_components",
    "largest_component",
    "largest_component_ratio",
    "num_endpoints",
    "num_junctions",
)


def baseline_rule(n: int) -> bool:
    """Return whether a rock voxel should remain rock."""
    return n < 22


def evaluate_scenario(
    grid,
    rule: Callable[[int], bool],
    seed: int,
) -> dict:
    """Evaluate the morphology of one generated cave."""

    final_grid, steps = run_ca(
        grid,
        rule,
        max_steps=MAX_STEPS,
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
    # Carica l'albero GP evoluto
    with MODEL_PATH.open("r", encoding="utf-8") as file:
        tree_data = json.load(file)

    best_tree = tree_from_dict(tree_data)

    def evolved_rule(n: int) -> bool:
        result = evaluate_tree(best_tree, n)

        if not isinstance(result, bool):
            raise TypeError("GP rule must return a boolean value.")

        return result

    print("=== MORPHOLOGICAL ANALYSIS ===")
    print(f"GP rule: {tree_to_string(best_tree)}")
    print("Baseline rule: n < 22")

    # Genera lo scenario iniziale una volta sola e lo condivide con baseline e GP
    initial_grids = [
        generate_initial_grid(seed=seed)
        for seed in TEST_SEEDS
    ]

    baseline_results = []
    gp_results = []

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

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_PATH.open("w", encoding="utf-8") as file:
        json.dump(analysis, file, indent=4)

    print(f"\nResults saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
