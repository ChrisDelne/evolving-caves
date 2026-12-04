
from src.initialization import generate_initial_grid
from src.cellular_automaton import run_ca
from src.metrics import (
    analyze_air_components,
    calculate_air_density,
    calculate_fitness,
    evaluate_rule,
)
from experiments.baseline import baseline_rule, baseline_rule_description


TRAINING_SEEDS = (101, 102, 103, 104, 105)
MAX_STEPS = 20


def main():
    initial_grids = [
        generate_initial_grid(seed=seed)
        for seed in TRAINING_SEEDS
    ]

    mean_fitness, std_fitness = evaluate_rule(
        rule=baseline_rule,
        initial_grids=initial_grids,
        max_steps=MAX_STEPS,
    )

    print("=== Baseline Multi-Scenario Evaluation ===")
    print("Configuration:")
    print(f"   Rule: {baseline_rule_description}")
    print(f"   Number of scenarios: {len(initial_grids)}")
    print(f"   Initial seeds: {TRAINING_SEEDS}")
    print(f"   Maximum CA steps: {MAX_STEPS}")

    print("\nScenario Results:")

    for index, initial_grid in enumerate(initial_grids):
        final_grid, steps = run_ca(
            initial_grid,
            baseline_rule,
            max_steps=MAX_STEPS,
        )

        density = calculate_air_density(final_grid)
        components, largest_component, air_voxels = (
            analyze_air_components(final_grid)
        )
        fitness = calculate_fitness(final_grid)

        print(f"\nScenario {index + 1}:")
        print(f"   CA steps: {steps}")
        print(f"   Air density: {density:.2%}")
        print(f"   Air voxels: {air_voxels}")
        print(f"   Connected components: {components}")
        print(f"   Largest component: {largest_component}")
        print(f"   Connectivity: {largest_component / air_voxels:.4f}")
        print(f"   Fitness: {fitness:.4f}")

    print("\nAggregate Results:")
    print(f"   Mean fitness: {mean_fitness:.4f}")
    print(f"   Fitness standard deviation: {std_fitness:.4f}")


if __name__ == "__main__":
    main()
