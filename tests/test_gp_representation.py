
import pytest

from src.gp_representation import Node, evaluate_tree, validate_tree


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
