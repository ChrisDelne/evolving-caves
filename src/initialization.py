
import numpy as np
from numpy.typing import NDArray


Grid = NDArray[np.uint8]


def generate_initial_grid(
    dimensions: tuple[int, int, int] = (24, 16, 24),
    num_seeds: int = 5,     # punti di nucleazione
    min_distance: int = 3,  # distanza di Chebyshev
    seed: int | None = None, # per riproducibilità
) -> Grid:
    """Generate an initial 3D grid with randomly placed air seeds."""

    if len(dimensions) != 3:
        raise ValueError("Grid dimensions must contain exactly 3 values.")

    if any(size < 3 for size in dimensions):
        raise ValueError("Each grid dimension must be at least 3.")

    if num_seeds < 1:
        raise ValueError("num_seeds must be at least 1.")

    if min_distance < 1:
        raise ValueError("min_distance must be at least 1.")

    grid = np.ones(dimensions, dtype=np.uint8) # occupa meno spazio possibile
    rng = np.random.default_rng(seed)          # riproducibilità

    placed_seeds: list[tuple[int, int, int]] = []

    while len(placed_seeds) < num_seeds:
        candidate: tuple[int, int, int] = (
            int(rng.integers(1, dimensions[0] - 1)),
            int(rng.integers(1, dimensions[1] - 1)),
            int(rng.integers(1, dimensions[2] - 1)),
        )

        is_valid = all(
            max(abs(a - b) for a, b in zip(candidate, existing))
            >= min_distance
            for existing in placed_seeds
        )

        if is_valid:
            placed_seeds.append(candidate)

    for x, y, z in placed_seeds:
        grid[x, y, z] = 0

    return grid
