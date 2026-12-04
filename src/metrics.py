import numpy as np
from numpy.typing import NDArray

from scipy import ndimage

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

    if grid.ndim != 3:
        raise ValueError("Grid must be three-dimensional.")

    interior = grid[1:-1, 1:-1, 1:-1]

    if interior.size == 0:
        raise ValueError("Grid must have a non-empty interior.")

    air_mask = interior == 0

    air_voxels = np.count_nonzero(air_mask)

    if air_voxels == 0:
        return 0.0

    structure = np.zeros((3, 3, 3), dtype=np.uint8)

    structure[1, 1, 1] = 1
    structure[0, 1, 1] = 1
    structure[2, 1, 1] = 1
    structure[1, 0, 1] = 1
    structure[1, 2, 1] = 1
    structure[1, 1, 0] = 1
    structure[1, 1, 2] = 1

    labeled_grid, num_components = ndimage.label(
        air_mask,
        structure=structure,
    )

    # Parto da 1 perché l'etichetta 0 è assegnata ai voxel solidi
    component_sizes = np.bincount(labeled_grid.ravel())[1:]

    largest_component = np.max(component_sizes)

    # -> 1: la maggior parte dell'aria appartiene alla stessa grotta
    # ~ 0.5: il volume d'aria è equamente diviso in due cavità
    # -> 0: volume d'aria frammentato in tante cavità isolate
    return float(largest_component / air_voxels)