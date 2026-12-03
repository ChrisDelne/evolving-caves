
import numpy as np
import pytest

from src.cellular_automaton import count_rock_neighbors


def test_all_rock_grid():
    grid = np.ones((5, 5, 5), dtype=np.uint8)

    counts = count_rock_neighbors(grid)

    assert np.all(counts == 26)


def test_isolated_air_seed():
    grid = np.ones((5, 5, 5), dtype=np.uint8)
    grid[2, 2, 2] = 0

    counts = count_rock_neighbors(grid)

    assert counts[2, 2, 2] == 26


def test_neighbors_of_air_seed():
    grid = np.ones((5, 5, 5), dtype=np.uint8)
    grid[2, 2, 2] = 0

    counts = count_rock_neighbors(grid)

    assert counts[1, 2, 2] == 25
    assert counts[3, 2, 2] == 25
    assert counts[2, 1, 2] == 25


def test_original_grid_is_not_modified():
    grid = np.ones((5, 5, 5), dtype=np.uint8)
    grid[2, 2, 2] = 0

    original_grid = grid.copy()

    count_rock_neighbors(grid)

    assert np.array_equal(grid, original_grid)


def test_grid_must_be_three_dimensional():
    grid = np.ones((5, 5), dtype=np.uint8)

    with pytest.raises(ValueError):
        count_rock_neighbors(grid)
