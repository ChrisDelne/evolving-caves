import numpy as np
from numpy.typing import NDArray

from scipy import ndimage

from collections.abc import Callable, Sequence
from src.cellular_automaton import run_ca

Grid = NDArray[np.uint8]


def calculate_air_density(grid: Grid) -> float:
    """Calculate the air density of the interior grid."""

    if grid.ndim != 3:
        raise ValueError("Grid must be three-dimensional.")

    # La vista esclude i bordi (solidi per scelta progettuale)
    interior = grid[1:-1, 1:-1, 1:-1]

    if interior.size == 0:
        raise ValueError("Grid must have a non-empty interior.")

    air_voxels = np.count_nonzero(interior == 0)

    return air_voxels / interior.size


def calculate_connectivity(grid: Grid) -> float:
    """Calculate the connectivity of the interior air voxels."""

    _, largest_component, air_voxels = analyze_air_components(grid)

    if air_voxels == 0:
        return 0.0

    # -> 1: la maggior parte dell'aria appartiene alla stessa grotta
    # ~ 0.5: il volume d'aria è equamente diviso in due cavità
    # -> 0: volume d'aria frammentato in tante cavità isolate
    return largest_component / air_voxels


def calculate_fitness(
    grid: Grid,
    air_density_target: float = 0.35,
    density_weight: float = 0.4,
    connectivity_weight: float = 0.6,
) -> float:
    """Calculate a weighted fitness from density and connectivity."""

    if not 0.0 < air_density_target <= 1.0:
        raise ValueError("Air density target must be between 0 and 1.")
    if (
        not 0.0 <= density_weight <= 1.0
        or not 0.0 <= connectivity_weight <= 1.0
    ):
        raise ValueError("Fitness weights must be between 0 and 1.")
    if abs(density_weight + connectivity_weight - 1.0) > 1e-9:
        raise ValueError("Fitness weights must sum to 1.")

    air_density = calculate_air_density(grid)
    connectivity = calculate_connectivity(grid)

    density_fitness = max(
        0.0,
        1.0 - abs(air_density - air_density_target) / air_density_target,
    )

    fitness = (
        density_weight * density_fitness
        + connectivity_weight * connectivity
    )

    return fitness

# Valutiamo un individuo su 5 configurazioni iniziali
def evaluate_rule(
    rule: Callable[[int], bool],
    initial_grids: Sequence[Grid],
    max_steps: int = 20,
    air_density_target: float = 0.35,
    density_weight: float = 0.4,
    connectivity_weight: float = 0.6,
) -> tuple[float, float]:
    """Evaluate a CA rule across multiple initial configurations."""

    if not initial_grids:
        raise ValueError("At least one initial grid is required.")

    fitness_scores = []

    for initial_grid in initial_grids:
        final_grid, _ = run_ca(initial_grid, rule, max_steps=max_steps)

        fitness = calculate_fitness(
            final_grid,
            air_density_target=air_density_target,
            density_weight=density_weight,
            connectivity_weight=connectivity_weight,
        )
        fitness_scores.append(fitness)

    mean_fitness = float(np.mean(fitness_scores))
    std_fitness = float(np.std(fitness_scores))

    return mean_fitness, std_fitness


def analyze_air_components(grid: Grid) -> tuple[int, int, int]:
    """Analyze the connected components of interior air voxels.

    Returns a tuple containing:
       - Number of connected components.
       - Size of the largest component.
       - Total number of air voxels.
    """

    if grid.ndim != 3:
        raise ValueError("Grid must be three-dimensional.")

    interior = grid[1:-1, 1:-1, 1:-1]

    if interior.size == 0:
        raise ValueError("Grid must have a non-empty interior.")

    air_mask = interior == 0
    air_voxels = int(np.count_nonzero(air_mask))

    if air_voxels == 0:
        return 0, 0, 0

    structure = np.zeros((3, 3, 3), dtype=np.uint8)

    structure[1, 1, 1] = 1
    structure[0, 1, 1] = 1
    structure[2, 1, 1] = 1
    structure[1, 0, 1] = 1
    structure[1, 2, 1] = 1
    structure[1, 1, 0] = 1
    structure[1, 1, 2] = 1

    labeled_grid, num_components = ndimage.label(air_mask, structure=structure)

    component_sizes = np.bincount(labeled_grid.ravel())[1:]

    largest_component = int(np.max(component_sizes))

    return int(num_components), largest_component, air_voxels
