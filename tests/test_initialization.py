
import numpy as np

from src.initialization import generate_initial_grid


def test_grid_dimensions():
    grid = generate_initial_grid(seed=42)

    assert grid.shape == (24, 16, 24)


def test_number_of_air_seeds():
    grid = generate_initial_grid(seed=42)

    assert np.count_nonzero(grid == 0) == 5


def test_border_is_rock():
    grid = generate_initial_grid(seed=42)

    assert np.all(grid[0, :, :] == 1)
    assert np.all(grid[-1, :, :] == 1)

    assert np.all(grid[:, 0, :] == 1)
    assert np.all(grid[:, -1, :] == 1)

    assert np.all(grid[:, :, 0] == 1)
    assert np.all(grid[:, :, -1] == 1)


def test_reproducibility():
    grid_a = generate_initial_grid(seed=42)
    grid_b = generate_initial_grid(seed=42)

    assert np.array_equal(grid_a, grid_b)


def test_seed_distance():
    grid = generate_initial_grid(seed=42)

    positions = np.argwhere(grid == 0)

    for i, first in enumerate(positions):
        for second in positions[i + 1:]:
            distance = np.max(np.abs(first - second))

            assert distance >= 3
