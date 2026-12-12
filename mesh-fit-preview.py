"""Render a controlled mesh-fit example using a synthetic surface."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as tri
import numpy as np


def sample_surfaces():
    axis = np.linspace(-1, 1, 33)
    x, y = (axis.ravel() for axis in np.meshgrid(axis, axis))
    reference_z = 0.28 * np.cos(1.5 * x) * np.cos(2.1 * y) + 0.07 * x
    perturbation = 0.22 * np.exp(-((x - 0.375) ** 2 + (y + 0.25) ** 2) / 0.08)
    reference = np.column_stack((x, y, reference_z))
    fit = reference.copy()
    fit[:, 2] += perturbation
    error = np.linalg.norm(fit - reference, axis=1)
    np.testing.assert_allclose(error, perturbation, atol=1e-12)
    assert np.isclose(error.max(), 0.22)
    return reference, fit, error


def render(destination):
    reference, fit, error = sample_surfaces()
    x, y = reference[:, 0], reference[:, 1]
    topology = tri.Triangulation(x, y)
    background, ink, secondary = "#101c24", "#f1f4ef", "#a6bdc1"
    figure = plt.figure(figsize=(11.5, 4.05), facecolor=background)
    figure.text(0.045, 0.90, "Where a mesh fit departs from its reference",
                color=ink, fontweight="bold", fontsize=19)
    figure.text(0.045, 0.825, "One controlled deformation on a synthetic triangulated surface",
                color=secondary, fontsize=10.5)
    panel_args = [
        ([0.065, 0.19, 0.25, 0.55], reference, "Reference surface"),
        ([0.370, 0.19, 0.25, 0.55], fit, "Perturbed fit"),
    ]
    for bounds, vertices, title in panel_args:
        panel = figure.add_axes(bounds, projection="3d", facecolor=background)
        panel.plot_trisurf(x, y, vertices[:, 2], triangles=topology.triangles,
                           color="#78bfbb", edgecolor="#23414b", linewidth=0.20)
        panel.set(xlim=(-1, 1), ylim=(-1, 1), zlim=(-0.20, 0.45))
        panel.set_box_aspect((1, 1, 0.62))
        panel.view_init(31, -63)
        panel.set_axis_off()
        figure.text(bounds[0] + bounds[2] / 2, 0.21, title,
                    ha="center", color=ink, fontsize=11, fontweight="bold")

    error_panel = figure.add_axes([0.695, 0.30, 0.214, 0.43], facecolor=background)
    heatmap = error_panel.tripcolor(topology, error, shading="gouraud",
                                   cmap="magma", vmin=0, vmax=0.22)
    error_panel.set_aspect("equal")
    error_panel.set_axis_off()
    scale = figure.add_axes([0.905, 0.34, 0.011, 0.34])
    bar = figure.colorbar(heatmap, cax=scale, ticks=[0, 0.11, 0.22])
    bar.ax.tick_params(colors=secondary, labelsize=8, length=0)
    bar.outline.set_visible(False)
    figure.text(0.802, 0.21, "Per-vertex displacement", ha="center",
                color=ink, fontsize=11, fontweight="bold")
    figure.text(0.045, 0.092,
                f"{len(error):,} corresponding vertices  /  Mean {error.mean():.3f}  /  "
                f"RMSE {np.sqrt(np.mean(error**2)):.3f}  /  Max {error.max():.2f}  (synthetic units)",
                color=secondary, fontsize=10)
    destination.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(destination, dpi=160, facecolor=background)
    plt.close(figure)


if __name__ == "__main__":
    render(Path(__file__).with_name("assets") / "mesh-fit-preview.png")
