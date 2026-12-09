
"""Optional single-scenario baseline demo with a cave visualization."""

import numpy as np

from src.initialization import generate_initial_grid
from src.cellular_automaton import run_ca

from src.visualization import visualize_grid

from experiments.config import load_config
from experiments.rules import describe_baseline_rule, make_baseline_rule


def main() -> None:
    config = load_config()
    baseline_rule = make_baseline_rule(
        config.baseline.keep_rock_if_n_less_than
    )
    initial_grid = generate_initial_grid(
        dimensions=config.grid.dimensions,
        num_seeds=config.grid.air_seed_count,
        min_distance=config.grid.min_chebyshev_distance,
        seed=config.visualization.seed,
    )

    final_grid, steps = run_ca(
        initial_grid,
        baseline_rule,
        max_steps=config.ca.max_steps,
    )

    # La vista esclude i bordi che sono sempre solidi per scelta progettuale
    interior = final_grid[1:-1, 1:-1, 1:-1]

    air_voxels = np.count_nonzero(interior == 0)
    total_voxels = interior.size
    air_density = air_voxels / total_voxels

    print("=== CA Baseline Experiment ===")
    print("Configuration:")
    print(f"   Grid: {initial_grid.shape}")
    print(f"   Interior voxels: {interior.shape} => {total_voxels}")
    print(
        "   Erosion rule: "
        f"{describe_baseline_rule(config.baseline.keep_rock_if_n_less_than)}"
    )
    print("Results:")
    print(f"   Iterations: {steps}")
    print(f"   Air voxels: {air_voxels}")
    print(f"   Air density: {air_density:.2%}")

    visualize_grid(final_grid)


if __name__ == "__main__":
    main()
