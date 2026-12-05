
import pytest

from src.gp_representation import (
    Node,
    evaluate_tree,
    validate_tree,
    generate_random_tree,
    tree_from_dict,
    tree_to_dict
)


def create_comparison(operator: str, constant: int) -> Node:
    """Support function to create a comparison between n and an integer constant."""

    return Node(
        node_type="boolean",
        value=operator,
        children=[
            Node("numeric", "n", []),
            Node("numeric", constant, []),
        ],
    )


#------------------ TEST SUI NODI DELL'ALBERO ------------------

def test_evaluate_less_than():
    tree = create_comparison("<", 18)

    assert evaluate_tree(tree, 10) is True
    assert evaluate_tree(tree, 18) is False
    assert evaluate_tree(tree, 20) is False


def test_evaluate_greater_than():
    tree = create_comparison(">", 5)

    assert evaluate_tree(tree, 10) is True
    assert evaluate_tree(tree, 5) is False
    assert evaluate_tree(tree, 3) is False


def test_evaluate_equal():
    tree = create_comparison("==", 5)

    assert evaluate_tree(tree, 5) is True
    assert evaluate_tree(tree, 4) is False


def test_evaluate_less_equal():
    tree = create_comparison("<=", 5)

    assert evaluate_tree(tree, 5) is True
    assert evaluate_tree(tree, 6) is False


def test_evaluate_greater_equal():
    tree = create_comparison(">=", 5)

    assert evaluate_tree(tree, 5) is True
    assert evaluate_tree(tree, 4) is False


def test_evaluate_and():
    tree = Node(
        "boolean",
        "AND",
        [
            create_comparison("<", 18),
            create_comparison(">=", 5),
        ],
    )

    assert evaluate_tree(tree, 3) is False
    assert evaluate_tree(tree, 10) is True
    assert evaluate_tree(tree, 20) is False


def test_evaluate_or():
    tree = Node(
        "boolean",
        "OR",
        [
            create_comparison("<", 5),
            create_comparison(">", 18),
        ],
    )

    assert evaluate_tree(tree, 3) is True
    assert evaluate_tree(tree, 10) is False
    assert evaluate_tree(tree, 20) is True


def test_evaluate_not():
    tree = Node(
        "boolean",
        "NOT",
        [create_comparison("<", 5)],
    )

    assert evaluate_tree(tree, 3) is False
    assert evaluate_tree(tree, 10) is True


def test_evaluate_unknown_operator():
    tree = Node("boolean", "UNKNOWN", [])

    with pytest.raises(ValueError):
        evaluate_tree(tree, 10)


#------------------ TEST SULLA VALIDAZIONE DELL'ALBERO ------------------

def test_validate_valid_expression():
    tree = Node(
        "boolean",
        "AND",
        [
            create_comparison("<", 18),
            create_comparison(">=", 5),
        ],
    )

    assert validate_tree(tree) is True


def test_validate_numeric_constant():
    assert validate_tree(Node("numeric", 10, [])) is True


def test_validate_invalid_constant():
    assert validate_tree(Node("numeric", 25, [])) is False


def test_validate_invalid_and_children():
    tree = Node(
        "boolean",
        "AND",
        [
            Node("numeric", 18, []),
            Node("numeric", 5, []),
        ],
    )

    assert validate_tree(tree) is False


def test_validate_invalid_comparison_children():
    tree = Node(
        "boolean",
        "<",
        [
            Node("boolean", "AND", []),
            Node("numeric", 18, []),
        ],
    )

    assert validate_tree(tree) is False


def test_validate_not_with_wrong_number_of_children():
    tree = Node(
        "boolean",
        "NOT",
        [
            create_comparison("<", 5),
            create_comparison(">", 18),
        ],
    )

    assert validate_tree(tree) is False


def test_validate_unknown_operator():
    tree = Node("boolean", "XOR", [])

    assert validate_tree(tree) is False


def test_validate_tree_rejects_constant_on_left():
    tree = Node(
        "boolean",
        "<=",
        [
            Node("numeric", 5, []),
            Node("numeric", 21, []),
        ],
    )

    assert not validate_tree(tree)


def test_validate_tree_rejects_variable_on_right():
    tree = Node(
        "boolean",
        "==",
        [
            Node("numeric", "n", []),
            Node("numeric", "n", []),
        ],
    )

    assert not validate_tree(tree)


def test_validate_tree_accepts_valid_comparison():
    tree = Node(
        "boolean",
        "<=",
        [
            Node("numeric", "n", []),
            Node("numeric", 21, []),
        ],
    )

    assert validate_tree(tree)


def test_evaluate_tree_numeric_constant():
    node = Node("numeric", 5, [])

    assert evaluate_tree(node, 10) == 5


#------------------ TEST SULLA GENERAZIONE DELL'ALBERO ------------------

# Funzione di supporto ai test
def get_tree_depth(node: Node) -> int:
    """Calculate tree depth, with the root at depth zero."""

    if not node.children:
        return 0

    return 1 + max(get_tree_depth(child) for child in node.children)


def test_generate_full_tree():
    tree = generate_random_tree(
        method="full",
        max_depth=4,
        seed=42,
    )

    assert validate_tree(tree) is True
    assert get_tree_depth(tree) == 4


def test_generate_grow_tree():
    tree = generate_random_tree(
        method="grow",
        max_depth=5,
        seed=42,
    )

    assert validate_tree(tree) is True
    assert 2 <= get_tree_depth(tree) <= 5


def test_generate_tree_is_reproducible():
    tree_1 = generate_random_tree("grow", 4, seed=42)
    tree_2 = generate_random_tree("grow", 4, seed=42)

    assert tree_1 == tree_2


def test_generate_tree_rejects_invalid_method():
    with pytest.raises(ValueError):
        generate_random_tree("invalid", 4)


def test_generate_tree_rejects_invalid_depth():
    with pytest.raises(ValueError):
        generate_random_tree("full", 1)

# Funzione di supporto al test
def get_leaf_depths(node: Node, depth: int = 0) -> list[int]:
    """Return the depth of every leaf in the tree."""

    if not node.children:
        return [depth]

    leaf_depths = []

    for child in node.children:
        leaf_depths.extend(get_leaf_depths(child, depth + 1))

    return leaf_depths


def test_full_tree_leaves_have_same_depth():
    max_depth = 4

    tree = generate_random_tree(
        method="full",
        max_depth=max_depth,
        seed=42,
    )

    leaf_depths = get_leaf_depths(tree)

    assert all(depth == max_depth for depth in leaf_depths)


#------------------ TEST SULLA SERIALIZZAZIONE DELL'ALBERO ------------------

def test_tree_serialization_round_trip():
    original = generate_random_tree("grow", 4, seed=42)

    serialized = tree_to_dict(original)
    reconstructed = tree_from_dict(serialized)

    assert reconstructed == original
    assert validate_tree(reconstructed)


def test_tree_from_dict_rejects_invalid_tree():
    invalid_data = {
        "node_type": "boolean",
        "value": "AND",
        "children": [],
    }

    with pytest.raises(ValueError):
        tree_from_dict(invalid_data)
