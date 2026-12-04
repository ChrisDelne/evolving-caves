import matplotlib.pyplot as plt
import numpy as np
from numpy.typing import NDArray
from skimage.measure import marching_cubes

Grid = NDArray[np.uint8]


def visualize_grid(grid: Grid) -> None:
    """Visualize cave surfaces extracted from a 3D grid."""

    if grid.ndim != 3:
        raise ValueError("Grid must be three-dimensional.")

    air_mask = (grid == 0).astype(np.uint8)

    if not np.any(air_mask) or np.all(air_mask):
        raise ValueError("Grid must contain both air and rock.")

    vertices, faces, _, _ = marching_cubes(
        air_mask,
        level=0.5,
    )

    fig = plt.figure(figsize=(10, 8))
    ax = fig.add_subplot(111, projection="3d")

    ax.plot_trisurf(
        vertices[:, 0],
        vertices[:, 1],
        vertices[:, 2],
        triangles=faces,
        color="lightblue",
        linewidth=0,
        antialiased=False,
    )

    ax.set_title("3D Cave Visualization")
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_zlabel("Z")
    ax.set_box_aspect(grid.shape)

    plt.tight_layout()
    plt.show()