
import numpy as np
import pytest

from src.visualization import _extract_slice

#----------------- ESTRAZIONE DEGLI SLICE DAL MODELLO 3D -----------------

def test_extract_slice_x():
    grid = np.arange(4 * 3 * 5, dtype=np.uint8).reshape(4, 3, 5)

    result = _extract_slice(grid, "X", 1)

    assert result.shape == (5, 3)
    np.testing.assert_array_equal(result, grid[1, :, :].T)


def test_extract_slice_y():
    grid = np.arange(4 * 3 * 5, dtype=np.uint8).reshape(4, 3, 5)

    result = _extract_slice(grid, "Y", 1)

    assert result.shape == (5, 4)
    np.testing.assert_array_equal(result, grid[:, 1, :].T)


def test_extract_slice_z():
    grid = np.arange(4 * 3 * 5, dtype=np.uint8).reshape(4, 3, 5)

    result = _extract_slice(grid, "Z", 2)

    assert result.shape == (3, 4)
    np.testing.assert_array_equal(result, grid[:, :, 2].T)


def test_extract_slice_invalid_axis():
    grid = np.ones((4, 3, 5), dtype=np.uint8)

    with pytest.raises(ValueError):
        _extract_slice(grid, "A", 0)


def test_extract_slice_invalid_position():
    grid = np.ones((4, 3, 5), dtype=np.uint8)

    with pytest.raises(ValueError):
        _extract_slice(grid, "X", 4)
