
from src.evolution import (
    generate_initial_population,
    select_parent,
    subtree_crossover,
    get_tree_depth,
    clone_tree,
    subtree_mutation,
    create_next_generation,
    evaluate_population,
    run_evolution
)
from src.gp_representation import (
    Node,
    validate_tree,
    generate_random_tree,
    evaluate_tree
)

import random

import numpy as np
import pytest

from src.initialization import generate_initial_grid
from src.metrics import evaluate_rule


#------------------ TEST SULLA POPOLAZIONE INIZIALE ------------------

#Funzione ausiliaria
def get_tree_depth(node: Node) -> int:
    """Return the maximum depth of a tree, measured in edges."""

    if not node.children:
        return 0

    return 1 + max(get_tree_depth(child) for child in node.children)


def test_initial_population_has_30_individuals():
    population = generate_initial_population(seed=42)

    assert len(population) == 30


def test_initial_population_uses_configured_size_and_depth_range():
    population = generate_initial_population(
        seed=42,
        population_size=12,
        min_depth=3,
        max_depth=4,
    )

    depths = [get_tree_depth(tree) for tree in population]

    assert len(population) == 12
    assert all(2 <= depth <= 4 for depth in depths)
    assert {3, 4}.issubset(set(depths))


def test_initial_population_is_reproducible():
    population_a = generate_initial_population(seed=42)
    population_b = generate_initial_population(seed=42)

    assert population_a == population_b


def test_all_population_trees_are_valid():
    population = generate_initial_population(seed=42)

    assert all(validate_tree(tree) for tree in population)


def test_population_respects_depth_limits():
    population = generate_initial_population(seed=42)

    depths = [get_tree_depth(tree) for tree in population]

    assert all(2 <= depth <= 5 for depth in depths)
    assert {2, 3, 4, 5}.issubset(set(depths))


#------------------ TEST SULLA SELEZIONE DEI GENITORI ------------------

def test_tournament_selection_returns_best_sampled_candidate():
    population = [
        Node("boolean", "<", [Node("numeric", "n", []), Node("numeric", 5, [])]),
        Node("boolean", "<", [Node("numeric", "n", []), Node("numeric", 10, [])]),
        Node("boolean", "<", [Node("numeric", "n", []), Node("numeric", 15, [])]),
        Node("boolean", "<", [Node("numeric", "n", []), Node("numeric", 20, [])]),
    ]

    fitness_scores = [0.2, 0.8, 0.5, 0.9]

    # Riproduce lo stesso torneo casuale
    expected_rng = random.Random(42)
    candidates = [
        expected_rng.randrange(len(population))
        for _ in range(3)
    ]
    expected_index = max(
        candidates,
        key=lambda index: fitness_scores[index],
    )

    selected = select_parent(
        population,
        fitness_scores,
        rng=random.Random(42),
        tournament_size=3,
    )

    assert selected == population[expected_index]


def test_tournament_selection_with_one_individual():
    individual = Node(
        "boolean",
        "<",
        [Node("numeric", "n", []), Node("numeric", 10, [])],
    )

    selected = select_parent(
        [individual],
        [0.8],
        rng=random.Random(42),
        tournament_size=3,
    )

    assert selected == individual


def test_tournament_selection_rejects_empty_population():
    with pytest.raises(ValueError):
        select_parent([], [], random.Random(42))


def test_tournament_selection_rejects_mismatched_lengths():
    population = [
        Node("boolean", "<", [Node("numeric", "n", []), Node("numeric", 10, [])])
    ]

    with pytest.raises(ValueError):
        select_parent(population, [], random.Random(42))


def test_tournament_selection_rejects_invalid_tournament_size():
    population = [
        Node("boolean", "<", [Node("numeric", "n", []), Node("numeric", 10, [])])
    ]

    with pytest.raises(ValueError):
        select_parent(population, [0.8], random.Random(42), tournament_size=0)


# ------------------ TEST SUL CROSSOVER ------------------

def test_crossover_returns_two_valid_offspring():
    parent_a = generate_random_tree("full", 4, seed=10)
    parent_b = generate_random_tree("grow", 4, seed=20)

    child_a, child_b = subtree_crossover(
        parent_a,
        parent_b,
        random.Random(42),
        max_depth=5,
    )

    assert validate_tree(child_a)
    assert validate_tree(child_b)


def test_crossover_respects_maximum_depth():
    parent_a = generate_random_tree("full", 5, seed=10)
    parent_b = generate_random_tree("full", 5, seed=20)

    child_a, child_b = subtree_crossover(
        parent_a,
        parent_b,
        random.Random(42),
        max_depth=5,
    )

    assert get_tree_depth(child_a) <= 5
    assert get_tree_depth(child_b) <= 5


def test_crossover_does_not_modify_parents():
    parent_a = generate_random_tree("full", 4, seed=10)
    parent_b = generate_random_tree("grow", 4, seed=20)

    original_a = clone_tree(parent_a)
    original_b = clone_tree(parent_b)

    subtree_crossover(
        parent_a,
        parent_b,
        random.Random(42),
    )

    assert parent_a == original_a
    assert parent_b == original_b


