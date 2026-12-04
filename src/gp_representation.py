
from dataclasses import dataclass
from typing import Any


@dataclass
class Node:
    """Represent a node in a strongly typed GP expression tree."""

    node_type: str
    value: Any
    children: list["Node"]

# Quale risultato produce questa espressione per un valore di n?
def evaluate_tree(node: Node, n: int) -> bool:
    """Evaluate a Boolean GP expression tree."""

    if node.value == "n":
        return n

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
        return evaluate_tree(node.children[0], n) < node.children[1].value

    if node.value == ">":
        return evaluate_tree(node.children[0], n) > node.children[1].value

    if node.value == "==":
        return evaluate_tree(node.children[0], n) == node.children[1].value

    if node.value == "<=":
        return evaluate_tree(node.children[0], n) <= node.children[1].value

    if node.value == ">=":
        return evaluate_tree(node.children[0], n) >= node.children[1].value

    raise ValueError(f"Unknown node operator: {node.value}")

# Questa espressione rispetta la grammatica e i vincoli del GP?
def validate_tree(node: Node) -> bool:
    """Check whether a GP expression tree follows the grammar."""

    if node.value == "n":
        return node.node_type == "numeric" and len(node.children) == 0

    if isinstance(node.value, int):
        return (
            node.node_type == "numeric"
            and 0 <= node.value <= 24
            and len(node.children) == 0
        )

    if node.value in ("<", ">", "==", "<=", ">="):
        if node.node_type != "boolean" or len(node.children) != 2:
            return False

        left, right = node.children

        return (
            left.node_type == "numeric"
            and right.node_type == "numeric"
            and validate_tree(left)
            and validate_tree(right)
        )

    if node.value in ("AND", "OR"):
        if node.node_type != "boolean" or len(node.children) != 2:
            return False

        return all(
            child.node_type == "boolean" and validate_tree(child)
            for child in node.children
        )

    if node.value == "NOT":
        if node.node_type != "boolean" or len(node.children) != 1:
            return False

        child = node.children[0]

        return (
            child.node_type == "boolean"
            and validate_tree(child)
        )

    return False
