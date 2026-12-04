import numpy as np
import pytest

from src.metrics import calculate_air_density


#------------------ TEST SULLA DENSITÀ D'ARIA ------------------

def test_calculate_air_density_all_rock():
    grid = np.ones((5, 5, 5), dtype=np.uint8)

    assert calculate_air_density(grid) == 0.0


def test_calculate_air_density_excludes_boundary():
    grid = np.ones((5, 5, 5), dtype=np.uint8)
    grid[0, :, :] = 0

    # Mi aspetto 0 perché non si conta il bordo nel calcolo
    assert calculate_air_density(grid) == 0.0


def test_calculate_air_density_all_air_interior():
    grid = np.ones((5, 5, 5), dtype=np.uint8)
    grid[1:-1, 1:-1, 1:-1] = 0

    assert calculate_air_density(grid) == 1.0


def test_calculate_air_density_half_air():
    grid = np.ones((5, 5, 5), dtype=np.uint8)
    grid[1, 1:-1, 1:-1] = 0

    assert calculate_air_density(grid) == pytest.approx(0.5)


def test_calculate_air_density_rejects_non_3d_grid():
    grid = np.ones((5, 5), dtype=np.uint8)

    with pytest.raises(ValueError):
        calculate_air_density(grid)