
import random

from src.gp_representation import Node, generate_random_tree


def generate_initial_population(
    seed: int | None = None,
    max_attempts: int = 20,
) -> list[Node]:
    """Generate an initial population using Ramped Half-and-Half."""

    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1.")

    rng = random.Random(seed)

    # Suddivido gli individui secondo le combinazioni di (metodo generativo, profondità massima)
    generation_plan = [
        ("full", 2), ("full", 2),
        ("full", 2), ("full", 2),
        ("grow", 2), ("grow", 2),
        ("grow", 2), ("grow", 2),

        ("full", 3), ("full", 3),
        ("full", 3), ("full", 3),
        ("grow", 3), ("grow", 3),
        ("grow", 3), ("grow", 3),

        ("full", 4), ("full", 4),
        ("full", 4), ("full", 4),
        ("grow", 4), ("grow", 4),
        ("grow", 4),

        ("full", 5), ("full", 5),
        ("full", 5),
        ("grow", 5), ("grow", 5),
        ("grow", 5), ("grow", 5),
    ]

    # Mescola in modo che gli individui non siano raggruppati per profondità o metodo generativo
    rng.shuffle(generation_plan)

    population: list[Node] = []

    for method, depth in generation_plan:
        for _ in range(max_attempts):
            tree = generate_random_tree(
                method=method,
                max_depth=depth,
                seed=rng.randrange(0, 2**32),
            )

            # Evita duplicati strutturali esatti quando possibile.
            if tree not in population:
                break

        # Se tutti i tentativi producono duplicati, accetta l'ultimo albero.
        population.append(tree)

    return population


def select_parent(
    population: list[Node],
    fitness_scores: list[float],
    rng: random.Random, # Lo stesso generatore usato in precedenza
    tournament_size: int = 3,
) -> Node:
    """Select a parent using tournament selection."""

    if not population:
        raise ValueError("Population must not be empty.")

    if len(population) != len(fitness_scores):
        raise ValueError(
            "Population and fitness scores must have the same length."
        )

    if tournament_size < 1:
        raise ValueError("Tournament size must be at least 1.")

    # Campiona indici con ripetizione
    candidates = [
        rng.randrange(len(population))
        for _ in range(tournament_size)
    ]

    # Seleziona l'individuo del torneo con la fitness maggiore
    winner_index = max(
        candidates,
        key=lambda index: fitness_scores[index],
    )

    return population[winner_index]
