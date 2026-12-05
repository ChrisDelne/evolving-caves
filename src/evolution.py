
import random

from src.gp_representation import (
    Node,
    generate_random_tree,
    validate_tree
)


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

# Funzioni utili al crossover (Strongly Typed)
def clone_tree(node: Node) -> Node:
    """Create an independent copy of a tree."""

    return Node(
        node.node_type,
        node.value,
        [clone_tree(child) for child in node.children],
    )


def get_node_paths(
    node: Node,
    path: tuple[int, ...] = (),
) -> list[tuple[tuple[int, ...], str]]:
    """Return all node paths and their types."""

    paths = [(path, node.node_type)]

    for index, child in enumerate(node.children):
        paths.extend(
            get_node_paths(child, path + (index,))
        )

    return paths


def get_node_at_path(
    node: Node,
    path: tuple[int, ...],
) -> Node:
    """Return the node located at the given path."""

    current = node

    for index in path:
        current = current.children[index]

    return current


def replace_subtree(
    node: Node,
    path: tuple[int, ...],
    replacement: Node,
) -> Node:
    """Return a new tree with the selected subtree replaced."""

    if not path:
        return clone_tree(replacement)

    new_node = clone_tree(node)
    current = new_node

    for index in path[:-1]:
        current = current.children[index]

    current.children[path[-1]] = clone_tree(replacement)

    return new_node


def get_tree_depth(node: Node) -> int:
    """Return the maximum tree depth, measured in edges."""

    if not node.children:
        return 0

    return 1 + max(
        get_tree_depth(child)
        for child in node.children
    )


def subtree_crossover(
    parent_a: Node,
    parent_b: Node,
    rng: random.Random,
    max_depth: int = 5,
    max_attempts: int = 20,
) -> tuple[Node, Node]:
    """Perform strongly typed subtree crossover."""

    if max_depth < 1:
        raise ValueError("Maximum depth must be at least 1.")

    if max_attempts < 1:
        raise ValueError("Maximum attempts must be at least 1.")

    paths_a = get_node_paths(parent_a)
    paths_b = get_node_paths(parent_b)

    for _ in range(max_attempts):

        # Select a random node in parent A.
        path_a, node_type_a = rng.choice(paths_a)

        # Find nodes of the same type in parent B.
        compatible_paths_b = [
            path
            for path, node_type in paths_b
            if node_type == node_type_a
        ]

        if not compatible_paths_b:
            continue

        path_b = rng.choice(compatible_paths_b)

        # Retrieve the selected subtrees.
        subtree_a = get_node_at_path(parent_a, path_a)
        subtree_b = get_node_at_path(parent_b, path_b)

        # Exchange the selected subtrees.
        child_a = replace_subtree(
            parent_a,
            path_a,
            subtree_b,
        )

        child_b = replace_subtree(
            parent_b,
            path_b,
            subtree_a,
        )

        # Validate both offspring.
        if (
            validate_tree(child_a)
            and validate_tree(child_b)
            and get_tree_depth(child_a) <= max_depth
            and get_tree_depth(child_b) <= max_depth
        ):
            return child_a, child_b

    # If no valid crossover is found, return unchanged copies.
    return clone_tree(parent_a), clone_tree(parent_b)
