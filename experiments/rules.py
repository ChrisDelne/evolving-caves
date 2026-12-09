"""Reusable experiment rules."""

from collections.abc import Callable


def make_baseline_rule(keep_rock_if_n_less_than: int) -> Callable[[int], bool]:
    """Create the baseline rule for a configured rock-neighbor threshold."""
    return lambda n: n < keep_rock_if_n_less_than


def describe_baseline_rule(keep_rock_if_n_less_than: int) -> str:
    return f"(n < {keep_rock_if_n_less_than})"
