# Mesh Fit Diagnostics

Measure where two aligned meshes differ. The CLI reports per-vertex Euclidean displacement and a summary, so a localized error stays visible even if the average is small.

![Reference mesh, perturbed fit, and heatmap for a generated surface](assets/mesh-fit-preview.png)

The figure shows a larger synthetic surface with a single known deformation. The two sample OBJ files below use a small grid with known shifts, so you can check the result by hand.

## Run it

Python 3.10+ is enough for the CLI. Run these commands from the repository root.

```sh
python mesh_fit.py samples/reference.obj samples/fitted.obj --csv errors.csv
```

The example has nine vertices, with displacements of `0.20` and `0.10` at vertices 5 and 6. The expected mean is about `0.0333`, RMSE is about `0.0745`, and nearest-rank p95 and maximum are both `0.20`. Distances use the coordinate units of the input meshes.

Pass aligned OBJ meshes with the same vertex order and ordered face topology. The CLI checks vertex count and face topology and returns a nonzero exit status for mismatches. Geometric alignment and establishing correspondence are separate steps.

Run `python -m unittest discover -s tests` to verify the known offsets, identical inputs, mismatched topology, and OBJ index handling.

## Reproduce the figure

The plot uses NumPy and Matplotlib. It generates its own surface and checks the displacement at each vertex against the injected deformation.

```sh
python mesh-fit-preview.py
```

[Portfolio](https://github.com/Me-AU) · [Geometry work samples](https://github.com/Me-AU/Me-AU/blob/main/WORK-SAMPLES.md)
