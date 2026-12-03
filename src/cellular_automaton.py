
import numpy as np
from numpy.typing import NDArray


Grid = NDArray[np.uint8]


def count_rock_neighbors(grid: Grid) -> Grid:
    """Count the rock neighbors of every voxel in a 3D grid."""

    if grid.ndim != 3:
        raise ValueError("Grid must be three-dimensional.")

    # inserisco padding di 1 per ogni direzione (ottenendo 26x18x26) per usare la stessa logica di controllo dei vicini per ogni voxel
    padded_grid = np.pad(
        grid,
        pad_width=1,
        mode="constant",
        constant_values=1,
    )

    neighbor_counts = np.zeros(grid.shape, dtype=np.uint8)

    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):

                if dx == 0 and dy == 0 and dz == 0:
                    continue

                neighbors = padded_grid[
                    1 + dx : 1 + dx + grid.shape[0],
                    1 + dy : 1 + dy + grid.shape[1],
                    1 + dz : 1 + dz + grid.shape[2],
                ]

                neighbor_counts += neighbors

    return neighbor_counts
