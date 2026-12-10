
import random

from src.gp_representation import (
    Node,
    generate_random_tree,
    validate_tree,
    evaluate_tree,
    tree_to_string
)

from collections.abc import Sequence
from src.metrics import evaluate_rule


def generate_initial_population(
    seed: int | None = None,
    max_attempts: int = 20,
    population_size: int = 30,
    min_depth: int = 2,
    max_depth: int = 5,
) -> list[Node]:
    """Generate an initial population using Ramped Half-and-Half."""

    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1.")
    if population_size < 1:
        raise ValueError("Population size must be at least 1.")
    if min_depth < 2 or max_depth < min_depth:
        raise ValueError("Invalid initial tree depth range.")

    rng = random.Random(seed)

    generation_options = [
        (method, depth)
        for depth in range(min_depth, max_depth + 1)
        for method in ("full", "grow")
    ]
    generation_plan = [
        generation_options[index % len(generation_options)]
        for index in range(population_size)
    ]

    # Avoid grouping individuals by generation method or target depth.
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
    crossover_offspring_fraction: float = 0.7,
    max_depth: int = 5,
    tournament_size: int = 3,
    max_subtree_depth: int = 2,
    max_attempts: int = 20,
) -> list[Node]:
    """Create the next generation using elitism, crossover and mutation."""

    if not population:
        raise ValueError("Population must not be empty.")

    if len(population) != len(fitness_scores):
        raise ValueError("Population and fitness scores must have the same length.")

    if not 0 <= elite_count <= len(population):
        raise ValueError("Invalid elite count.")

    if not 0.0 <= crossover_offspring_fraction <= 1.0:
        raise ValueError(
            "Crossover offspring fraction must be between 0 and 1."
        )

    if max_depth < 1:
        raise ValueError("Maximum depth must be at least 1.")

    if tournament_size < 1:
        raise ValueError("Tournament size must be at least 1.")

    # Mantiene gli individui migliori (elitism)
    sorted_indices = sorted(
        range(len(population)),
        key=lambda index: fitness_scores[index],
        reverse=True,
    )

    new_population = [
        clone_tree(population[index])
        for index in sorted_indices[:elite_count]
    ]

    remaining_slots = len(population) - elite_count

    # Allocate non-elite offspring slots by operator; this is not a per-child
    # probability.
    crossover_slots = round(
        remaining_slots * crossover_offspring_fraction
    )
    mutation_slots = remaining_slots - crossover_slots

    # Genera prole da crossover
    while crossover_slots > 0:
        parent_a = select_parent(
            population, fitness_scores, rng, tournament_size
        )
        parent_b = select_parent(
            population, fitness_scores, rng, tournament_size
        )

        child_a, child_b = subtree_crossover(
            parent_a,
            parent_b,
            rng,
            max_depth=max_depth,
            max_attempts=max_attempts,
        )

        new_population.append(child_a)
        crossover_slots -= 1

        if crossover_slots > 0:
            new_population.append(child_b)
            crossover_slots -= 1

    # Genera prole da mutation
    for _ in range(mutation_slots):
        parent = select_parent(
            population, fitness_scores, rng, tournament_size
        )

        child = subtree_mutation(
            parent,
            rng,
            max_depth=max_depth,
            max_subtree_depth=max_subtree_depth,
            max_attempts=max_attempts,
        )

        new_population.append(child)

    # Randomizza l'ordine della prole mantenendo l'elite in cima
    offspring = new_population[elite_count:]
    rng.shuffle(offspring)
    new_population = new_population[:elite_count] + offspring

    return new_population


