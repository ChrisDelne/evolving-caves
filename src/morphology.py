
import numpy as np
from numpy.typing import NDArray
from skimage.morphology import skeletonize

Grid = NDArray[np.uint8]

from scipy import ndimage
from typing import cast

from src.metrics import analyze_air_components


def extract_skeleton(grid: Grid) -> Grid:
    """Extract a 3D skeleton from the air volume."""

    if grid.ndim != 3:
        raise ValueError("Grid must be three-dimensional.")

    air_mask = grid == 0

    if not np.any(air_mask):
        raise ValueError("Grid must contain at least one air voxel.")

    skeleton = skeletonize(air_mask, method="lee")

    return skeleton.astype(np.uint8)


def _count_skeleton_neighbors(skeleton: Grid) -> NDArray[np.uint8]:
    """Count the 26-neighborhood skeleton voxels for each voxel."""

    structure = np.ones((3, 3, 3), dtype=np.uint8)
    structure[1, 1, 1] = 0

    neighbor_count = ndimage.convolve(
        skeleton.astype(np.uint8),
        structure,
        mode="constant",
        cval=0,
    )

    return np.asarray(neighbor_count, dtype=np.uint8)


def count_skeleton_endpoints(skeleton: Grid) -> int:
    """Count skeleton voxels with exactly one neighbor."""

    if skeleton.ndim != 3:
        raise ValueError("Skeleton must be three-dimensional.")

    neighbor_count = _count_skeleton_neighbors(skeleton)

    endpoints = (skeleton == 1) & (neighbor_count == 1)

    return int(np.count_nonzero(endpoints))


def count_skeleton_junctions(skeleton: Grid) -> int:
    """Count connected regions of skeleton voxels with at least three neighbors."""

    if skeleton.ndim != 3:
        raise ValueError("Skeleton must be three-dimensional.")

    neighbor_count = _count_skeleton_neighbors(skeleton)

    junction_mask = (skeleton == 1) & (neighbor_count >= 3)

    structure = np.ones((3, 3, 3), dtype=np.uint8)

    result = cast(
        tuple[NDArray[np.int32], int],
        ndimage.label(junction_mask, structure=structure)
    )

    num_junctions = result[1]

    return int(num_junctions)


def analyze_morphology(grid: Grid) -> dict[str, int | float]:
    """Calculate descriptive morphological metrics for a cave grid."""

    if grid.ndim != 3:
        raise ValueError("Grid must be three-dimensional.")

    # Esclude bordo esterno sempre roccia
    interior = grid[1:-1, 1:-1, 1:-1]

    num_components, largest_component, air_voxels = (
        analyze_air_components(grid)
    )

    if air_voxels == 0:
        return {
            "num_components": num_components,
            "largest_component": largest_component,
            "largest_component_ratio": 0.0,
            "num_endpoints": 0,
            "num_junctions": 0,
        }

    skeleton = extract_skeleton(interior)

    return {
        "num_components": num_components,
        "largest_component": largest_component,
        "largest_component_ratio": largest_component / air_voxels,
        "num_endpoints": count_skeleton_endpoints(skeleton),
        "num_junctions": count_skeleton_junctions(skeleton),
    }
