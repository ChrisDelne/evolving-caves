
from dataclasses import dataclass
from typing import Any

import random


@dataclass
class Node:
    """Represent a node in a strongly typed GP expression tree."""

    node_type: str
    value: Any
    children: list["Node"]

# Quale risultato produce questa espressione per un valore di n?
def evaluate_tree(node: Node, n: int) -> bool | int:
    """Evaluate a GP expression tree for a given neighbor count."""

    if node.value == "n":
        return n

    if type(node.value) is int:
        return node.value

    if node.value == "AND":
        return (
            evaluate_tree(node.children[0], n)
            and evaluate_tree(node.children[1], n)
        )

    if node.value == "OR":
        return (
            evaluate_tree(node.children[0], n)
            or evaluate_tree(node.children[1], n)
        )

    if node.value == "NOT":
        return not evaluate_tree(node.children[0], n)

    if node.value == "<":
        return (
            evaluate_tree(node.children[0], n)
            < evaluate_tree(node.children[1], n)
        )

    if node.value == ">":
        return (
            evaluate_tree(node.children[0], n)
            > evaluate_tree(node.children[1], n)
        )

    if node.value == "==":
        return (
            evaluate_tree(node.children[0], n)
            == evaluate_tree(node.children[1], n)
        )

    if node.value == "<=":
        return (
            evaluate_tree(node.children[0], n)
            <= evaluate_tree(node.children[1], n)
        )

    if node.value == ">=":
        return (
            evaluate_tree(node.children[0], n)
            >= evaluate_tree(node.children[1], n)
        )

    raise ValueError(f"Unknown node operator: {node.value}")

# Questa espressione rispetta la grammatica e i vincoli del GP?
def validate_tree(node: Node) -> bool:
    """Check whether a tree follows the GP grammar and type constraints."""

    # Variabile numerica
    if node.value == "n":
        return (
            node.node_type == "numeric"
            and len(node.children) == 0
        )

    # Costante numerica
    if type(node.value) is int:
        return (
            node.node_type == "numeric"
            and 0 <= node.value <= 24
            and len(node.children) == 0
        )

    # Confronti devono essere sempre nella forma: variabile numerica + operatore + costante numerica
    if node.value in ("<", ">", "==", "<=", ">="):
        if node.node_type != "boolean" or len(node.children) != 2:
            return False

        left, right = node.children

        return (
            left.value == "n"
            and left.node_type == "numeric"
            and len(left.children) == 0
            and type(right.value) is int
            and right.node_type == "numeric"
            and 0 <= right.value <= 24
            and len(right.children) == 0
        )

    # Operatori booleani binari: AND, OR
    if node.value in ("AND", "OR"):
        if node.node_type != "boolean" or len(node.children) != 2:
            return False

        return all(
            child.node_type == "boolean" and validate_tree(child)
            for child in node.children
        )

    # NOT
    if node.value == "NOT":
        if node.node_type != "boolean" or len(node.children) != 1:
            return False

        child = node.children[0]

        return (
            child.node_type == "boolean"
            and validate_tree(child)
        )

    return False

# Ad uso interno
def _generate_comparison(rng: random.Random) -> Node:
    """Generate a random comparison between n and an integer constant."""

    operator = rng.choice(["<", ">", "==", "<=", ">="])
    constant = rng.randint(0, 24)

    return Node(
        node_type="boolean",
        value=operator,
        children=[
            Node("numeric", "n", []),
            Node("numeric", constant, []),
        ],
    )

# Ad uso interno
def _generate_boolean_subtree(
    depth: int,
    max_depth: int,
    method: str,
    rng: random.Random,
    force_operator: bool = False,
) -> Node:
    """Generate a Boolean subtree using Full or Grow."""

    # Al livello massimo genera sempre un confronto
    if depth == max_depth - 1:
        return _generate_comparison(rng)

    # Grow potrebbe generare un confronto anche prima del livello massimo
    # La root è sempre un operatore logico, così si garantisce la profondità minima di 2
    if method == "grow" and not force_operator:
        if rng.random() < 0.5:
            return _generate_comparison(rng)

    operator = rng.choice(["AND", "OR", "NOT"])

    if operator == "NOT":
        children = [
            _generate_boolean_subtree(
                depth + 1,
                max_depth,
                method,
                rng,
            )
        ]
    else:
        children = [
            _generate_boolean_subtree(
                depth + 1,
                max_depth,
                method,
                rng,
            ),
            _generate_boolean_subtree(
                depth + 1,
                max_depth,
                method,
                rng,
            ),
        ]

    return Node(
        node_type="boolean",
        value=operator,
        children=children,
    )


def generate_random_tree(
    method: str,
    max_depth: int,
    seed: int | None = None,
) -> Node:
    """Generate a random, strongly typed Boolean expression tree."""

    if method not in ("full", "grow"):
        raise ValueError("Method must be 'full' or 'grow'.")

    if max_depth < 2:
        raise ValueError("Maximum depth must be at least 2.")

    rng = random.Random(seed)

    return _generate_boolean_subtree(
        depth=0,
        max_depth=max_depth,
        method=method,
        rng=rng,
        force_operator=True,
    )

# Funzione di mera visualizzazione
def tree_to_string(node: Node) -> str:
    """Convert a GP expression tree into a readable expression."""

    if node.value == "n":
        return "n"

    if type(node.value) is int:
        return str(node.value)

    if node.value in ("<", ">", "==", "<=", ">="):
        left = tree_to_string(node.children[0])
        right = tree_to_string(node.children[1])
        return f"({left} {node.value} {right})"

    if node.value in ("AND", "OR"):
        left = tree_to_string(node.children[0])
        right = tree_to_string(node.children[1])
        return f"({left} {node.value} {right})"

    if node.value == "NOT":
        child = tree_to_string(node.children[0])
        return f"(NOT {child})"

    raise ValueError(f"Unknown node operator: {node.value}")

# Funzioni di salvataggio e caricamento dell'albero in formato JSON
def tree_to_dict(node: Node) -> dict[str, object]:
    """Convert a GP tree into a JSON-compatible dictionary."""

    return {
        "node_type": node.node_type,
        "value": node.value,
        "children": [
            tree_to_dict(child)
            for child in node.children
        ],
    }


def tree_from_dict(data: dict[str, object]) -> Node:
    """Reconstruct a GP tree from a dictionary."""

    node_type = data.get("node_type")
    value = data.get("value")
    children_data = data.get("children")

    if not isinstance(node_type, str):
        raise ValueError("Invalid node type in tree data.")

    if type(value) is not int and not isinstance(value, str):
        raise ValueError("Invalid node value in tree data.")

    if not isinstance(children_data, list):
        raise ValueError("Invalid children in tree data.")

    children = []

    for child_data in children_data:
        if not isinstance(child_data, dict):
            raise ValueError("Invalid child node in tree data.")

        children.append(tree_from_dict(child_data))

    node = Node(
        node_type=node_type,
        value=value,
        children=children,
    )

    if not validate_tree(node):
        raise ValueError("Loaded tree does not follow the GP grammar.")

    return node
