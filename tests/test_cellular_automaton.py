
import numpy as np
import pytest

from src.cellular_automaton import (
    count_rock_neighbors, 
    apply_ca_rule,
    run_ca_step,
    run_ca
)


#---------------------- TEST SUL CONTEGGIO DEI VICINI ----------------------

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


#---------------------- TEST SULLA REGOLA DI TRANSIZIONE ----------------------

def test_air_remains_air():
    grid = np.zeros((5, 5, 5), dtype=np.uint8)
    # La regola dev'essere triggerabile
    neighbor_counts = np.zeros_like(grid)

    # La regola vorrebbe cambiare lo stato in roccia
    def rule(n: int) -> bool:
        return True

    next_grid = apply_ca_rule(grid, neighbor_counts, rule)

    # Ma non deve produrre cambiamenti, per la dinamica di erosione
    assert np.all(next_grid == 0)

# Test funzionalità hard-coded in CA
def test_rock_with_25_rock_neighbors_is_excavated():
    grid = np.ones((5, 5, 5), dtype=np.uint8)
    neighbor_counts = np.full_like(grid, 25)

    def rule(n: int) -> bool:
        return True

    next_grid = apply_ca_rule(grid, neighbor_counts, rule)

    assert np.all(next_grid == 0)

# Test funzionalità hard-coded in CA
def test_rock_with_26_rock_neighbors_remains_rock():
    grid = np.ones((5, 5, 5), dtype=np.uint8)
    neighbor_counts = np.full_like(grid, 26)

    def rule(n: int) -> bool:
        return False

    next_grid = apply_ca_rule(grid, neighbor_counts, rule)

    assert np.all(next_grid == 1)


def test_gp_rule_is_applied():
    grid = np.ones((5, 5, 5), dtype=np.uint8)
    neighbor_counts = np.full_like(grid, 10)

    def rule(n: int) -> bool:
        return n < 18

    next_grid = apply_ca_rule(grid, neighbor_counts, rule)

    assert np.all(next_grid == 1)

# Test di coerenza temporale: aggiornamento sincrono
def test_original_grid_is_not_modified_by_rule():
    grid = np.ones((5, 5, 5), dtype=np.uint8)
    neighbor_counts = np.full_like(grid, 10)
    original_grid = grid.copy()

    def rule(n: int) -> bool:
        return False

    apply_ca_rule(grid, neighbor_counts, rule)

    assert np.array_equal(grid, original_grid)

# Test di corretta interpretazione dei vicini dalla funzione
def test_gp_rule_receives_correct_neighbor_count():
    grid = np.ones((5, 5, 5), dtype=np.uint8)
    neighbor_counts = np.full_like(grid, 10)

    received_values = []

    def rule(n: int) -> bool:
        received_values.append(n)
        return True

    apply_ca_rule(grid, neighbor_counts, rule)

    assert received_values == [10]


#---------------------- TEST SULLO STEP ----------------------

def test_run_ca_step_keeps_border_as_rock():
    grid = np.ones((5, 5, 5), dtype=np.uint8)

    # Impostiamo un voxel adiacente ad un bordo come aria
    grid[1, 2, 2] = 0

    # Scava sempre => dovrebbe farlo anche al suddetto bordo (che ha 25 vicini)
    def rule(n: int) -> bool:
        return False
    
    next_grid = run_ca_step(grid, rule)

    # Verifichiamo che i bordi siano integri
    assert np.all(next_grid[0, :, :] == 1)
    assert np.all(next_grid[-1, :, :] == 1)
    assert np.all(next_grid[:, 0, :] == 1)
    assert np.all(next_grid[:, -1, :] == 1)
    assert np.all(next_grid[:, :, 0] == 1)
    assert np.all(next_grid[:, :, -1] == 1)


def test_run_ca_step_preserves_original_grid():
    grid = np.ones((5, 5, 5), dtype=np.uint8)
    grid[2, 2, 2] = 0

    original_grid = grid.copy()

    def rule(n: int) -> bool:
        return False

    run_ca_step(grid, rule)

    assert np.array_equal(grid, original_grid)


#---------------------- TEST SUL MOTORE ----------------------

def test_run_ca_stops_when_stable():
    grid = np.ones((5, 5, 5), dtype=np.uint8) # Tutti voxel hanno 26 vicini

    def rule(n: int) -> bool: # Scava sempre
        return False

    final_grid, steps = run_ca(grid, rule)

    # Non ci sono voxel per cui la regola possa essere applicata
    assert steps == 1
    assert np.array_equal(final_grid, grid)


def test_run_ca_respects_max_steps():
    grid = np.ones((7, 7, 7), dtype=np.uint8)
    grid[3, 3, 3] = 0

    def rule(n: int) -> bool:
        return False

    final_grid, steps = run_ca(grid, rule, max_steps=2)

    expected_grid = run_ca_step(grid, rule)
    expected_grid = run_ca_step(expected_grid, rule)

    assert steps == 2
    assert np.array_equal(final_grid, expected_grid)

# Stessa logica del test run_ca_step_preserves_original_grid
def test_run_ca_does_not_modify_original_grid():
    grid = np.ones((7, 7, 7), dtype=np.uint8)
    grid[3, 3, 3] = 0

    original_grid = grid.copy()

    def rule(n: int) -> bool:
        return False

    run_ca(grid, rule)

    assert np.array_equal(grid, original_grid)
