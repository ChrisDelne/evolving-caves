
import numpy as np
import pytest

from experiments.compare_gp_with_baseline import (
    calculate_statistics,
    calculate_paired_comparison,
    extract_paired_fitness,
)

# --------------- CALCOLO DELLE STATISTICHE -----------------

def test_calculate_statistics():
    values = np.array([1.0, 2.0, 3.0])

    result = calculate_statistics(values)

    assert result["mean"] == pytest.approx(2.0)
    assert result["std"] == pytest.approx(np.std(values))
    assert result["min"] == pytest.approx(1.0)
    assert result["max"] == pytest.approx(3.0)
    assert result["coefficient_of_variation"] == pytest.approx(
        np.std(values) / np.mean(values)
    )


def test_calculate_statistics_marks_zero_mean_cv_undefined():
    result = calculate_statistics(np.array([0.0, 0.0]))

    assert result["coefficient_of_variation"] is None


# ---------------- ESITI DEI CONFRONTI BASELINE/GP ----------------

def test_calculate_paired_comparison():
    baseline = np.array([0.5, 0.7, 0.6])
    gp = np.array([0.8, 0.6, 0.6])

    result = calculate_paired_comparison(baseline, gp)

    differences = gp - baseline

    assert result["mean_difference"] == pytest.approx(
        np.mean(differences)
    )
    assert result["std_difference"] == pytest.approx(
        np.std(differences)
    )
    assert result["min_difference"] == pytest.approx(-0.1)
    assert result["max_difference"] == pytest.approx(0.3)

    assert result["gp_wins"] == 1
    assert result["baseline_wins"] == 1
    assert result["ties"] == 1


# ------------------ ABBINAMENTO PER SEED -----------------

def test_extract_paired_fitness_matches_seeds():
    results = {
        "baseline": {
            "scenarios": [
                {"seed": 202, "fitness": 0.6},
                {"seed": 201, "fitness": 0.5},
            ]
        },
        "gp": {
            "scenarios": [
                {"seed": 201, "fitness": 0.8},
                {"seed": 202, "fitness": 0.9},
            ]
        },
    }

    baseline, gp, seeds = extract_paired_fitness(results)

    assert seeds == [201, 202]
    np.testing.assert_array_equal(baseline, [0.5, 0.6])
    np.testing.assert_array_equal(gp, [0.8, 0.9])


def test_extract_paired_fitness_rejects_different_seeds():
    results = {
        "baseline": {
            "scenarios": [
                {"seed": 201, "fitness": 0.5},
                {"seed": 202, "fitness": 0.6},
            ]
        },
        "gp": {
            "scenarios": [
                {"seed": 201, "fitness": 0.8},
                {"seed": 203, "fitness": 0.9},
            ]
        },
    }

    with pytest.raises(ValueError, match="matching seeds"):
        extract_paired_fitness(results)
