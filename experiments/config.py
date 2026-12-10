"""Load and validate the shared experiment configuration."""

from dataclasses import asdict, dataclass
from pathlib import Path
import tomllib
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "configs" / "default.toml"

_SECTION_KEYS = {
    "grid": {"dimensions", "air_seed_count", "min_chebyshev_distance"},
    "ca": {"max_steps"},
    "gp": {
        "population_size",
        "generations",
        "minimum_target_depth",
        "max_depth",
        "tournament_size",
        "elite_count",
        "crossover_offspring_fraction",
        "mutation_subtree_depth",
        "operator_attempts",
        "population_seed",
        "evolution_seed",
    },
    "fitness": {
        "air_density_target",
        "density_weight",
        "connectivity_weight",
    },
    "scenarios": {"training_seeds", "test_seeds"},
    "baseline": {"keep_rock_if_n_less_than"},
    "visualization": {"seed"},
    "paths": {"results_directory"},
}


@dataclass(frozen=True)
class GridConfig:
    dimensions: tuple[int, int, int]
    air_seed_count: int
    min_chebyshev_distance: int


@dataclass(frozen=True)
class CAConfig:
    max_steps: int


@dataclass(frozen=True)
class GPConfig:
    population_size: int
    generations: int
    minimum_target_depth: int
    max_depth: int
    tournament_size: int
    elite_count: int
    crossover_offspring_fraction: float
    mutation_subtree_depth: int
    operator_attempts: int
    population_seed: int
    evolution_seed: int


@dataclass(frozen=True)
class FitnessConfig:
    air_density_target: float
    density_weight: float
    connectivity_weight: float


@dataclass(frozen=True)
class ScenarioConfig:
    training_seeds: tuple[int, ...]
    test_seeds: tuple[int, ...]


@dataclass(frozen=True)
class BaselineConfig:
    keep_rock_if_n_less_than: int


@dataclass(frozen=True)
class VisualizationConfig:
    seed: int


@dataclass(frozen=True)
class PathsConfig:
    results_directory: str

    @property
    def results_path(self) -> Path:
        return PROJECT_ROOT / self.results_directory


