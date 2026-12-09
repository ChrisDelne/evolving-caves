
"""Interpret the best evolved rule using its tree and truth table."""

import json
from pathlib import Path

from src.gp_representation import (
    evaluate_tree,
    tree_from_dict,
)

from experiments.config import load_config
from experiments.rules import make_baseline_rule


def count_nodes(node) -> int:
    """Count all nodes in a GP tree."""
    return 1 + sum(count_nodes(child) for child in node.children)


def calculate_tree_depth(node) -> int:
    """Calculate the maximum depth of a GP tree.

    The root node has depth 0.
    """
    if not node.children:
        return 0

    return 1 + max(
        calculate_tree_depth(child)
        for child in node.children
    )


def load_best_tree(path: Path):
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return tree_from_dict(data)


def main():
    config = load_config()
    model_path = config.paths.results_path / "best_tree.json"
    baseline_rule = make_baseline_rule(
        config.baseline.keep_rock_if_n_less_than
    )
    best_tree = load_best_tree(model_path)

    print("EVOLVED RULE ANALYSIS")
    print("=====================")

    print(f"Tree depth: {calculate_tree_depth(best_tree)}")
    print(f"Tree nodes: {count_nodes(best_tree)}")

    print("\nTruth table:")
    print("n | GP | Baseline")

    gp_dig_values = []
    baseline_dig_values = []

    for n in range(25):
        gp_result = evaluate_tree(best_tree, n)
        baseline_result = baseline_rule(n)

        print(f"{n:2} | {int(gp_result)}  | {int(baseline_result)}")

        if gp_result is False:
            gp_dig_values.append(n)

        if baseline_result is False:
            baseline_dig_values.append(n)

    print("\nRULE BEHAVIOR")
    print("=============")

    print(f"GP digs for n values: {gp_dig_values}")
    print(f"GP keeps rock for {25 - len(gp_dig_values)} values")

    print(f"Baseline digs for n values: {baseline_dig_values}")
    print(f"Baseline keeps rock for {25 - len(baseline_dig_values)} values")


if __name__ == "__main__":
    main()