def test_crossover_is_reproducible():
    parent_a = generate_random_tree("full", 4, seed=10)
    parent_b = generate_random_tree("grow", 4, seed=20)

    children_a = subtree_crossover(
        parent_a,
        parent_b,
        random.Random(42),
    )

    children_b = subtree_crossover(
        parent_a,
        parent_b,
        random.Random(42),
    )

    assert children_a == children_b


def test_crossover_rejects_invalid_max_depth():
    parent_a = generate_random_tree("full", 3, seed=10)
    parent_b = generate_random_tree("grow", 3, seed=20)

    with pytest.raises(ValueError):
        subtree_crossover(
            parent_a,
            parent_b,
            random.Random(42),
            max_depth=0,
        )


# ------------------ TEST SULLA MUTATION ------------------

def test_mutation_returns_valid_tree():
    individual = generate_random_tree("full", 4, seed=10)

    mutated = subtree_mutation(
        individual,
        random.Random(42),
    )

    assert validate_tree(mutated)


def test_mutation_respects_maximum_depth():
    individual = generate_random_tree("full", 5, seed=10)

    mutated = subtree_mutation(
        individual,
        random.Random(42),
        max_depth=5,
    )

    assert get_tree_depth(mutated) <= 5


def test_mutation_does_not_modify_original():
    individual = generate_random_tree("full", 4, seed=10)
    original = clone_tree(individual)

    subtree_mutation(
        individual,
        random.Random(42),
    )

    assert individual == original


def test_mutation_is_reproducible():
    individual = generate_random_tree("full", 4, seed=10)

    mutated_a = subtree_mutation(
        individual,
        random.Random(42),
    )

    mutated_b = subtree_mutation(
        individual,
        random.Random(42),
    )

    assert mutated_a == mutated_b


def test_mutation_rejects_invalid_individual():
    invalid_tree = Node("boolean", "UNKNOWN", [])

    with pytest.raises(ValueError):
        subtree_mutation(
            invalid_tree,
            random.Random(42),
        )


def test_mutation_rejects_invalid_max_depth():
    individual = generate_random_tree("full", 3, seed=10)

    with pytest.raises(ValueError):
        subtree_mutation(
            individual,
            random.Random(42),
            max_depth=0,
        )


# ------------------ TEST SULLA NUOVA GENERAZIONE ------------------

def test_next_generation_preserves_population_size():
    population = generate_initial_population(seed=10)
    fitness_scores = [i / 30 for i in range(30)]

    new_population = create_next_generation(
        population,
        fitness_scores,
        random.Random(42),
    )

    assert len(new_population) == len(population)


def test_next_generation_preserves_elites():
    population = generate_initial_population(seed=10)
    fitness_scores = [i / 30 for i in range(30)]

    new_population = create_next_generation(
        population,
        fitness_scores,
        random.Random(42),
        elite_count=2,
    )

    best_indices = sorted(
        range(len(population)),
        key=lambda index: fitness_scores[index],
        reverse=True,
    )[:2]

    for elite_index in best_indices:
        assert population[elite_index] in new_population

        # L'elite dev'essere una copia indipendente
        assert all(
            individual is not population[elite_index]
            for individual in new_population
        )


def test_next_generation_contains_only_valid_trees():
    population = generate_initial_population(seed=10)
    fitness_scores = [i / 30 for i in range(30)]

    new_population = create_next_generation(
        population,
        fitness_scores,
        random.Random(42),
    )

    assert all(validate_tree(tree) for tree in new_population)


def test_next_generation_respects_maximum_depth():
    population = generate_initial_population(seed=10)
    fitness_scores = [i / 30 for i in range(30)]

    new_population = create_next_generation(
        population,
        fitness_scores,
        random.Random(42),
        max_depth=5,
    )

    assert all(
        get_tree_depth(tree) <= 5
        for tree in new_population
    )


def test_next_generation_is_reproducible():
    population = generate_initial_population(seed=10)
    fitness_scores = [i / 30 for i in range(30)]

    generation_a = create_next_generation(
        population,
        fitness_scores,
        random.Random(42),
    )

    generation_b = create_next_generation(
        population,
        fitness_scores,
        random.Random(42),
    )

    assert generation_a == generation_b


def test_next_generation_with_one_remaining_slot():
    population = generate_initial_population(seed=10)[:3]
    fitness_scores = [0.2, 0.5, 0.9]

    new_population = create_next_generation(
        population,
        fitness_scores,
        random.Random(42),
        elite_count=2,
        crossover_offspring_fraction=1.0,
    )

    assert len(new_population) == 3
    assert all(validate_tree(tree) for tree in new_population)


def test_next_generation_rejects_mismatched_fitness():
    population = generate_initial_population(seed=10)

    with pytest.raises(ValueError):
        create_next_generation(
            population,
            [],
            random.Random(42),
        )


