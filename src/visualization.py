
import matplotlib.pyplot as plt
import numpy as np
from numpy.typing import NDArray
from skimage.measure import marching_cubes

Grid = NDArray[np.uint8]

from matplotlib.widgets import RadioButtons, Slider
from mpl_toolkits.mplot3d.axes3d import Axes3D
from typing import cast

# Funzione ausiliaria interna
def _extract_surface(grid: Grid):
    """Extract the triangular surface of the air volume."""

    if grid.ndim != 3:
        raise ValueError("Grid must be three-dimensional.")

    air_mask = (grid == 0).astype(np.uint8)

    if not np.any(air_mask) or np.all(air_mask):
        raise ValueError("Grid must contain both air and rock.")

    vertices, faces, _, _ = marching_cubes(
        air_mask,
        level=0.5,
    )

    return vertices, faces


def _extract_slice(
    grid: Grid,
    axis: str,
    position: int,
) -> NDArray[np.uint8]:
    """Extract a 2D cross-section from a 3D grid."""

    if grid.ndim != 3:
        raise ValueError("Grid must be three-dimensional.")

    axis = axis.upper()

    if axis not in ("X", "Y", "Z"):
        raise ValueError("Axis must be X, Y, or Z.")

    axis_index = {"X": 0, "Y": 1, "Z": 2}[axis]

    if not 0 <= position < grid.shape[axis_index]:
        raise ValueError("Slice position is outside the grid.")

    if axis == "X":
        return grid[position, :, :].T

    if axis == "Y":
        return grid[:, position, :].T

    return grid[:, :, position].T


def visualize_grid(grid: Grid) -> None:
    """Visualize cave surfaces extracted from a 3D grid."""

    vertices, faces = _extract_surface(grid)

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


def visualize_comparison(
    baseline_grid: Grid,
    gp_grid: Grid,
) -> None:
    """Visualize baseline and GP cave surfaces side by side."""

    if baseline_grid.shape != gp_grid.shape:
        raise ValueError("Both grids must have the same dimensions.")

    baseline_vertices, baseline_faces = _extract_surface(
        baseline_grid
    )

    gp_vertices, gp_faces = _extract_surface(gp_grid)

    fig = plt.figure(figsize=(16, 7))

    ax_baseline = fig.add_subplot(121, projection="3d")
    ax_gp = fig.add_subplot(122, projection="3d")

    ax_baseline.plot_trisurf(
        baseline_vertices[:, 0],
        baseline_vertices[:, 1],
        baseline_vertices[:, 2],
        triangles=baseline_faces,
        color="lightblue",
        linewidth=0,
        antialiased=False,
    )

    ax_gp.plot_trisurf(
        gp_vertices[:, 0],
        gp_vertices[:, 1],
        gp_vertices[:, 2],
        triangles=gp_faces,
        color="lightblue",
        linewidth=0,
        antialiased=False,
    )

    for ax, title in (
        (ax_baseline, "Baseline: n < 22"),
        (ax_gp, "GP: evolved rule"),
    ):
        ax.set_title(title)
        ax.set_xlabel("X")
        ax.set_ylabel("Y")
        ax.set_zlabel("Z")
        ax.set_box_aspect(baseline_grid.shape)
        ax.view_init(elev=30, azim=-60)

    plt.tight_layout()
    plt.show()


