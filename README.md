# Mesh Fit Diagnostics

My team at [GeMorph](https://github.com/Me-AU/GeMorph) was studying 3D facial shape. I worked on the experiments, geometry processing and the application that displayed the results. A single number for reconstruction error left me with a practical problem. Where should I look on the mesh?

**Which vertex moved the most?** Compare two aligned OBJ meshes, measure displacement at corresponding vertices and export a CSV to locate the difference. I built this standalone example to illustrate a question from my [geometry work at GeMorph](https://github.com/Me-AU/GeMorph#how-the-work-fits-together).

![A reference surface and its perturbed fit look similar at first glance. The bright spot on the error map identifies the displaced region.](assets/mesh-fit-preview.png)

*On this synthetic 1,089-point surface, the peak displacement is 0.22 while the mean is 0.013. Most vertices barely move, so the average hides the size of the local change.*

## Run it

The CLI needs Python 3.10 or later and the standard library. From the repository root, compare the nine-point fixtures below. They use a smaller grid than the figure so you can check the arithmetic yourself.

```sh
python mesh_fit.py samples/reference.obj samples/fitted.obj --csv errors.csv
```

| Vertex in the OBJ file | Displacement |
|---|---:|
| 5 | 0.20 |
| 6 | 0.10 |
| Other seven vertices | 0.00 each |

The mean is `(0.20 + 0.10) / 9 ≈ 0.0333`. The JSON summary also reports an RMSE of about `0.0745`, nearest-rank p95 of `0.20` and worst vertex `5`. The CSV preserves the one-based vertex order. All distances use the original coordinate units.

## Try a topology mismatch

[The mismatch fixture](samples/reversed-face.obj) has the same coordinates as the reference. Only the first face changes, from `1 2 5` to `1 5 2`.

```sh
python mesh_fit.py samples/reference.obj samples/reversed-face.obj
```

Expect exit code `1` and `ordered face topology differs`. Comparing only coordinates would produce a reassuring zero even though the first triangle's winding changed.

The tool checks vertex count and exact ordered face lists. It assumes the same frame, scale and vertex correspondence. You must align the meshes and establish correspondence separately. Run `python -m unittest discover -s tests` to check the fixtures and OBJ index handling.

## Reproduce the figure

With NumPy and Matplotlib installed, run the following command. The generator checks the displacement at each vertex against the known perturbation before writing [the figure](assets/mesh-fit-preview.png).

```sh
python mesh-fit-preview.py
```

[Portfolio](https://github.com/Me-AU) · [Geometry work samples](https://github.com/Me-AU/Me-AU/blob/main/WORK-SAMPLES.md)
