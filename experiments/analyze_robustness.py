
import json
from pathlib import Path

import numpy as np

from experiments.config import load_config


def load_comparison_results(path: Path) -> dict:
    """Load baseline and GP comparison results from a JSON file."""
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def extract_paired_fitness(
    results: dict,
) -> tuple[np.ndarray, np.ndarray, list[int]]:
    """Extract fitness values from matching baseline and GP scenarios."""

    baseline_scenarios = results["baseline"]["scenarios"]
    gp_scenarios = results["gp"]["scenarios"]

    baseline_by_seed = {
        scenario["seed"]: scenario["fitness"]
        for scenario in baseline_scenarios
    }

    gp_by_seed = {
        scenario["seed"]: scenario["fitness"]
        for scenario in gp_scenarios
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


def calculate_statistics(values: np.ndarray) -> dict[str, float]:
    """Calculate descriptive statistics for a set of values."""

    return {
        "mean": float(np.mean(values)),
        "std": float(np.std(values)),
        "min": float(np.min(values)),
        "max": float(np.max(values)),
        "coefficient_of_variation": float(
            np.std(values) / np.mean(values)
        ),
    }


def calculate_paired_comparison(
    baseline_fitness: np.ndarray,
    gp_fitness: np.ndarray,
) -> dict[str, float | int]:
    """Analyze the paired fitness differences between GP and baseline."""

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


def main():
    config = load_config()
    input_path = config.paths.results_path / "baseline_comparison.json"
    output_path = config.paths.results_path / "robustness_analysis.json"
    results = load_comparison_results(input_path)

    baseline, gp, seeds = extract_paired_fitness(results)

    baseline_stats = calculate_statistics(baseline)
    gp_stats = calculate_statistics(gp)

    paired_stats = calculate_paired_comparison(baseline, gp)

    print("\nROBUSTNESS ANALYSIS")
    print("===================")

    print("\nBaseline statistics:")
    for metric, value in baseline_stats.items():
        print(f"{metric}: {value:.6f}")

    print("\nGP statistics:")
    for metric, value in gp_stats.items():
        print(f"{metric}: {value:.6f}")

    print("\nPaired comparison:")
    for metric, value in paired_stats.items():
        print(f"{metric}: {value}")

    
    analysis_results = {
        "num_scenarios": len(seeds),
        "test_seeds": seeds,
        "baseline": baseline_stats,
        "gp": gp_stats,
        "paired_comparison": paired_stats,
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(analysis_results, file, indent=4)

    print(f"\nResults saved to: {output_path}")



if __name__ == "__main__":
    main()
