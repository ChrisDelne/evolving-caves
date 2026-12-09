
from src.initialization import generate_initial_grid
from src.cellular_automaton import run_ca
from src.metrics import (
    analyze_air_components,
    calculate_air_density,
    calculate_fitness,
    evaluate_rule,
)
from experiments.config import load_config
from experiments.rules import describe_baseline_rule, make_baseline_rule


def main():
    config = load_config()
    baseline_rule = make_baseline_rule(
        config.baseline.keep_rock_if_n_less_than
    )
    initial_grids = [
        generate_initial_grid(
            dimensions=config.grid.dimensions,
            num_seeds=config.grid.air_seed_count,
            min_distance=config.grid.min_chebyshev_distance,
            seed=seed,
        )
        for seed in config.scenarios.training_seeds
    ]

    mean_fitness, std_fitness = evaluate_rule(
        rule=baseline_rule,
        initial_grids=initial_grids,
        max_steps=config.ca.max_steps,
        air_density_target=config.fitness.air_density_target,
        density_weight=config.fitness.density_weight,
        connectivity_weight=config.fitness.connectivity_weight,
    )

    print("=== Baseline Multi-Scenario Evaluation ===")
    print("Configuration:")
    print(
        "   Rule: "
        f"{describe_baseline_rule(config.baseline.keep_rock_if_n_less_than)}"
    )
    print(f"   Number of scenarios: {len(initial_grids)}")
    print(f"   Initial seeds: {config.scenarios.training_seeds}")
    print(f"   Maximum CA steps: {config.ca.max_steps}")

    print("\nScenario Results:")

    for index, initial_grid in enumerate(initial_grids):
        final_grid, steps = run_ca(
            initial_grid,
            baseline_rule,
            max_steps=config.ca.max_steps,
        )

        density = calculate_air_density(final_grid)
        components, largest_component, air_voxels = (
            analyze_air_components(final_grid)
        )
        fitness = calculate_fitness(
            final_grid,
            air_density_target=config.fitness.air_density_target,
            density_weight=config.fitness.density_weight,
            connectivity_weight=config.fitness.connectivity_weight,
        )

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
