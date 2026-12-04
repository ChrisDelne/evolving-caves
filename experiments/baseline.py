
import numpy as np

from src.initialization import generate_initial_grid
from src.cellular_automaton import run_ca

from src.visualization import visualize_grid


def baseline_rule(n: int) -> bool:
    """Baseline rule: excavate when fewer than 22 rock neighbors."""
    return n < 22 # Scava zone già relativamente aperte, quelle con pochi vicini (tra 22 e 24)


def main() -> None:
    initial_grid = generate_initial_grid(seed=42)

    baseline_rule_description = "(n < 22)"
    final_grid, steps = run_ca(initial_grid, baseline_rule, max_steps=20)

    # La vista esclude i bordi che sono sempre solidi per scelta progettuale
    interior = final_grid[1:-1, 1:-1, 1:-1]

    air_voxels = np.count_nonzero(interior == 0)
    total_voxels = interior.size
    air_density = air_voxels / total_voxels

    print("=== CA Baseline Experiment ===")
    print("Configuration:")
    print(f"   Grid: {initial_grid.shape}")
    print(f"   Interior voxels: {interior.shape} => {total_voxels}")
    print(f"   Erosion rule: {baseline_rule_description}")
    print("Results:")
    print(f"   Iterations: {steps}")
    print(f"   Air voxels: {air_voxels}")
    print(f"   Air density: {air_density:.2%}")

    visualize_grid(final_grid)


if __name__ == "__main__":
    main()
