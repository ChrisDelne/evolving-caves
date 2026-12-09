import numpy as np
import pytest

from src.metrics import (
    calculate_air_density,
    calculate_connectivity,
    calculate_fitness,
    evaluate_rule,
    analyze_air_components
)
from src.cellular_automaton import run_ca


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


#------------------ TEST SULLA FITNESS ------------------

def test_calculate_fitness_connected_air():
    grid = np.ones((5, 5, 5), dtype=np.uint8)

    grid[1, 1, 1:-1] = 0
    grid[1, 2, 1:-1] = 0
    grid[2, 1, 1:-1] = 0

    expected_density = 1.0 - abs(1 / 3 - 0.35) / 0.35

    assert calculate_fitness(grid) == pytest.approx(0.4 * expected_density + 0.6)


def test_calculate_fitness_uses_configured_target_and_weights():
    grid = np.ones((5, 5, 5), dtype=np.uint8)
    grid[1:-1, 1:-1, 1:-1] = 0

    fitness = calculate_fitness(
        grid,
        air_density_target=1.0,
        density_weight=0.25,
        connectivity_weight=0.75,
    )

    assert fitness == pytest.approx(1.0)


def test_calculate_fitness_no_air():
    grid = np.ones((5, 5, 5), dtype=np.uint8)

    assert calculate_fitness(grid) == 0.0


def test_calculate_fitness_disconnected_air():
    grid = np.ones((5, 5, 5), dtype=np.uint8)

    grid[2, 2, 2] = 0
    grid[2, 3, 3] = 0

    expected_density = 1.0 - abs(2 / 27 - 0.35) / 0.35

    assert calculate_fitness(grid) == pytest.approx(0.4 * expected_density + 0.6 * 0.5)


#------------------ TEST SULLA FITNESS DELL'INDIVIDUO ------------------

def test_evaluate_rule_returns_mean_and_std():
    grid_1 = np.ones((9, 9, 9), dtype=np.uint8)
    grid_1[4, 4, 4] = 0

    grid_2 = np.ones((9, 9, 9), dtype=np.uint8)
    grid_2[2, 2, 2] = 0
    grid_2[6, 6, 6] = 0

    initial_grids = [grid_1, grid_2]

    def keep_rock(n: int) -> bool:
        return True

    scores = []

    for grid in initial_grids:
        final_grid, _ = run_ca(grid, keep_rock, max_steps=1)
        scores.append(calculate_fitness(final_grid))

    expected_mean = np.mean(scores)
    expected_std = np.std(scores)

    mean_fitness, std_fitness = evaluate_rule(keep_rock, initial_grids, max_steps=1)

    assert mean_fitness == pytest.approx(expected_mean)
    assert std_fitness == pytest.approx(expected_std)


def test_evaluate_rule_uses_configured_fitness():
    grid = np.zeros((3, 3, 3), dtype=np.uint8)

    mean_fitness, std_fitness = evaluate_rule(
        lambda n: True,
        [grid],
        max_steps=1,
        air_density_target=1.0,
        density_weight=0.25,
        connectivity_weight=0.75,
    )

    assert mean_fitness == pytest.approx(1.0)
    assert std_fitness == pytest.approx(0.0)


def test_evaluate_rule_rejects_empty_scenarios():
    with pytest.raises(ValueError):
        evaluate_rule(lambda n: True, [])


#------------------ TEST SULLE COMPONENTI DEL VOLUME D'ARIA ------------------

def test_analyze_air_components_single_component():
    grid = np.ones((7, 7, 7), dtype=np.uint8)
    grid[3, 3, 3] = 0

    assert analyze_air_components(grid) == (1, 1, 1)


def test_analyze_air_components_multiple_components():
    grid = np.ones((7, 7, 7), dtype=np.uint8)

    grid[2, 2, 2] = 0
    grid[4, 4, 4] = 0

    assert analyze_air_components(grid) == (2, 1, 2)


def test_analyze_air_components_connected_region():
    grid = np.ones((7, 7, 7), dtype=np.uint8)

    grid[2, 2, 2] = 0
    grid[3, 2, 2] = 0
    grid[4, 2, 2] = 0

    assert analyze_air_components(grid) == (1, 3, 3)


def test_analyze_air_components_no_air():
    grid = np.ones((7, 7, 7), dtype=np.uint8)

    assert analyze_air_components(grid) == (0, 0, 0)
