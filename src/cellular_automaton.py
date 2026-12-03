
import numpy as np
from numpy.typing import NDArray

from collections.abc import Callable


Grid = NDArray[np.uint8]

# Conta dei vicini con vicinato di Moore a 26 vicini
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

# GP rule agnostic
def apply_ca_rule(
    grid: Grid,
    neighbor_counts: Grid,
    rule: Callable[[int], bool],
) -> Grid:
    """Apply the CA transition rule and return the next grid."""

    next_grid = grid.copy()

    # Erosione: aria rimane aria
    next_grid[grid == 0] = 0

    # Regole fisse del CA:
    # La roccia con 25 vicini roccia viene scavata
    next_grid[(grid == 1) & (neighbor_counts == 25)] = 0
    # La roccia con 26 vicini roccia rimane tale
    next_grid[(grid == 1) & (neighbor_counts == 26)] = 1

    # Regola del GP applicata in voxel con [0,24] vicini roccia
    for n in range(25):
        mask = (grid == 1) & (neighbor_counts == n)
        # solo se esistono voxel con quel n° di vicini
        if np.any(mask):
            next_grid[mask] = int(rule(n))

    return next_grid



def run_ca_step(grid: Grid, rule: Callable[[int], bool]) -> Grid:
    """Run one complete iteration of the cellular automaton."""

    neighbor_counts = count_rock_neighbors(grid)

    next_grid = apply_ca_rule(grid, neighbor_counts, rule)

    # Mantiene i bordi solidi ad ogni step
    next_grid[0, :, :] = 1
    next_grid[-1, :, :] = 1
    next_grid[:, 0, :] = 1
    next_grid[:, -1, :] = 1
    next_grid[:, :, 0] = 1
    next_grid[:, :, -1] = 1

    return next_grid
