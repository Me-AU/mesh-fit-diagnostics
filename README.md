# Mesh Fit Diagnostics

In our [GeMorph](https://github.com/Me-AU/GeMorph) reconstruction work, two surfaces could look alike while one small region was a poor fit. I built this Python tool to show my teammates which vertices accounted for the discrepancy. [See where this check fits in the research](https://me-au.github.io/engineering-case-studies/story-geomorph.html).

Give it two aligned OBJ files with corresponding vertices. It measures each displacement and writes a CSV you can inspect alongside the error map. **[Change the fit in the viewer](https://me-au.github.io/engineering-case-studies/geometry.html)** to see how a large local error can disappear into the average.

[![Python tests](https://github.com/Me-AU/mesh-fit-diagnostics/actions/workflows/tests.yml/badge.svg)](https://github.com/Me-AU/mesh-fit-diagnostics/actions/workflows/tests.yml)

![A reference surface and its perturbed fit look similar at first glance. The bright spot on the error map identifies the displaced region.](assets/mesh-fit-preview.png)

*On this synthetic 1,089-point surface, the peak displacement is 0.22 while the mean is 0.013. Most vertices barely move, so the average hides the size of the local change.*

## A reconstruction experiment

I fitted a linear shape model on 128 generated surfaces, then tested how much detail survived compression on 32 unseen surfaces. With ten principal components, the model recovered just **10.0% of the height** of an added bump on average. The mean vertex error on those altered surfaces was only **0.0091 grid units**.

[![Cross section of the first test mesh showing a missed peak alongside its localized error map](experiment/results.svg)](experiment/README.md)

[Inspect the paired experiment, baseline and measurements](experiment/README.md) · [Read the Python implementation](experiment/reconstruct.py)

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

The tool checks vertex count and exact ordered face lists. There is a second question it cannot answer from those lists. Does vertex 5 refer to the same physical point on both surfaces? Establish that correspondence and align the frames and scale before interpreting displacement. Run `python -m unittest discover -s tests` to check the fixtures and OBJ index handling.

## Reproduce the figure

With NumPy and Matplotlib installed, run the following command. The generator checks the displacement at each vertex against the known perturbation before writing [the figure](assets/mesh-fit-preview.png).

```sh
python mesh-fit-preview.py
```

[Portfolio](https://github.com/Me-AU) · [Geometry work samples](https://github.com/Me-AU/Me-AU/blob/main/WORK-SAMPLES.md)