def evaluate_population(
    population: list[Node],
    initial_grids: Sequence,
    max_steps: int = 20,
    verbose: bool = False,
    air_density_target: float = 0.35,
    density_weight: float = 0.4,
    connectivity_weight: float = 0.6,
) -> tuple[list[float], list[float]]:
    """Evaluate every individual on the same initial scenarios."""

    if not population:
        raise ValueError("Population must not be empty.")

    for index, individual in enumerate(population):
        if not validate_tree(individual):
            raise ValueError(
                f"Individual {index} does not follow the GP grammar."
            )

    if not initial_grids:
        raise ValueError("At least one initial grid is required.")

    fitness_scores = []
    fitness_stds = []

    for index, individual in enumerate(population, start=1):

        if verbose:
            expression = tree_to_string(individual)
            print(
                f"  Individual {index}/{len(population)}: "
                f"{expression}"
            )

        rule = lambda n, tree=individual: bool(evaluate_tree(tree, n))

        mean_fitness, std_fitness = evaluate_rule(
            rule,
            initial_grids,
            max_steps=max_steps,
            air_density_target=air_density_target,
            density_weight=density_weight,
            connectivity_weight=connectivity_weight,
        )

        fitness_scores.append(mean_fitness)
        fitness_stds.append(std_fitness)

        if verbose:
            print(
                f"    Mean fitness: {mean_fitness:.4f} "
                f"| Scenario std: {std_fitness:.4f}"
            )

    return fitness_scores, fitness_stds

# Motore del GP: coordina tutte le altre funzioni per eseguire l'evoluzione
def run_evolution(
    initial_population: list[Node],
    initial_grids: Sequence,
    generations: int = 30,
    seed: int | None = None,
    max_steps: int = 20,
    elite_count: int = 2,
    crossover_offspring_fraction: float = 0.7,
    max_depth: int = 5,
    tournament_size: int = 3,
    max_subtree_depth: int = 2,
    max_attempts: int = 20,
    air_density_target: float = 0.35,
    density_weight: float = 0.4,
    connectivity_weight: float = 0.6,
) -> tuple[Node, list[dict[str, int | float | str]]]:
    """Run the genetic programming evolution process."""

    if not initial_population:
        raise ValueError("Initial population must not be empty.")

    if not initial_grids:
        raise ValueError("At least one initial grid is required.")

    if generations < 1:
        raise ValueError("Generations must be at least 1.")

    rng = random.Random(seed)

    population = initial_population

    best_individual = None
    best_fitness = float("-inf")

    history: list[dict[str, int | float | str]] = []

    for generation in range(1, generations + 1):
        fitness_scores, fitness_stds = evaluate_population(
            population,
            initial_grids,
            max_steps=max_steps,
            air_density_target=air_density_target,
            density_weight=density_weight,
            connectivity_weight=connectivity_weight,
        )

        best_index = max(
            range(len(population)),
            key=lambda index: fitness_scores[index],
        )

        generation_best = fitness_scores[best_index]
        generation_mean = float(sum(fitness_scores) / len(fitness_scores))
        generation_best_std = fitness_stds[best_index]

        generation_best_individual = population[best_index]
        generation_best_rule = tree_to_string(generation_best_individual)

        history.append(
            {
                "generation": generation,
                "best_fitness": generation_best,
                "mean_fitness": generation_mean,
                "best_fitness_std": generation_best_std,
                "best_rule": generation_best_rule,
            }
        )

        # Mantieni una copia del milgior individuo trovato finora
        is_new_best = generation_best > best_fitness
        if is_new_best:
            best_fitness = generation_best
            best_individual = clone_tree(generation_best_individual)

        new_best_label = " (new overall best)" if is_new_best else ""
        print(
            f"Generation {generation:02d}/{generations} | "
            f"best {generation_best:.4f} | "
            f"mean {generation_mean:.4f} | "
            f"best scenario std {generation_best_std:.4f} | "
            f"overall best {best_fitness:.4f}"
            f"{new_best_label}"
        )

        # Dopo l'ultima valutazione, nessuna nuova generazione
        if generation < generations:
            population = create_next_generation(
                population,
                fitness_scores,
                rng,
                elite_count=elite_count,
                crossover_offspring_fraction=crossover_offspring_fraction,
                max_depth=max_depth,
                tournament_size=tournament_size,
                max_subtree_depth=max_subtree_depth,
                max_attempts=max_attempts,
            )

    if best_individual is None:
        raise RuntimeError("Evolution did not produce a best individual.")

    print("\n========== EVOLUTION COMPLETE ==========")
    print(f"Best rule found: {tree_to_string(best_individual)}")
    print(f"Best fitness: {best_fitness:.4f}")

    return best_individual, history
