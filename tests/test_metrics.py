import numpy as np
import pytest

from src.metrics import (
    calculate_air_density,
    calculate_connectivity
)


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
    grid = np.ones((4, 4, 4), dtype=np.uint8)
    grid[1, 1, 1:3] = 0
    grid[1, 2, 1:3] = 0

    assert calculate_air_density(grid) == pytest.approx(0.5)


def test_calculate_air_density_rejects_non_3d_grid():
    grid = np.ones((5, 5), dtype=np.uint8)

    with pytest.raises(ValueError):
        calculate_air_density(grid)


#------------------ TEST SULLA CONNETTIVITÀ ------------------

def test_calculate_connectivity_single_air_voxel():
    grid = np.ones((5, 5, 5), dtype=np.uint8)
    grid[2, 2, 2] = 0

    assert calculate_connectivity(grid) == 1.0


def test_calculate_connectivity_ignores_boundary():
    grid = np.ones((5, 5, 5), dtype=np.uint8)
    grid[0, 2, 2] = 0

    assert calculate_connectivity(grid) == 0.0


def test_calculate_connectivity_all_air():
    grid = np.zeros((5, 5, 5), dtype=np.uint8)
    grid[0, :, :] = 1
    grid[-1, :, :] = 1
    grid[:, 0, :] = 1
    grid[:, -1, :] = 1
    grid[:, :, 0] = 1
    grid[:, :, -1] = 1

    assert calculate_connectivity(grid) == 1.0


def test_calculate_connectivity_disconnected_voxels():
    grid = np.ones((5, 5, 5), dtype=np.uint8)
    grid[2, 2, 2] = 0
    grid[2, 3, 3] = 0
    # I due voxel condividono uno spigolo ma non una faccia => non connessi

    assert calculate_connectivity(grid) == 0.5


def test_calculate_connectivity_no_air():
    grid = np.ones((5, 5, 5), dtype=np.uint8)

    assert calculate_connectivity(grid) == 0.0