# ------------------ TEST SULLA VALUTAZIONE DELLA POPOLAZIONE ------------------

def test_evaluate_population_returns_one_score_per_individual():
    population = [
        generate_random_tree("full", 2, seed=10),
        generate_random_tree("grow", 2, seed=20),
    ]

    initial_grids = [
        generate_initial_grid(seed=101),
        generate_initial_grid(seed=102),
    ]

    fitness_scores, fitness_stds = evaluate_population(
        population,
        initial_grids,
        max_steps=5,
    )

    assert len(fitness_scores) == len(population)
    assert len(fitness_stds) == len(population)


def test_evaluate_population_returns_valid_fitness_values():
    population = [
        generate_random_tree("full", 2, seed=10),
        generate_random_tree("grow", 2, seed=20),
    ]

    initial_grids = [generate_initial_grid(seed=101)]

    fitness_scores, fitness_stds = evaluate_population(
        population,
        initial_grids,
        max_steps=5,
    )

    assert all(0.0 <= score <= 1.0 for score in fitness_scores)
    assert all(std >= 0.0 for std in fitness_stds)


def test_evaluate_population_uses_configured_fitness():
    population = [generate_random_tree("full", 2, seed=10)]
    initial_grids = [np.zeros((3, 3, 3), dtype=np.uint8)]

    fitness_scores, _ = evaluate_population(
        population,
        initial_grids,
        max_steps=1,
        air_density_target=1.0,
        density_weight=0.25,
        connectivity_weight=0.75,
    )

    assert fitness_scores == pytest.approx([1.0])


def test_evaluate_population_rejects_empty_population():
    with pytest.raises(ValueError):
        evaluate_population(
            [],
            [generate_initial_grid(seed=101)],
        )


def test_evaluate_population_rejects_empty_scenarios():
    population = [
        generate_random_tree("full", 2, seed=10)
    ]

    with pytest.raises(ValueError):
        evaluate_population(population, [])


# ------------------ TEST SULL'EVOLUZIONE COMPLETA ------------------

def test_run_evolution_returns_best_individual_and_history():
    population = [
        generate_random_tree("full", 2, seed=10),
        generate_random_tree("grow", 2, seed=20),
        generate_random_tree("full", 3, seed=30),
        generate_random_tree("grow", 3, seed=40),
    ]

    initial_grids = [
        generate_initial_grid(seed=101),
    ]

    best_individual, history = run_evolution(
        population,
        initial_grids,
        generations=2,
        seed=42,
        max_steps=3,
        elite_count=1,
    )

    assert validate_tree(best_individual)
    assert len(history) == 2
    assert 0.0 <= float(history[-1]["best_fitness"]) <= 1.0
    assert isinstance(history[-1]["best_rule"], str)


def test_run_evolution_prints_compact_generation_summaries(capsys):
    population = [
        generate_random_tree("full", 2, seed=10),
        generate_random_tree("grow", 2, seed=20),
    ]
    initial_grids = [generate_initial_grid(seed=101)]

    run_evolution(
        population,
        initial_grids,
        generations=2,
        seed=42,
        max_steps=3,
        elite_count=1,
    )

    output = capsys.readouterr().out.splitlines()
    generation_summaries = [
        line for line in output if line.startswith("Generation ")
    ]

    assert len(generation_summaries) == 2
    assert all("overall best" in line for line in generation_summaries)
    assert not any("Individual " in line for line in output)


def test_run_evolution_is_reproducible():
    population_a = [
        generate_random_tree("full", 2, seed=10),
        generate_random_tree("grow", 2, seed=20),
        generate_random_tree("full", 3, seed=30),
        generate_random_tree("grow", 3, seed=40),
    ]

    population_b = [
        generate_random_tree("full", 2, seed=10),
        generate_random_tree("grow", 2, seed=20),
        generate_random_tree("full", 3, seed=30),
        generate_random_tree("grow", 3, seed=40),
    ]

    initial_grids = [
        generate_initial_grid(seed=101),
    ]

    best_a, history_a = run_evolution(
        population_a, initial_grids,
        generations=2, seed=42, max_steps=3, elite_count=1,
    )

    best_b, history_b = run_evolution(
        population_b, initial_grids,
        generations=2, seed=42, max_steps=3, elite_count=1,
    )

    assert best_a == best_b
    assert history_a == history_b


def test_run_evolution_rejects_empty_population():
    with pytest.raises(ValueError):
        run_evolution([], [generate_initial_grid(seed=101)])


def test_run_evolution_rejects_empty_scenarios():
    population = [
        generate_random_tree("full", 2, seed=10),
    ]

    with pytest.raises(ValueError):
        run_evolution(population, [])


def test_run_evolution_rejects_invalid_generation_count():
    population = [
        generate_random_tree("full", 2, seed=10),
    ]

    initial_grids = [
        generate_initial_grid(seed=101),
    ]

    with pytest.raises(ValueError):
        run_evolution(population, initial_grids, generations=0)