def visualize_interactive_comparison(
    baseline_grid: Grid,
    gp_grid: Grid,
) -> None:
    """Compare two cave grids using 3D models and interactive 2D slices."""

    if baseline_grid.shape != gp_grid.shape:
        raise ValueError("Both grids must have the same dimensions.")

    if baseline_grid.ndim != 3:
        raise ValueError("Grids must be three-dimensional.")

    # Estrae le superfici 3D una volta sola
    baseline_vertices, baseline_faces = _extract_surface(baseline_grid)
    gp_vertices, gp_faces = _extract_surface(gp_grid)

    # Slice iniziale: metà dell'asse z
    selected_axis = "Z"
    initial_position = baseline_grid.shape[2] // 2

    # Crea le figure e riserva spazio per i controlli
    fig = plt.figure(figsize=(14, 11))

    ax_baseline_3d = cast(
        Axes3D,
        fig.add_axes((0.05, 0.53, 0.40, 0.40), projection="3d"),
    )

    ax_gp_3d = cast(
        Axes3D,
        fig.add_axes((0.55, 0.53, 0.40, 0.40), projection="3d"),
    )

    ax_baseline_2d = fig.add_axes((0.08, 0.20, 0.35, 0.25))
    ax_gp_2d = fig.add_axes((0.57, 0.20, 0.35, 0.25))

    # Disegna modelli 3D
    for ax, vertices, faces, title in (
        (
            ax_baseline_3d,
            baseline_vertices,
            baseline_faces,
            "Baseline: n < 22",
        ),
        (
            ax_gp_3d,
            gp_vertices,
            gp_faces,
            "GP: evolved rule",
        ),
    ):
        ax.plot_trisurf(
            vertices[:, 0],
            vertices[:, 1],
            vertices[:, 2],
            triangles=faces,
            color="lightblue",
            linewidth=0,
            antialiased=False,
        )

        ax.set_title(title)
        ax.set_xlabel("X")
        ax.set_ylabel("Y")
        ax.set_zlabel("Z")
        ax.set_box_aspect(baseline_grid.shape)
        ax.view_init(elev=30, azim=-60)

    # Estrae e mostra gli slice iniziali
    baseline_slice = _extract_slice(
        baseline_grid, selected_axis, initial_position
    )
    gp_slice = _extract_slice(
        gp_grid, selected_axis, initial_position
    )

    image_baseline = ax_baseline_2d.imshow(
        baseline_slice,
        cmap="gray_r",
        interpolation="nearest",
        vmin=0,
        vmax=1,
    )

    image_gp = ax_gp_2d.imshow(
        gp_slice,
        cmap="gray_r",
        interpolation="nearest",
        vmin=0,
        vmax=1,
    )

    ax_baseline_2d.set_title("Baseline - Z section")
    ax_gp_2d.set_title("GP - Z section")

    # Widget di selezione degli assi
    ax_radio = fig.add_axes((0.10, 0.07, 0.15, 0.09))
    radio = RadioButtons(ax_radio, ("X", "Y", "Z"), active=2)
    ax_radio.set_title("Slice axis")

    # Slider utilizza una posizione normalizzata tra 0 e 1 
    # Permette allo slider di funzionare con assi di misura diversa
    ax_slider = fig.add_axes((0.38, 0.10, 0.48, 0.03))

    slider = Slider(
        ax_slider,
        "Slice position",
        valmin=0,
        valmax=1,
        valinit=0.5,
    )

    def update_slice(normalized_position: float) -> None:
        axis_index = {"X": 0, "Y": 1, "Z": 2}[selected_axis]
        axis_size = baseline_grid.shape[axis_index]

        position = round(normalized_position * (axis_size - 1))

        baseline_section = _extract_slice(
            baseline_grid, selected_axis, position
        )
        gp_section = _extract_slice(
            gp_grid, selected_axis, position
        )

        image_baseline.set_data(baseline_section)
        image_gp.set_data(gp_section)

        ax_baseline_2d.set_title(
            f"Baseline - {selected_axis} section ({position})"
        )
        ax_gp_2d.set_title(
            f"GP - {selected_axis} section ({position})"
        )

        slider.valtext.set_text(f"{position} / {axis_size - 1}")

        fig.canvas.draw_idle()

    def update_axis(axis: str | None) -> None:
        nonlocal selected_axis

        if axis is None:
            return

        selected_axis = axis

        slider.set_val(0.5)
        update_slice(0.5)

    slider.on_changed(update_slice)
    radio.on_clicked(update_axis)

    # Inizializza il valore dello slider
    update_slice(0.5)

    plt.show()
