import pytest

from experiments.config import DEFAULT_CONFIG_PATH, load_config


def test_load_default_experiment_config():
    config = load_config()

    assert config.grid.dimensions == (24, 16, 24)
    assert config.gp.population_size == 30
    assert config.scenarios.training_seeds == (101, 102, 103, 104, 105)
    assert config.scenarios.test_seeds[0] == 201
    assert config.fitness.air_density_target == 0.35
    assert config.paths.results_path.name == "evolution_run"


def test_load_config_rejects_overlapping_training_and_test_seeds(tmp_path):
    config_file = tmp_path / "invalid.toml"
    config_file.write_text(
        """
[grid]
dimensions = [24, 16, 24]
air_seed_count = 5
min_chebyshev_distance = 3
[ca]
max_steps = 20
[gp]
population_size = 30
generations = 30
minimum_target_depth = 2
max_depth = 5
tournament_size = 3
elite_count = 2
crossover_offspring_fraction = 0.7
mutation_subtree_depth = 2
operator_attempts = 20
population_seed = 42
evolution_seed = 42
[fitness]
air_density_target = 0.35
density_weight = 0.4
connectivity_weight = 0.6
[scenarios]
training_seeds = [101, 102]
test_seeds = [102, 201]
[baseline]
keep_rock_if_n_less_than = 22
[visualization]
seed = 201
[paths]
results_directory = "results/evolution_run"
""",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="independent"):
        load_config(config_file)


def test_load_config_rejects_unknown_settings(tmp_path):
    config_file = tmp_path / "unknown-key.toml"
    config_file.write_text(
        DEFAULT_CONFIG_PATH.read_text(encoding="utf-8").replace(
            "[ca]\n",
            "[ca]\nunknown_setting = 1\n",
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Unknown key"):
        load_config(config_file)
