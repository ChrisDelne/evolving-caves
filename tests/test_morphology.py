
import numpy as np
import pytest
from scipy import ndimage

from src.morphology import (
    extract_skeleton,
    count_skeleton_endpoints,
    count_skeleton_junctions,
    analyze_morphology
)
from typing import cast

# ---------------- SCHELETONIZZAZIONE DELLA GROTTA ------------------

# Funzione ausiliaria interna
def create_rock_grid() -> np.ndarray:
    return np.ones((21, 21, 21), dtype=np.uint8)


def test_extract_skeleton_straight_tunnel():
    grid = create_rock_grid()

    # Tunnel lungo l'asse X
    grid[3:18, 10, 10] = 0

    skeleton = extract_skeleton(grid)

    assert skeleton.shape == grid.shape
    assert skeleton.dtype == np.uint8
    assert np.count_nonzero(skeleton) == 15


def test_extract_skeleton_t_junction():
    grid = create_rock_grid()

    # Due tunnel che si incontrano formando una T
    grid[3:18, 10, 10] = 0
    grid[10, 10:18, 10] = 0

    skeleton = extract_skeleton(grid)

    assert np.any(skeleton)
    assert np.all(skeleton <= (grid == 0))
    assert np.count_nonzero(skeleton) < np.count_nonzero(grid == 0)

    structure = np.ones((3, 3, 3), dtype=np.uint8)
    result = cast(
        tuple[np.ndarray, int],
        ndimage.label(skeleton, structure=structure),
    )
    num_components = result[1]

    assert num_components == 1


def test_extract_skeleton_cross_junction():
    grid = create_rock_grid()

    # Tunnel a incrocio
    grid[3:18, 10, 10] = 0
    grid[10, 3:18, 10] = 0

    skeleton = extract_skeleton(grid)

    assert np.any(skeleton)
    assert np.all(skeleton <= (grid == 0))
    assert np.count_nonzero(skeleton) <= np.count_nonzero(grid == 0)

    structure = np.ones((3, 3, 3), dtype=np.uint8)
    result = cast(tuple[np.ndarray, int], ndimage.label(
        skeleton,
        structure=structure,
    ))
    num_components = result[1]

    assert num_components == 1


def test_extract_skeleton_separate_tunnels():
    grid = create_rock_grid()

    # Tunnel separati
    grid[3:8, 5, 5] = 0
    grid[13:18, 15, 15] = 0

    skeleton = extract_skeleton(grid)

    structure = np.ones((3, 3, 3), dtype=np.uint8)
    result = cast(
        tuple[np.ndarray, int],
        ndimage.label(skeleton, structure=structure),
    )
    num_components = result[1]

    assert num_components == 2


def test_extract_skeleton_invalid_dimensions():
    grid = np.ones((10, 10), dtype=np.uint8)

    with pytest.raises(ValueError):
        extract_skeleton(grid)


def test_extract_skeleton_without_air():
    grid = create_rock_grid()

    with pytest.raises(ValueError):
        extract_skeleton(grid)


# ---------------- CONTEGGIO NODI DEL GRAFO: FOGLIE E GIUNZIONI ----------------

def test_count_endpoints_straight_tunnel():
    grid = create_rock_grid()
    grid[3:18, 10, 10] = 0

    skeleton = extract_skeleton(grid)

    assert count_skeleton_endpoints(skeleton) == 2


def test_count_junctions_straight_tunnel():
    grid = create_rock_grid()
    grid[3:18, 10, 10] = 0

    skeleton = extract_skeleton(grid)

    assert count_skeleton_junctions(skeleton) == 0


def test_count_endpoints_t_junction():
    grid = create_rock_grid()
    grid[3:18, 10, 10] = 0
    grid[10, 10:18, 10] = 0

    skeleton = extract_skeleton(grid)

    assert count_skeleton_endpoints(skeleton) == 3


def test_count_junctions_t_junction():
    grid = create_rock_grid()
    grid[3:18, 10, 10] = 0
    grid[10, 10:18, 10] = 0

    skeleton = extract_skeleton(grid)

    assert count_skeleton_junctions(skeleton) == 1


def test_count_endpoints_cross_junction():
    grid = create_rock_grid()
    grid[3:18, 10, 10] = 0
    grid[10, 3:18, 10] = 0

    skeleton = extract_skeleton(grid)

    assert count_skeleton_endpoints(skeleton) == 4


def test_count_junctions_cross_junction():
    grid = create_rock_grid()
    grid[3:18, 10, 10] = 0
    grid[10, 3:18, 10] = 0

    skeleton = extract_skeleton(grid)

    assert count_skeleton_junctions(skeleton) == 1


# --------------- ANALISI DELLA MORFOLOGIA COMPLETA ----------------

def test_analyze_morphology_straight_tunnel():
    grid = create_rock_grid()
    grid[3:18, 10, 10] = 0

    result = analyze_morphology(grid)

    assert result["num_components"] == 1
    assert result["largest_component"] == 15
    assert result["largest_component_ratio"] == 1.0
    assert result["num_endpoints"] == 2
    assert result["num_junctions"] == 0


def test_analyze_morphology_empty_grid():
    grid = create_rock_grid()

    result = analyze_morphology(grid)

    assert result["num_components"] == 0
    assert result["largest_component"] == 0
    assert result["largest_component_ratio"] == 0.0
    assert result["num_endpoints"] == 0
    assert result["num_junctions"] == 0


def test_analyze_morphology_separate_tunnels():
    grid = create_rock_grid()
    grid[3:8, 5, 5] = 0
    grid[13:18, 15, 15] = 0

    result = analyze_morphology(grid)

    assert result["num_components"] == 2
    assert result["largest_component"] == 5
    assert result["largest_component_ratio"] == 0.5
