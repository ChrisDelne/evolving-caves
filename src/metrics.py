import numpy as np
from numpy.typing import NDArray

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