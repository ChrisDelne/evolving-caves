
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

        # Seleziona un nodo casuale da parent A
        path_a, node_type_a = rng.choice(paths_a)

        # Seleziona nodi compatibili dal parent B.
        compatible_paths_b = [
            path
            for path, node_type in paths_b
            if node_type == node_type_a
        ]

        if not compatible_paths_b:
            continue

        path_b = rng.choice(compatible_paths_b)

        # Ottiene i soggetti selezionati
        subtree_a = get_node_at_path(parent_a, path_a)
        subtree_b = get_node_at_path(parent_b, path_b)

        # Scambia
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

        # Valida la prole
        if (
            validate_tree(child_a)
            and validate_tree(child_b)
            and get_tree_depth(child_a) <= max_depth
            and get_tree_depth(child_b) <= max_depth
        ):
            return child_a, child_b

    # Se nessun crossover è valido, ritorna copie dei genitori
    return clone_tree(parent_a), clone_tree(parent_b)

# Funzione di supporto alla mutation
def _generate_boolean_subtree(
    rng: random.Random,
    max_depth: int,
) -> Node:
    """Generate a random boolean subtree within a depth limit."""

    if max_depth < 1:
        raise ValueError("Boolean subtree depth must be at least 1.")

    # A comparison is the simplest valid boolean subtree.
    if max_depth == 1 or rng.random() < 0.5:
        operator = rng.choice(["<", ">", "==", "<=", ">="])
        constant = rng.randint(0, 24)

        return Node(
            "boolean",
            operator,
            [
                Node("numeric", "n", []),
                Node("numeric", constant, []),
            ],
        )

    operator = rng.choice(["AND", "OR", "NOT"])
    child_depth = max_depth - 1

    if operator == "NOT":
        children = [
            _generate_boolean_subtree(rng, child_depth)
        ]
    else:
        children = [
            _generate_boolean_subtree(rng, child_depth),
            _generate_boolean_subtree(rng, child_depth),
        ]

    return Node("boolean", operator, children)


def subtree_mutation(
    individual: Node,
    rng: random.Random,
    max_depth: int = 5,
    max_subtree_depth: int = 2,
    max_attempts: int = 20,
) -> Node:
    """Perform strongly typed subtree mutation."""

    if max_depth < 1:
        raise ValueError("Maximum tree depth must be at least 1.")

    if max_subtree_depth < 1:
        raise ValueError("Maximum subtree depth must be at least 1.")

    if max_attempts < 1:
        raise ValueError("Maximum attempts must be at least 1.")

    if not validate_tree(individual):
        raise ValueError("Individual must be a valid GP tree.")

    if get_tree_depth(individual) > max_depth:
        raise ValueError("Individual exceeds the maximum tree depth.")

    paths = get_node_paths(individual)

    # Seleziona nodi booleani o costanti numeriche
    # escludendo la variabile "n" per evitare situazioni tipo (17 < 8)
    # n sempre a sinistra e costante a destra
    eligible_paths = []

    for path, node_type in paths:
        node = get_node_at_path(individual, path)

        if node_type == "boolean":
            available_depth = max_depth - len(path)

            if available_depth >= 1:
                eligible_paths.append(path)

        elif node_type == "numeric" and type(node.value) is int:
            eligible_paths.append(path)

    if not eligible_paths:
        return clone_tree(individual)

    for _ in range(max_attempts):
        path = rng.choice(eligible_paths)
        selected_node = get_node_at_path(individual, path)

        if selected_node.node_type == "boolean":
            available_depth = max_depth - len(path)
            replacement_depth = min(
                max_subtree_depth,
                available_depth,
            )

            replacement = _generate_boolean_subtree(
                rng,
                replacement_depth,
            )

        else:
            replacement = Node(
                "numeric",
                rng.randint(0, 24),
                [],
            )

        mutated = replace_subtree(
            individual,
            path,
            replacement,
        )

        if (
            validate_tree(mutated)
            and get_tree_depth(mutated) <= max_depth
        ):
            return mutated

    # Nessuna mutazione valida => ritorna copia dell'individuo originale
    return clone_tree(individual)


def create_next_generation(
    population: list[Node],
    fitness_scores: list[float],
    rng: random.Random,
    elite_count: int = 2,
    crossover_probability: float = 0.7,
    max_depth: int = 5,
    tournament_size: int = 3,
) -> list[Node]:
    """Create a new generation using elitism, crossover and mutation."""

    if not population:
        raise ValueError("Population must not be empty.")

    if len(population) != len(fitness_scores):
        raise ValueError(
            "Population and fitness scores must have the same length."
        )

    if not 0 <= elite_count <= len(population):
        raise ValueError("Invalid elite count.")

    if not 0.0 <= crossover_probability <= 1.0:
        raise ValueError("Crossover probability must be between 0 and 1.")

    if max_depth < 1:
        raise ValueError("Maximum depth must be at least 1.")

    if tournament_size < 1:
        raise ValueError("Tournament size must be at least 1.")

    # Identifica i migliori individui (elitismo)
    ranked_indices = sorted(
        range(len(population)),
        key=lambda index: fitness_scores[index],
        reverse=True,
    )

    # Copia i migliori senza modificarli
    new_population = [
        clone_tree(population[index])
        for index in ranked_indices[:elite_count]
    ]

    # Riempi i posti rimanenti con crossover e mutation: la popolazione deve rimanere sempre pari a 30
    # se crossover: riempi fino a due posti
    # se mutation: riempi un solo posto
    while len(new_population) < len(population):

        if rng.random() < crossover_probability:
            parent_a = select_parent(
                population,
                fitness_scores,
                rng,
                tournament_size,
            )

            parent_b = select_parent(
                population,
                fitness_scores,
                rng,
                tournament_size,
            )

            child_a, child_b = subtree_crossover(
                parent_a,
                parent_b,
                rng,
                max_depth=max_depth,
            )

            new_population.append(child_a)

            if len(new_population) < len(population):
                new_population.append(child_b)

        else:
            parent = select_parent(
                population,
                fitness_scores,
                rng,
                tournament_size,
            )

            child = subtree_mutation(
                parent,
                rng,
                max_depth=max_depth,
            )

            new_population.append(child)

    return new_population