@dataclass(frozen=True)
class ExperimentConfig:
    grid: GridConfig
    ca: CAConfig
    gp: GPConfig
    fitness: FitnessConfig
    scenarios: ScenarioConfig
    baseline: BaselineConfig
    visualization: VisualizationConfig
    paths: PathsConfig

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable snapshot of the effective settings."""
        return asdict(self)


def _section(data: dict[str, Any], name: str) -> dict[str, Any]:
    value = data.get(name)
    if not isinstance(value, dict):
        raise ValueError(f"Configuration section [{name}] is required.")
    unexpected_keys = set(value) - _SECTION_KEYS[name]
    if unexpected_keys:
        keys = ", ".join(sorted(unexpected_keys))
        raise ValueError(f"Unknown key(s) in [{name}]: {keys}.")
    return value


def _integer(section: dict[str, Any], key: str) -> int:
    value = section.get(key)
    if type(value) is not int:
        raise ValueError(f"Configuration value '{key}' must be an integer.")
    return value


def _number(section: dict[str, Any], key: str) -> float:
    value = section.get(key)
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ValueError(f"Configuration value '{key}' must be numeric.")
    return float(value)


def _integer_list(section: dict[str, Any], key: str) -> tuple[int, ...]:
    value = section.get(key)
    if not isinstance(value, list) or any(type(item) is not int for item in value):
        raise ValueError(
            f"Configuration value '{key}' must be a list of integers."
        )
    return tuple(value)


def load_config(path: Path | None = None) -> ExperimentConfig:
    """Load the TOML configuration and reject invalid experiment settings."""
    config_path = path or DEFAULT_CONFIG_PATH
    if not config_path.is_absolute():
        config_path = PROJECT_ROOT / config_path

    with config_path.open("rb") as file:
        data = tomllib.load(file)

    unexpected_sections = set(data) - _SECTION_KEYS.keys()
    if unexpected_sections:
        sections = ", ".join(sorted(unexpected_sections))
        raise ValueError(f"Unknown configuration section(s): {sections}.")

    grid_data = _section(data, "grid")
    dimensions = _integer_list(grid_data, "dimensions")
    if len(dimensions) != 3 or any(size < 3 for size in dimensions):
        raise ValueError("'dimensions' must contain three integers >= 3.")
    grid = GridConfig(
        dimensions=(dimensions[0], dimensions[1], dimensions[2]),
        air_seed_count=_integer(grid_data, "air_seed_count"),
        min_chebyshev_distance=_integer(
            grid_data, "min_chebyshev_distance"
        ),
    )
    if grid.air_seed_count < 1 or grid.min_chebyshev_distance < 1:
        raise ValueError("Air seed count and minimum distance must be positive.")

    ca_data = _section(data, "ca")
    ca = CAConfig(max_steps=_integer(ca_data, "max_steps"))
    if ca.max_steps < 1:
        raise ValueError("'max_steps' must be positive.")

    gp_data = _section(data, "gp")
    gp = GPConfig(
        population_size=_integer(gp_data, "population_size"),
        generations=_integer(gp_data, "generations"),
        minimum_target_depth=_integer(gp_data, "minimum_target_depth"),
        max_depth=_integer(gp_data, "max_depth"),
        tournament_size=_integer(gp_data, "tournament_size"),
        elite_count=_integer(gp_data, "elite_count"),
        crossover_offspring_fraction=_number(
            gp_data, "crossover_offspring_fraction"
        ),
        mutation_subtree_depth=_integer(
            gp_data, "mutation_subtree_depth"
        ),
        operator_attempts=_integer(gp_data, "operator_attempts"),
        population_seed=_integer(gp_data, "population_seed"),
        evolution_seed=_integer(gp_data, "evolution_seed"),
    )
    if gp.population_size < 2 or gp.generations < 1:
        raise ValueError("Population size must be >= 2 and generations >= 1.")
    if (
        gp.minimum_target_depth < 2
        or gp.max_depth < gp.minimum_target_depth
    ):
        raise ValueError("GP tree depth limits are invalid.")
    if gp.tournament_size < 1 or not 0 <= gp.elite_count <= gp.population_size:
        raise ValueError("Tournament size or elite count is invalid.")
    if not 0.0 <= gp.crossover_offspring_fraction <= 1.0:
        raise ValueError(
            "'crossover_offspring_fraction' must be between 0 and 1."
        )
    if gp.mutation_subtree_depth < 1 or gp.operator_attempts < 1:
        raise ValueError("Mutation depth and operator attempts must be positive.")
    if gp.population_seed < 0 or gp.evolution_seed < 0:
        raise ValueError("GP seeds must be non-negative.")

    fitness_data = _section(data, "fitness")
    fitness = FitnessConfig(
        air_density_target=_number(fitness_data, "air_density_target"),
        density_weight=_number(fitness_data, "density_weight"),
        connectivity_weight=_number(fitness_data, "connectivity_weight"),
    )
    if not 0.0 < fitness.air_density_target <= 1.0:
        raise ValueError("'air_density_target' must be in (0, 1].")
    if not 0.0 <= fitness.density_weight <= 1.0:
        raise ValueError("'density_weight' must be between 0 and 1.")
    if not 0.0 <= fitness.connectivity_weight <= 1.0:
        raise ValueError("'connectivity_weight' must be between 0 and 1.")
    if abs(fitness.density_weight + fitness.connectivity_weight - 1.0) > 1e-9:
        raise ValueError("Fitness weights must sum to 1.")

    scenarios_data = _section(data, "scenarios")
    scenarios = ScenarioConfig(
        training_seeds=_integer_list(scenarios_data, "training_seeds"),
        test_seeds=_integer_list(scenarios_data, "test_seeds"),
    )
    if not scenarios.training_seeds or not scenarios.test_seeds:
        raise ValueError("Training and test seed lists must not be empty.")
    if any(seed < 0 for seed in (*scenarios.training_seeds, *scenarios.test_seeds)):
        raise ValueError("Scenario seeds must be non-negative.")
    if len(set(scenarios.training_seeds)) != len(scenarios.training_seeds):
        raise ValueError("Training seeds must be unique.")
    if len(set(scenarios.test_seeds)) != len(scenarios.test_seeds):
        raise ValueError("Test seeds must be unique.")
    if set(scenarios.training_seeds) & set(scenarios.test_seeds):
        raise ValueError("Training and test seeds must be independent.")

    baseline_data = _section(data, "baseline")
    baseline = BaselineConfig(
        keep_rock_if_n_less_than=_integer(
            baseline_data, "keep_rock_if_n_less_than"
        )
    )
    if not 0 <= baseline.keep_rock_if_n_less_than <= 24:
        raise ValueError("Baseline threshold must be between 0 and 24.")

    visualization_data = _section(data, "visualization")
    visualization = VisualizationConfig(
        seed=_integer(visualization_data, "seed")
    )
    if visualization.seed < 0:
        raise ValueError("Visualization seed must be non-negative.")

    paths_data = _section(data, "paths")
    results_directory = paths_data.get("results_directory")
    if not isinstance(results_directory, str) or not results_directory:
        raise ValueError("'results_directory' must be a non-empty string.")
    paths = PathsConfig(results_directory=results_directory)

    return ExperimentConfig(
        grid=grid,
        ca=ca,
        gp=gp,
        fitness=fitness,
        scenarios=scenarios,
        baseline=baseline,
        visualization=visualization,
        paths=paths,
    )
